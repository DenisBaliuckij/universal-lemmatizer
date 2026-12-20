"""Neural generation — synthesise lemmas from all available artifacts (design Tier C,
"нейронный с использованием всех имеющихся артефактов").

Assembles a prompt from: the linguist-prompts lemmatizer-building template for the
language, the general (and any language-specific) ontology's morphology, and a donor
template grammar sample — then asks the LLM for each word's lemma. Pluggable: returns
None when no LLM is configured, so the pipeline falls back to template adaptation.
"""
from __future__ import annotations

import json

from .. import ud
from ..contract import Analysis, TokenLemma
from ..integration.seeds import SeedRepo


class NeuralGenerator:
    def __init__(self, repo, prompts, ontos, llm, cfg) -> None:
        self.repo = repo
        self.prompts = prompts
        self.ontos = ontos
        self.llm = llm
        self.cfg = cfg
        self.seeds = SeedRepo(cfg)

    @property
    def available(self) -> bool:
        return self.llm.available

    def _exemplars(self, iso: str | None = None) -> list[tuple[str, str]]:
        """Few-shot exemplars for the target language — ONLY its own seed lexicon.

        Measured: same-language seeds roughly double accuracy; cross-lingual / same-family
        exemplars regress the model. So with no seed we return nothing (zero-shot), never
        exemplars from another language.
        """
        n = self.cfg.llm_fewshot
        if not n or n <= 0:
            return []
        return list(self.seeds.pairs(iso))[:n]

    def _assemble(self, words, iso, name, donor_code):
        """Task-first prompt. The concrete lemmatization request and the word list lead and
        dominate; the artifacts (ontology morphology, the language's building notes, donor
        lemmas) follow as *short, clearly subordinate* reference excerpts. Earlier versions
        led with the uncapped building prompt, which steers a small model to emit an ontology
        spec instead of lemmas, so each block is capped and explicitly marked reference-only.
        """
        lang = name or iso or "the given language"
        evidence = []
        morph = self.ontos.general_morphology(max_chars=600)
        if morph:
            evidence.append(f"## Morphology ontology\n{morph}")
        guide = self.prompts.lemmatization_prompt(name)
        if guide:
            evidence.append(f"## Notes for {lang} (excerpt)\n{guide.strip()[:800]}")
        if donor_code and donor_code in self.repo.languages():
            sample = list(self.repo.lemmas(donor_code))[:15]
            if sample:
                evidence.append(f"## Example lemmas from related language {donor_code}\n{', '.join(sample)}")
        ev = ("\n\n# Reference material (hints only — do not copy, describe, or output it)\n"
              + "\n\n".join(evidence)) if evidence else ""

        exemplars = self._exemplars(iso)
        ex_block = ""
        if exemplars:
            lines = "\n".join(f"{f} -> {lm}" for f, lm in exemplars)
            ex_block = ("\n\n# Examples (surface form -> lemma). These show the kind of reduction "
                        f"{lang} uses — follow the same pattern (an affix may be a prefix, suffix "
                        "or infix, and a noun-class prefix may change rather than simply drop):\n"
                        + lines)

        if getattr(self.cfg, "llm_morph", False):
            answer = ("mapping every given surface form (exactly as written) to an object "
                      '{"lemma": <lemma>, "upos": <Universal Dependencies UPOS tag>, "feats": '
                      "<Universal Dependencies FEATS string such as Case=Acc|Number=Plur, or \"_\">}")
            task = "object {form: {lemma, upos, feats}}"
            fmt = '{"<surface form>": {"lemma": "<lemma>", "upos": "NOUN", "feats": "Case=Nom|Number=Sing"}, ...}'
        else:
            answer = "mapping every given surface form (exactly as written) to its lemma string"
            task = "object {form: lemma}"
            fmt = '{"<surface form>": "<lemma>", ...}'
        system = ("You are a computational morphologist. For each given surface word form in "
                  f"{lang}, give its lemma — the dictionary citation form — by reducing it the way "
                  f"{lang} morphology works, as the examples show. Respond with ONLY a JSON object "
                  f"{answer}. No commentary, no extra keys, no surrounding text.")
        user = (f"# Task\nLemmatize these {len(words)} {lang} word forms and return a JSON "
                f"{task} with exactly one entry per form.\n\n"
                f"# Output format\n{fmt}"
                f"{ex_block}\n\n"
                f"# Word forms (iso639_3={iso or 'unknown'})\n"
                f"{json.dumps(words, ensure_ascii=False)}"
                f"{ev}")
        return system, user

    def lemmatize(self, words: list[str], *, iso: str | None, name: str | None,
                  donor_code: str | None = None) -> list[TokenLemma] | None:
        if not self.llm.available:
            return None
        system, user = self._assemble(words, iso, name, donor_code)
        mapping = self.llm.complete_json(system, user, max_tokens=self.cfg.llm_max_tokens)
        if not isinstance(mapping, dict):
            return None
        out = []
        for w in words:
            val = mapping.get(w) or mapping.get(w.lower())
            lemma, pos, feats = val, None, None
            if isinstance(val, dict):            # morph answer: validate against UD
                lemma = val.get("lemma")
                pos = ud.valid_upos(val.get("upos"))
                feats = ud.valid_feats(val.get("feats"))
            if isinstance(lemma, str) and lemma:
                an = [Analysis(lemma=lemma, upos=pos, feats=feats, confidence=0.7,
                               origin="generated")] if (pos or feats) else []
                out.append(TokenLemma(form=w, lemma=lemma, pos=pos, feats=feats, confidence=0.7,
                                      origin="generated", rule="neural", analyses=an))
            else:
                out.append(TokenLemma(form=w, lemma=w.lower(), confidence=0.3, origin="fallback"))
        return out
