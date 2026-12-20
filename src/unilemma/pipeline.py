"""The universal lemmatizer pipeline (design section 2).

    text -> normalise/segment -> language detection (interpretable | neural)
         -> if the language has a lemmatizer: apply it (Tier A)
            else: generate one (template adaptation | neural) -> apply it
         -> lemmas (uniform contract, section 9)

Detection and generation each have the two variants from the concept; which is used is
chosen by `lid=` and `generation=`. Neural variants degrade to interpretable ones when no
LLM backend is configured, so the whole pipeline runs offline.
"""
from __future__ import annotations

from .config import Config
from .contract import GrammarRef, LanguageTag, LemmatizeResult, SegmentResult, TokenLemma
from .generate.neural import NeuralGenerator
from .generate.template import TemplateAdapter
from .integration.lingua_rules import RuleRepo
from .integration.ontologies import OntologyRepo
from .integration.prompts import PromptRepo
from .langid import Detection
from .langid.interpretable import InterpretableLID
from .langid.glotlid import GlotLID
from .langid.neural import NeuralLID
from .lemmatizer.rulebased import RuleBasedLemmatizer
from .llm import LLMClient
from .normalize import normalise, segment_sentences, tokenize

# ISO 639-3 -> linguist-prompts language directory name (for the neural prompt)
_ISO_TO_PROMPT = {"rus": "russian", "lat": "latin", "fas": "persian", "spa": "spanish",
                  "cmn": "chinese", "ckt": "chukchi", "bbo": "konabere"}


class UniversalLemmatizer:
    def __init__(self, cfg: Config | None = None, *, lid: str = "auto",
                 generation: str = "template") -> None:
        self.cfg = cfg or Config()
        self.repo = RuleRepo(self.cfg)
        self.llm = LLMClient(self.cfg)
        self.interp = InterpretableLID(self.repo, self.cfg)
        self.neural = NeuralLID(self.repo, self.llm)
        self.glotlid = GlotLID(self.repo, self.cfg)
        self.template = TemplateAdapter(self.repo, self.cfg)
        self.neural_gen = NeuralGenerator(self.repo, PromptRepo(self.cfg),
                                          OntologyRepo(self.cfg), self.llm, self.cfg)
        self.lid = lid                       # auto | glotlid | interpretable | neural
        self.generation = generation         # template | neural
        self._tier_a: dict[str, RuleBasedLemmatizer] = {}
        self._tier_gen: dict[tuple[str, str], RuleBasedLemmatizer] = {}
        self._lex_script: dict[str, str | None] = {}

    # ---- detection -----------------------------------------------------------
    def _detect(self, text: str, hint: str | None, lemmatizer: str | None = None) -> Detection:
        if lemmatizer:                         # explicit choice of a lingua-rules lemmatizer
            from .normalize import dominant_script
            li = self.repo.languages()[lemmatizer]
            return Detection(lemmatizer, li.iso639_3, 1.0, "selected", dominant_script(text), "known")
        if hint:
            code = self.repo.resolve(code=hint) or self.repo.resolve(iso639_3=hint)
            iso = self.repo.languages()[code].iso639_3 if code else hint
            from .normalize import dominant_script
            return Detection(code, iso, 1.0, "hint", dominant_script(text),
                             "known" if code else "unknown")
        # auto: GlotLID first (fast, on-site, 2,411 languages), then the LLM, then the
        # interpretable matcher - each only when the previous one has no confident answer
        if self.lid == "glotlid":                 # explicit choice: never a silent substitute
            from .langid.glotlid import GlotLIDUnavailable
            if not self.glotlid.available:
                raise GlotLIDUnavailable(self.glotlid.why_unavailable())
            d = self.glotlid.detect(text)
            if d is None:                         # not confident (or a non-language label)
                from .normalize import dominant_script
                return Detection(None, None, 0.0, "glotlid", dominant_script(text), "unknown")
            return d
        if self.lid == "auto" and self.glotlid.available:
            d = self.glotlid.detect(text)
            if d is not None:
                return d
        if self.lid in ("neural", "auto") and self.neural.available:
            d = self.neural.detect(text)
            # keep a real neural answer even when no curated grammar exists for it: the
            # language then goes to generation as ITSELF. Replacing it with the closest
            # rule-bearing language (old behaviour) applied foreign rules -> nothing changed.
            if d and (d.iso639_3 or self.lid == "neural"):
                return d
        return self.interp.detect(text)

    def _lexicon_script(self, code: str) -> str | None:
        """Dominant script of a grammar's lexicon (None when it has no lexicon)."""
        if code not in self._lex_script:
            from .normalize import dominant_script
            lem = self.repo.lemmas(code)
            self._lex_script[code] = dominant_script(" ".join(sorted(lem)[:2000])) if lem else None
        return self._lex_script[code]

    def lemmatizer_for_generated(self, folder: str, donor: str) -> RuleBasedLemmatizer:
        """The lemmatizer of an adapted grammar. While the folder is an unchanged copy of the
        donor grammar this IS the donor's cached lemmatizer (building one from scratch probed
        the engine ~8,000 times per request). Once a linguist edits the folder, a lemmatizer
        over the edited grammar is built, cached per folder state."""
        if self.template.is_unchanged_copy(folder, donor):
            return self._tier_a_for(donor)
        from .lemmatizer.rulebased import _signature
        gdir = self.template.out_root / folder
        key = (folder, _signature(gdir))
        if key not in self._tier_gen:
            self._tier_gen[key] = RuleBasedLemmatizer(self.template.repo_for_generated(), folder)
        return self._tier_gen[key]

    def _tier_a_for(self, code: str) -> RuleBasedLemmatizer:
        if code not in self._tier_a:
            self._tier_a[code] = RuleBasedLemmatizer(self.repo, code)
        return self._tier_a[code]

    # ---- generation routing --------------------------------------------------
    def _donor_for(self, text: str) -> str | None:
        """Closest rule-bearing language of the same script — the template donor."""
        d = self.interp.detect(text)
        return d.code

    def _generate(self, words, det: Detection, donor: str | None):
        iso = det.iso639_3
        name = _ISO_TO_PROMPT.get(iso or "")
        if self.generation == "neural":
            toks = self.neural_gen.lemmatize(words, iso=iso, name=name, donor_code=donor)
            if toks is not None:
                ref = GrammarRef(id=f"{iso or 'gen'}@neural", status="provisional",
                                 sources=["linguist-prompts", "ontologies", f"donor:{donor}"])
                return toks, ref, "C"
        if donor:                                      # interpretable: adapt a template
            from .modules import generated_name
            target = det.code or (iso or "gen")
            folder = generated_name(target, donor)     # one folder per donor: never overwritten
            ref = self.template.adapt(target_code=target, target_iso=iso, donor_code=donor,
                                      target_name=name or iso, dir_name=folder)
            return self.lemmatizer_for_generated(folder, donor).lemmatize(words), ref, "C"
        return ([TokenLemma(form=w, lemma=w.lower(), confidence=0.2, origin="fallback")
                 for w in words], None, "none")

    # ---- public API ----------------------------------------------------------
    def available_lemmatizers(self) -> list:
        """Every curated (rule-based) lemmatizer that can be selected explicitly, by name."""
        langs = self.repo.languages()
        return sorted((li for c, li in langs.items() if self.repo.has_rules(c)),
                      key=lambda li: (str(li.name).casefold(), li.code))

    def available_seed_languages(self) -> list[tuple[str, str]]:
        """(iso639_3, name) of rule-LESS languages that ship a same-language seed lexicon:
        selectable explicitly, lemmatized by the neural generator with those seeds (Tier C)."""
        import json
        from pathlib import Path
        rule_isos = {li.iso639_3 for li in self.available_lemmatizers()}
        names_file = Path(self.cfg.seeds_path) / "_names.json"
        try:
            names = json.loads(names_file.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            names = {}
        out = [(iso, names.get(iso, iso)) for iso in self.neural_gen.seeds.languages()
               if iso not in rule_isos]
        return sorted(out, key=lambda t: (t[1].casefold(), t[0]))

    def lemmatize(self, text: str, hint_language: str | None = None,
                  lemmatizer: str | None = None) -> LemmatizeResult:
        """`lemmatizer` = a lingua-rules code chosen explicitly: skips detection and applies
        exactly that curated lemmatizer (ValueError if it does not exist or has no rules)."""
        if lemmatizer and not self.repo.has_rules(lemmatizer):
            raise ValueError(f"unknown lemmatizer: {lemmatizer!r}")
        from .normalize import dominant_script
        text = normalise(text)
        result = LemmatizeResult()
        # Detect ONCE for the whole text: one sentence is too little evidence and a
        # topic-laden one flips the language (a Spanish sentence about Bulgaria -> "bul").
        # Only a sentence written in a different script is detected on its own.
        doc_det = self._detect(text, hint_language, lemmatizer)
        donors: dict[str, str | None] = {}
        # a text that substantially mixes scripts (>= 20% of its letters in a second
        # script) is detected sentence by sentence: one label for the whole text would be
        # the label of one part (English + Russian -> "rus" for both)
        from .normalize import script_shares
        mixed = sum(1 for v in script_shares(text).values() if v >= 0.2) > 1
        for start, end, sent in segment_sentences(text):
            same_script = not mixed and dominant_script(sent) in (doc_det.script, "Unknown")
            det = doc_det if (lemmatizer or hint_language or same_script) else \
                self._detect(sent, hint_language, lemmatizer)
            words = tokenize(sent)
            notes: list[str] = []
            if det.code and self.repo.has_rules(det.code):
                tokens = self._tier_a_for(det.code).lemmatize(words)
                grammar = GrammarRef(id=f"{det.code}@curated", status="curated",
                                     sources=[f"lingua-rules:{det.code}"])
                tier, status = "A", "known"
                lex = self._lexicon_script(det.code)
                txt = dominant_script(sent)
                if lex and txt not in (lex, "Unknown"):
                    # e.g. Tamil/Telugu/Hindi lexicons are romanised: native-script text
                    # can never match them. Say so instead of silently echoing the words.
                    notes.append(f"rules_script_mismatch: lexicon {lex}, text {txt}")
            else:
                # the related grammar is chosen once per text, like the language itself
                key = text if same_script else sent
                if key not in donors:
                    donors[key] = self._donor_for(key)
                donor = donors[key]
                tokens, grammar, tier = self._generate(words, det, donor)
                status = "generated" if grammar else "unknown"
            lang = LanguageTag(glottocode=None, iso639_3=det.iso639_3, status=status,
                               confidence=det.confidence, method=det.method, script=det.script)
            result.segments.append(SegmentResult(span=[start, end], language=lang,
                                                  tier=tier, grammar=grammar, tokens=tokens,
                                                  text=sent, notes=notes or None))
        return result
