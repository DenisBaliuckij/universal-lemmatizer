"""Dynamic adapter onto the lingua-rules repository.

lingua-rules stores Clingo (ASP) grammar rules per language and word category, plus
TSV datasets (lexicon, exceptions, paradigms). It *generates* forms (lemma -> form).
This adapter:
  * discovers which languages exist by scanning rules/ (no hard-coded list);
  * reads each language's lemmas, exceptions and feature vocabulary;
  * drives the real lingua-rules engine to generate forms (used to invert the rules
    into a lemmatizer — form -> lemma — in lemmatizer/rulebased.py).

Everything is keyed off cfg.rules_dir, so a language added to lingua-rules is picked
up with no change here.
"""
from __future__ import annotations

import csv
import functools
import itertools
import sys
from dataclasses import dataclass
from pathlib import Path

import yaml

# ISO 639-3 macrolanguage -> member individual languages (most-used member first).
# Subset of the SIL macrolanguage table covering the codes detectors actually emit.
_MACRO: dict[str, tuple[str, ...]] = {
    "swa": ("swh", "swc"), "ara": ("arb", "arz", "apc", "ary", "acm", "ajp", "aeb"),
    "fas": ("pes", "prs"), "zho": ("cmn", "yue", "wuu", "nan", "hak"),
    "msa": ("zsm", "ind", "min"), "est": ("ekk", "vro"), "lav": ("lvs", "ltg"),
    "uzb": ("uzn", "uzs"), "aze": ("azj", "azb"), "kur": ("kmr", "ckb", "sdh"),
    "nep": ("npi",), "ori": ("ory",), "pus": ("pbu", "pst", "pbt"), "sqi": ("als", "aln", "aae"),
    "mon": ("khk", "mvf"), "grn": ("gug", "gui", "gun"), "que": ("quz", "quy", "qub", "qxu"),
    "aym": ("ayr",), "kon": ("kng", "kwy", "ldi"), "hbs": ("hrv", "srp", "bos", "cnr"),
    "nor": ("nob", "nno"), "yid": ("ydd", "yih"), "zza": ("diq", "kiu"), "lah": ("pnb", "skr"),
    "raj": ("mwr", "bgq", "dhd"), "kok": ("gom", "knn"), "mlg": ("plt", "bhr", "tdx"),
    "orm": ("gaz", "hae", "orc"), "ful": ("fuv", "fuc", "ffm"), "hmn": ("hnj", "mww"),
    "iku": ("ike", "ikt"), "kpe": ("xpe", "gkp"), "luy": ("bxk", "lko"),
    "tmh": ("taq", "thv", "ttq"), "zap": ("zai", "zab"), "bal": ("bgp", "bcc", "bgn"),
    "chm": ("mhr", "mrj"), "kau": ("knc", "kby"), "gon": ("gno", "esg"),
    "ipk": ("esi", "esk"), "kln": ("niq", "pko"), "srd": ("src", "sro", "sdc", "sdn"),
    "syr": ("aii", "cld"), "bik": ("bcl",), "den": ("scs", "xsl"), "doi": ("dgo",),
    "gba": ("gbp",), "jrb": ("ajt",), "man": ("emk", "mnk"),
}
_INDIVIDUAL_TO_MACRO: dict[str, tuple[str, ...]] = {}
for _m, _members in _MACRO.items():
    for _i in _members:
        _INDIVIDUAL_TO_MACRO.setdefault(_i, (_m,))


@dataclass(frozen=True)
class LangInfo:
    code: str                 # lingua-rules directory name, e.g. "en", "ru"
    name: str
    iso639_3: str | None
    categories: tuple[str, ...]
    dir: Path


class RuleRepo:
    def __init__(self, cfg, rules_dir: Path | None = None) -> None:
        self.cfg = cfg
        # rules_dir defaults to the curated lingua-rules tree, but can point at a
        # generated-grammar tree (Tier B/C) with the identical layout.
        self.rules_dir: Path = Path(rules_dir) if rules_dir else cfg.rules_dir
        src = str(Path(cfg.lingua_rules_path) / "src")
        if src not in sys.path:
            sys.path.insert(0, src)
        # import the real engine (needs clingo + pyyaml)
        from lingua_rules.engine.runner import generate_forms  # noqa: E402
        self._generate_forms = generate_forms

    # ---- discovery -----------------------------------------------------------
    @functools.cache
    def languages(self) -> dict[str, LangInfo]:
        out: dict[str, LangInfo] = {}
        if not self.rules_dir.is_dir():
            return out
        for d in sorted(self.rules_dir.iterdir()):
            cfg_file = d / "lang.yaml"
            if not (d.is_dir() and cfg_file.is_file()):
                continue
            try:
                meta = yaml.safe_load(cfg_file.read_text(encoding="utf-8")) or {}
            except (OSError, yaml.YAMLError):
                continue
            cats = tuple(meta.get("categories", []) or [])
            out[d.name] = LangInfo(code=d.name, name=meta.get("name", d.name),
                                   iso639_3=meta.get("iso639_3"), categories=cats, dir=d)
        return out

    def has_rules(self, code: str) -> bool:
        li = self.languages().get(code)
        # A real (curated) language has at least one category with a non-empty .lp rule file.
        if not li:
            return False
        return any((li.dir / f"{c}.lp").is_file() and (li.dir / f"{c}.lp").stat().st_size > 0
                   for c in li.categories)

    def resolve(self, *, code: str | None = None, iso639_3: str | None = None) -> str | None:
        langs = self.languages()
        if code and code in langs:
            return code
        if iso639_3:
            # exact code first, then the ISO 639-3 macrolanguage <-> individual mapping:
            # detectors (LLMs, GlotLID) often answer the macrolanguage (swa, ara, fas, zho)
            # while lang.yaml names the individual language (swh, arb, pes, cmn), or vice versa
            for want in (iso639_3, *_MACRO.get(iso639_3, ()), *_INDIVIDUAL_TO_MACRO.get(iso639_3, ())):
                for c, li in langs.items():
                    if li.iso639_3 == want and self.has_rules(c):
                        return c
            for c, li in langs.items():
                if li.iso639_3 == iso639_3:
                    return c
        return None

    # ---- lexical data --------------------------------------------------------
    def _read_tsv(self, path: Path) -> list[dict]:
        if not path.is_file():
            return []
        with path.open(encoding="utf-8", newline="") as fh:
            return list(csv.DictReader(fh, delimiter="\t"))

    @functools.cache
    def exception_rows(self, code: str) -> tuple[tuple[str, str, str, str], ...]:
        """(lemma, features, form, category) for every exceptions.tsv row — the
        irregulars, which invert directly to form -> lemma."""
        li = self.languages().get(code)
        rows: list[tuple[str, str, str, str]] = []
        if not li:
            return tuple(rows)
        for cat in li.categories:
            for r in self._read_tsv(li.dir / "data" / f"{cat}.exceptions.tsv"):
                lemma, form = r.get("lemma"), r.get("form")
                if lemma and form:
                    rows.append((lemma, r.get("features", ""), form, cat))
        return tuple(rows)

    @functools.cache
    def lemmas(self, code: str) -> frozenset[str]:
        """Lemmas lingua-rules knows for this language (lexicon + exceptions)."""
        li = self.languages().get(code)
        out: set[str] = set()
        if not li:
            return frozenset(out)
        for cat in li.categories:
            for r in self._read_tsv(li.dir / "data" / f"{cat}.lexicon.tsv"):
                if r.get("lemma"):
                    out.add(r["lemma"])
            for r in self._read_tsv(li.dir / "data" / f"{cat}.exceptions.tsv"):
                if r.get("lemma"):
                    out.add(r["lemma"])
        return frozenset(out)

    @functools.cache
    def lemma_categories(self, code: str) -> dict[str, tuple[str, ...]]:
        """lemma -> the categories (nouns, verbs, ...) whose lexicon/exceptions list it,
        so a bare base-form reading can still be given a part of speech."""
        li = self.languages().get(code)
        out: dict[str, list[str]] = {}
        if not li:
            return {}
        for cat in li.categories:
            for kind in ("lexicon", "exceptions"):
                for r in self._read_tsv(li.dir / "data" / f"{cat}.{kind}.tsv"):
                    lm = r.get("lemma")
                    if lm and cat not in out.setdefault(lm, []):
                        out[lm].append(cat)
        return {k: tuple(v) for k, v in out.items()}

    @functools.cache
    def _dimensions(self, code: str) -> tuple[tuple[str, tuple[str, ...]], ...]:
        li = self.languages().get(code)
        if not li:
            return ()
        try:
            feats = yaml.safe_load((li.dir / "features.yaml").read_text(encoding="utf-8")) or {}
        except (OSError, yaml.YAMLError):
            return ()
        dims = feats.get("dimensions", {}) or {}
        out = []
        for name, spec in dims.items():
            vals = (spec or {}).get("values") or []
            if vals:
                out.append((name, tuple(vals)))
        return tuple(out)

    # ---- generation (drives the real engine; cached) -------------------------
    @functools.cache
    def generate(self, code: str, category: str, lemma: str, feature_str: str) -> str | None:
        feats = dict(kv.split("=", 1) for kv in feature_str.split("|") if "=" in kv)
        try:
            return self._generate_forms(self.rules_dir, code, category, lemma, feats).form
        except Exception:  # noqa: BLE001 — unknown feature / no rule / parse error == "no form"
            return None

    @functools.cache
    def _observed_keysets(self, code: str, category: str) -> tuple[tuple[str, ...], ...]:
        """Feature-key sets the language's OWN data uses for this category (exceptions.tsv and
        paradigms.tsv 'features' columns, 'k=v;k=v'). The engine only produces a form for the
        exact feature set a rule expects (e.g. Russian adjectives need case+gender+number), so
        these observed sets are the reliable map of the paradigm."""
        li = self.languages().get(code)
        if not li:
            return ()
        seen: dict[tuple[str, ...], None] = {}
        for kind in ("exceptions", "paradigms"):
            for r in self._read_tsv(li.dir / "data" / f"{category}.{kind}.tsv"):
                keys = tuple(sorted(kv.split("=", 1)[0].strip()
                                    for kv in (r.get("features") or "").replace("|", ";").split(";")
                                    if "=" in kv))
                if keys:
                    seen.setdefault(keys, None)
        return tuple(seen)

    def _probe_lemmas(self, code: str, category: str, n: int = 3) -> list[str]:
        """A few lexicon lemmas of DIFFERENT inflection classes (classes inflect differently)."""
        li = self.languages().get(code)
        rows = self._read_tsv(li.dir / "data" / f"{category}.lexicon.tsv") if li else []
        by_class: dict[str, str] = {}
        for r in rows:
            lm = r.get("lemma") or ""
            cls = next((v for k, v in r.items() if k != "lemma" and v), "")
            if lm and cls not in by_class:
                by_class[cls] = lm
        probes = list(by_class.values())[:n]
        if not probes:
            probes = sorted(lm for lm in self.lemmas(code))[:n] or ["test"]
        return probes

    @functools.cache
    def paradigm_slots(self, code: str, category: str) -> tuple[str, ...]:
        """Feature-strings ('dim=val|dim2=val2') that actually produce a form for this category.

        1. Key sets observed in the language's own exceptions/paradigms data, expanded over the
           values declared in features.yaml and kept only if the engine generates a form for at
           least one probe lemma (one per inflection class).
        2. Fallback when the data lists no feature sets: probe dimensions one at a time
           (the original method), capped at 2 active dimensions to bound the paradigm."""
        li = self.languages().get(code)
        if not li or category not in li.categories:
            return ()
        dims = dict(self._dimensions(code))
        probes = self._probe_lemmas(code, category)
        slots: dict[str, None] = {}
        for keys in self._observed_keysets(code, category):
            if len(keys) > 5 or any(k not in dims for k in keys):
                continue
            combos = list(itertools.product(*(dims[k] for k in keys)))
            if len(combos) > 400:                       # pathological cross product: skip
                continue
            for combo in combos:
                fs = "|".join(f"{k}={v}" for k, v in zip(keys, combo))
                if any(self.generate(code, category, pl, fs) for pl in probes):
                    slots.setdefault(fs, None)
        if slots:
            return tuple(slots)
        # no feature sets in the data: search dimension subsets of size 1..3 (smallest first),
        # keeping every slot the engine fills, within a fixed budget of engine calls
        budget = 2500
        names = list(dims)
        for k in (1, 2, 3):
            for subset in itertools.combinations(names, k):
                combos = list(itertools.product(*(dims[n] for n in subset)))
                if len(combos) > budget:
                    continue
                for combo in combos:
                    budget -= 1
                    fs = "|".join(f"{n}={v}" for n, v in zip(subset, combo))
                    if self.generate(code, category, probes[0], fs):
                        slots.setdefault(fs, None)
                if budget <= 0:
                    return tuple(slots)
        return tuple(slots)
