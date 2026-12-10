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
_RATIOS = (0.5, 0.6, 0.7, 0.8, 0.9)   # candidate majority thresholds for the script guesser
_BASE_SHARE = 0.5          # self-check mix: share of test words that already are lemmas
_MARGIN = 0.02             # guesser must beat leaving the word unchanged by this much
_FOLDS = 5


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
        self._scripts = self._learn_scripts(self._pairs())
        self.guesser = self._load_or_run_self_check()   # {"min_ratio": float|None, ...}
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
    def _pairs(self) -> list[tuple[str, str, str]]:
        """(form, lemma, category) for every single-word entry of the reverse index."""
        return [(form, a.lemma.lower(), a.category)
                for form, analyses in self._index.items() if " " not in form for a in analyses]

    @staticmethod
    def _learn_scripts(pairs) -> dict[str, Counter]:
        """ending -> Counter of (strip, add, category) over (form, lemma) pairs, identity pairs
        included, so 'this ending is usually already a lemma' competes too."""
        scripts: dict[str, Counter] = defaultdict(Counter)
        for form, lemma, cat in pairs:
            p = 0
            while p < min(len(form), len(lemma)) and form[p] == lemma[p]:
                p += 1
            if p < 2 and form != lemma:                # suppletive (иду/идти): not a productive script
                continue
            script = (len(form) - p, lemma[p:], cat)
            for k in range(1, min(_MAX_CTX, len(form) - 1) + 1):
                scripts[form[-k:]][script] += 1
        return scripts

    @staticmethod
    def _apply_scripts(scripts, w: str, min_ratio: float) -> _Analysis | None:
        for k in range(min(_MAX_CTX, len(w) - 1), 0, -1):
            c = scripts.get(w[-k:])
            if not c:
                continue
            total = sum(c.values())
            (strip, add, cat), n = c.most_common(1)[0]
            if n < 2 or n / total < min_ratio:
                continue                               # ambiguous at this ending: back off shorter
            if strip >= len(w) - 1:
                return None
            lemma = (w[:-strip] if strip else w) + add
            conf = round(0.45 + 0.3 * (n / total), 2)
            return _Analysis(lemma, cat, "", "guessed", conf)
        return None

    def _script_guess(self, w: str) -> _Analysis | None:
        ratio = self.guesser.get("min_ratio")
        if ratio is None:
            return None                                # self-check: guessing loses here
        return self._apply_scripts(self._scripts, w, ratio)

    # ---- per-language self-check of the script guesser ------------------------
    def self_check(self) -> dict:
        """Decide, from the language's OWN rules only, whether and how strictly to guess.

        Lemmas are split into folds; scripts are learned without a fold and tested on that
        fold's words: its lemmas' base forms (a correct guesser leaves them alone) and its
        inflected forms (a correct guesser restores the lemma). Scored on a mix with
        _BASE_SHARE base forms, against leaving every word unchanged (= _BASE_SHARE).
        Picks the majority threshold with the best score; switches guessing off when no
        threshold beats the unchanged-word baseline by _MARGIN."""
        pairs = self._pairs()
        by_lemma: dict[str, list[tuple[str, str, str]]] = defaultdict(list)
        for pr in pairs:
            by_lemma[pr[1]].append(pr)
        lemmas = sorted(lm for lm, prs in by_lemma.items() if any(f != lm for f, _, _ in prs))
        fold = {lm: int(hashlib.md5(lm.encode()).hexdigest(), 16) % _FOLDS for lm in lemmas}
        base_ok = Counter(); infl_ok = Counter(); n_base = n_infl = 0
        for f in range(_FOLDS):
            test = [lm for lm in lemmas if fold[lm] == f]
            if not test:
                continue
            held = set(test)
            scripts = self._learn_scripts([pr for pr in pairs if pr[1] not in held])
            for lm in test:
                n_base += 1
                infl = {form for form, _, _ in by_lemma[lm] if form != lm}
                n_infl += len(infl)
                for r in _RATIOS:
                    g = self._apply_scripts(scripts, lm, r)
                    base_ok[r] += (g is None or g.lemma == lm)
                    for form in infl:
                        g = self._apply_scripts(scripts, form, r)
                        infl_ok[r] += (g is not None and g.lemma == lm)
        result = {"min_ratio": None, "test_lemmas": n_base, "test_forms": n_infl,
                  "baseline": _BASE_SHARE, "score": _BASE_SHARE, "by_ratio": {}}
        if n_base < 10 or n_infl < 20:
            result["reason"] = "too little data to check: guessing off"
            return result
        best = None
        for r in _RATIOS:
            sb, si = base_ok[r] / n_base, infl_ok[r] / n_infl
            score = _BASE_SHARE * sb + (1 - _BASE_SHARE) * si
            result["by_ratio"][str(r)] = {"base_kept": round(sb, 3), "inflected_fixed": round(si, 3),
                                         "score": round(score, 3)}
            if best is None or score > best[1] + 1e-9:
                best = (r, score)
        if best and best[1] > _BASE_SHARE + _MARGIN:
            result.update(min_ratio=best[0], score=round(best[1], 3), reason="guessing beats unchanged")
        else:
            result["reason"] = "guessing does not beat leaving words unchanged: off"
        return result

    def _load_or_run_self_check(self) -> dict:
        cf = self._cache_file()
        sf = cf.with_name(cf.name.replace(".json", ".selfcheck.json")) if cf else None
        if sf and sf.is_file():
            try:
                return json.loads(sf.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                pass
        res = self.self_check()
        if sf:
            try:
                sf.write_text(json.dumps(res), encoding="utf-8")
            except OSError:
                pass
        return res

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
