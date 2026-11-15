"""Tier A — lemmatize by *inverting* lingua-rules grammar rules.

lingua-rules generates forms (lemma -> form); lemmatization is the inverse. We build
the inverse two ways and combine them:

  1. Reverse index (exact): every irregular (exceptions.tsv) and every form of every
     known lemma (lexicon.tsv, generated through the real engine) maps form -> lemma.
  2. Generate-and-test guesser (productive): for an out-of-vocabulary word we hypothesise
     stems by undoing common suffixation, then *generate* each stem's paradigm and keep a
     stem only if it actually produces the surface form. The rules themselves decide what
     is valid — nothing about the morphology is re-encoded here.

A surface is preferred as the inflected form of a shorter lemma over being its own base
form, so "cats" lemmatises to "cat" rather than to "cats".
"""
from __future__ import annotations

import functools
from dataclasses import dataclass

from ..contract import TokenLemma
from ..integration.lingua_rules import RuleRepo


@dataclass(frozen=True)
class _Analysis:
    lemma: str
    category: str
    features: str
    origin: str          # curated | guessed
    confidence: float


class RuleBasedLemmatizer:
    def __init__(self, repo: RuleRepo, code: str) -> None:
        self.repo = repo
        self.code = code
        self._index = self._build_index()

    # ---- build the exact reverse index --------------------------------------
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

    # ---- OOV guesser (generate-and-test) ------------------------------------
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
        li = self.repo.languages().get(self.code)
        cats = li.categories if li else ()
        known = self.repo.lemmas(self.code)
        hits: list[_Analysis] = []
        for cand in self._candidate_stems(w):
            if cand == w:
                continue                      # a base-form reading is the last resort, below
            for cat in cats:
                for slot in self.repo.paradigm_slots(self.code, cat):
                    if self.repo.generate(self.code, cat, cand, slot) == w:
                        conf = 0.8 if cand in known else 0.62
                        hits.append(_Analysis(cand, cat, slot, "guessed", conf))
        if not hits:
            return None
        # prefer a known lemma, then the smallest change, then alphabetical
        hits.sort(key=lambda a: (a.lemma not in known, len(w) - len(a.lemma), a.lemma))
        return hits[0]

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
