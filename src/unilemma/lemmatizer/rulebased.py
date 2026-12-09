"""Tier A — lemmatize by *inverting* lingua-rules grammar rules.

lingua-rules generates forms (lemma -> form); lemmatization is the inverse. We build
the inverse three ways and combine them:

  1. Reverse index (exact): every irregular (exceptions.tsv) and every form of every
     known lemma (lexicon.tsv, generated through the real engine) maps form -> lemma.
  2. Generate-and-test guesser (productive, verified): for an out-of-vocabulary word we
     hypothesise stems by undoing common suffixation, then *generate* each stem's paradigm
     and keep a stem only if it actually produces the surface form. Engine calls are
     costly, so this runs only when the language's paradigm is small.
  3. Learned edit scripts (productive, fast): from the reverse index we learn, per word
     ending, how a form is turned into its lemma ("strip k chars, add s" — e.g. Russian
     -ого -> -ый). An OOV word takes the majority script of its longest known ending.
     The scripts come only from the language's own rules, nothing is hand-encoded.

A surface is preferred as the inflected form of a shorter lemma over being its own base
form, so "cats" lemmatises to "cat" rather than to "cats".

The reverse index is expensive to build (one engine call per lemma x paradigm slot), so it
can be cached on disk: set ULEMMA_INDEX_CACHE to a directory. The cache key includes a
signature of the language's rule files, so editing the rules invalidates it.
"""
from __future__ import annotations

import functools
import hashlib
import json
import os
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

from ..contract import TokenLemma
from ..integration.lingua_rules import RuleRepo

_MAX_CTX = 6               # longest word ending used as context for an edit script
_GT_MAX_SLOTS = 12         # run generate-and-test only when the paradigm is this small
_INDEX_VERSION = 2         # bump when the index format/derivation changes


@dataclass(frozen=True)
class _Analysis:
    lemma: str
    category: str
    features: str
    origin: str          # curated | guessed
    confidence: float


def _signature(lang_dir: Path) -> str:
    h = hashlib.sha1(str(_INDEX_VERSION).encode())
    for f in sorted(p for p in lang_dir.rglob("*") if p.is_file()):
        st = f.stat()
        h.update(f"{f.relative_to(lang_dir)}:{st.st_size}:{int(st.st_mtime)}".encode())
    return h.hexdigest()[:16]


class RuleBasedLemmatizer:
    def __init__(self, repo: RuleRepo, code: str) -> None:
        self.repo = repo
        self.code = code
        self._index = self._load_or_build_index()
        self._scripts = self._learn_scripts()
        li = repo.languages().get(code)
        self._cats = li.categories if li else ()
        self._gt_ok = sum(len(repo.paradigm_slots(code, c)) for c in self._cats) <= _GT_MAX_SLOTS

    # ---- reverse index (exact), optionally cached on disk ---------------------
    def _cache_file(self) -> Path | None:
        root = os.getenv("ULEMMA_INDEX_CACHE")
        li = self.repo.languages().get(self.code)
        if not root or not li:
            return None
        return Path(root) / f"{self.code}.{_signature(li.dir)}.json"

    def _load_or_build_index(self) -> dict[str, list[_Analysis]]:
        cf = self._cache_file()
        if cf and cf.is_file():
            try:
                raw = json.loads(cf.read_text(encoding="utf-8"))
                return {f: [_Analysis(*a) for a in ans] for f, ans in raw.items()}
            except (OSError, ValueError, TypeError):
                pass
        idx = self._build_index()
        if cf:
            try:
                cf.parent.mkdir(parents=True, exist_ok=True)
                tmp = cf.with_suffix(".tmp")
                tmp.write_text(json.dumps({f: [[a.lemma, a.category, a.features, a.origin, a.confidence]
                                               for a in ans] for f, ans in idx.items()},
                                          ensure_ascii=False), encoding="utf-8")
                tmp.replace(cf)
            except OSError:
                pass
        return idx

    def _build_index(self) -> dict[str, list[_Analysis]]:
        idx: dict[str, list[_Analysis]] = {}

        def add(form: str, an: _Analysis) -> None:
            idx.setdefault(form.lower(), []).append(an)

        # irregulars invert directly
        for lemma, feats, form, cat in self.repo.exception_rows(self.code):
            add(form, _Analysis(lemma, cat, feats, "curated", 0.97))
        # every known lemma: itself (base) + its full generated paradigm
        li = self.repo.languages().get(self.code)
        cats = li.categories if li else ()
        for lemma in self.repo.lemmas(self.code):
            add(lemma, _Analysis(lemma, "", "", "curated", 0.9))        # base form
            for cat in cats:
                for slot in self.repo.paradigm_slots(self.code, cat):
                    form = self.repo.generate(self.code, cat, lemma, slot)
                    if form:
                        add(form, _Analysis(lemma, cat, slot, "curated", 0.95))
        return idx

    # ---- learned edit scripts (fast OOV guesser) ------------------------------
    def _learn_scripts(self) -> dict[str, Counter]:
        """ending -> Counter of (strip, add, category) over every (form, lemma) in the index,
        identity pairs included, so 'this ending is usually already a lemma' competes too."""
        scripts: dict[str, Counter] = defaultdict(Counter)
        for form, analyses in self._index.items():
            if " " in form:
                continue
            for a in analyses:
                lemma = a.lemma.lower()
                p = 0
                while p < min(len(form), len(lemma)) and form[p] == lemma[p]:
                    p += 1
                if p < 2 and form != lemma:            # suppletive (иду/идти): not a productive script
                    continue
                script = (len(form) - p, lemma[p:], a.category)
                for k in range(1, min(_MAX_CTX, len(form) - 1) + 1):
                    scripts[form[-k:]][script] += 1
        return scripts

    def _script_guess(self, w: str) -> _Analysis | None:
        for k in range(min(_MAX_CTX, len(w) - 1), 0, -1):
            c = self._scripts.get(w[-k:])
            if not c:
                continue
            total = sum(c.values())
            (strip, add, cat), n = c.most_common(1)[0]
            if n < 2 or n / total < 0.5:
                continue                               # ambiguous at this ending: back off shorter
            if strip >= len(w) - 1:
                return None
            lemma = (w[:-strip] if strip else w) + add
            conf = round(0.45 + 0.3 * (n / total), 2)
            return _Analysis(lemma, cat, "", "guessed", conf)
        return None

    # ---- generate-and-test guesser (verified, costly) -------------------------
    @staticmethod
    def _candidate_stems(w: str) -> list[str]:
        cands = {w}
        for k in (1, 2, 3):
            if len(w) > k + 1:
                stem = w[:-k]
                cands.update({stem, stem + "e", stem + "y"})
        return [c for c in cands if c.isalpha()]

    @functools.lru_cache(maxsize=4096)
    def _guess(self, w: str) -> _Analysis | None:
        if self._gt_ok:
            known = self.repo.lemmas(self.code)
            hits: list[_Analysis] = []
            for cand in self._candidate_stems(w):
                if cand == w:
                    continue                      # a base-form reading is the last resort
                for cat in self._cats:
                    for slot in self.repo.paradigm_slots(self.code, cat):
                        if self.repo.generate(self.code, cat, cand, slot) == w:
                            conf = 0.8 if cand in known else 0.62
                            hits.append(_Analysis(cand, cat, slot, "guessed", conf))
            if hits:
                # prefer a known lemma, then the smallest change, then alphabetical
                hits.sort(key=lambda a: (a.lemma not in known, len(w) - len(a.lemma), a.lemma))
                return hits[0]
        return self._script_guess(w)

    # ---- public API ----------------------------------------------------------
    def analyze(self, word: str) -> TokenLemma:
        w = word.lower()
        if w in self._index:
            # prefer inflected-form-of-shorter-lemma over the base reading
            best = min(self._index[w], key=lambda a: (a.lemma == w, -a.confidence, len(a.lemma)))
            return TokenLemma(form=word, lemma=best.lemma, features=best.features or None,
                              confidence=best.confidence, rule=best.category or None,
                              origin=best.origin)
        guess = self._guess(w)
        if guess:
            return TokenLemma(form=word, lemma=guess.lemma, features=guess.features or None,
                              confidence=guess.confidence, rule=guess.category or None,
                              origin=guess.origin)
        return TokenLemma(form=word, lemma=w, confidence=0.3, origin="fallback")

    def lemmatize(self, words: list[str]) -> list[TokenLemma]:
        return [self.analyze(w) for w in words]
