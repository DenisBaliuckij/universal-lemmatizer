"""Interpretable language detection — match the text against the languages we already
have evidence for (design: "по совпадению с языковым корпусом").

For every language lingua-rules covers, we build a character-trigram profile from the
material we hold for it (lemmas, irregular forms, and forms generated from its own
rules). The input is scored by cosine similarity against each profile, gated by Unicode
script, with an open-set threshold so a language we have no profile for returns "unknown"
rather than a confident wrong guess. Transparent and inspectable — no opaque model.
"""
from __future__ import annotations

import functools
import math
from collections import Counter
from pathlib import Path

from . import Detection
from ..normalize import dominant_script


def _trigrams(words) -> Counter:
    c: Counter = Counter()
    for w in words:
        s = f" {w} "
        for i in range(len(s) - 2):
            c[s[i:i + 3]] += 1
    return c


def _cosine(a: Counter, b: Counter) -> float:
    if not a or not b:
        return 0.0
    common = set(a) & set(b)
    dot = sum(a[k] * b[k] for k in common)
    na = math.sqrt(sum(v * v for v in a.values()))
    nb = math.sqrt(sum(v * v for v in b.values()))
    return dot / (na * nb) if na and nb else 0.0


class InterpretableLID:
    def __init__(self, repo, cfg) -> None:
        self.repo = repo
        self.cfg = cfg

    def _corpus_words(self, iso: str | None, code: str) -> list[str]:
        """Tokens from any held corpus for this language: the bundled sample plus an
        external corpus (ULEMMA_CORPUS/<iso|code>.txt or .../<iso>/*.txt) when provided."""
        words: list[str] = []
        paths = []
        for key in filter(None, (iso, code)):
            paths.append(Path(self.cfg.corpus_samples_path) / f"{key}.txt")
            if self.cfg.corpus_path:
                paths.append(Path(self.cfg.corpus_path) / f"{key}.txt")
                paths.append(Path(self.cfg.corpus_path) / key)
        for p in paths:
            files = ([p] if p.is_file() else sorted(p.glob("*.txt")) if p.is_dir() else [])
            for f in files:
                try:
                    words.extend(f.read_text(encoding="utf-8").lower().split())
                except OSError:
                    continue
        return words

    @functools.cached_property
    def _profiles(self) -> dict[str, tuple[str, Counter, str | None, frozenset]]:
        """code -> (script, trigram_profile, iso639_3, known_forms). Built from held material:
        a language's corpus sample (strong) and/or its lingua-rules lexicon (weak)."""
        prof: dict[str, tuple[str, Counter, str | None, frozenset]] = {}
        for code, li in self.repo.languages().items():
            if not self.repo.has_rules(code):
                continue
            lemmas = self.repo.lemmas(code)
            corpus = self._corpus_words(li.iso639_3, code)
            # need either a corpus sample or a real lexicon to form a usable profile
            if not corpus and len(lemmas) < 8:
                continue
            forms = set(lemmas) | set(corpus)
            for _lemma, _f, form, _c in self.repo.exception_rows(code):
                forms.add(form.lower())
            if not forms:
                continue
            bag = list(forms) + corpus          # corpus words counted with their frequency
            prof[code] = (dominant_script(" ".join(forms)), _trigrams(bag),
                          li.iso639_3, frozenset(forms))
        return prof

    def detect(self, text: str) -> Detection:
        script = dominant_script(text)
        tokens = text.lower().split()
        qt = _trigrams(tokens)
        ntok = max(1, len(tokens))
        best = (None, None, 0.0)   # code, iso, score
        for code, (lang_script, profile, iso, known) in self._profiles.items():
            if lang_script != script:
                continue                      # script gate (design 3.1)
            # Trigram shape + lexical overlap: how many input words this language actually
            # knows. Overlap is the decisive "match against the corpus" signal when present.
            overlap = sum(1 for w in tokens if w in known) / ntok
            score = _cosine(qt, profile) + overlap
            if score > best[2]:
                best = (code, iso, score)
        if best[0] is None or best[2] < self.cfg.lid_min_score:
            return Detection(None, None, round(best[2], 3), "interpretable", script, "unknown")
        return Detection(best[0], best[1], round(best[2], 3), "interpretable", script, "known")
