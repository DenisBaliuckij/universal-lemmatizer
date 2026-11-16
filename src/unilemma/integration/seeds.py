"""Per-language seed lexicons — the few-shot exemplars for neural generation.

A seed is a tiny `<iso639_3>.tsv` of `surface_form<TAB>lemma` pairs for a language that has
no lingua-rules grammar. Measured finding (qwen3-4b, Swahili held-out): same-language seed
exemplars roughly double generation accuracy (33% -> 67%), while cross-lingual or same-family
exemplars *regress* it. So the generator uses only same-language seeds, and falls back to
zero-shot when none exists. Scanned at runtime like every other artifact, so dropping a new
`<iso>.tsv` into the seeds directory (bundled, or ULEMMA_SEEDS) is picked up with no code change.
"""
from __future__ import annotations

from pathlib import Path


class SeedRepo:
    def __init__(self, cfg) -> None:
        self.base: Path = Path(cfg.seeds_path)
        self._cache: dict[str, tuple[tuple[str, str], ...]] = {}
        self._indiv_to_macro: dict[str, str] = self._load_aliases()

    def _load_aliases(self) -> dict[str, str]:
        """individual ISO 639-3 -> macrolanguage code whose seed file covers it.

        Lets detection of an individual code (e.g. 'ekk' Estonian) reuse a seed harvested under
        the macrolanguage code ('est'), since NLP data (UniMorph) keys by the macro code."""
        out: dict[str, str] = {}
        p = self.base / "_macro_aliases.tsv"
        if not p.is_file():
            return out
        try:
            for line in p.read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                toks = line.replace("\t", " ").split()
                if len(toks) >= 2 and toks[0].isalpha() and toks[1].isalpha():
                    out[toks[0].lower()] = toks[1].lower()
        except OSError:
            pass
        return out

    def pairs(self, iso: str | None) -> tuple[tuple[str, str], ...]:
        """(form, lemma) exemplars for a language, or () if there is no seed for it."""
        if not iso:
            return ()
        iso = iso.lower()
        if iso in self._cache:
            return self._cache[iso]
        p = self.base / f"{iso}.tsv"
        if not p.is_file() and iso in self._indiv_to_macro:   # try macrolanguage seed
            p = self.base / f"{self._indiv_to_macro[iso]}.tsv"
        out: list[tuple[str, str]] = []
        if p.is_file():
            try:
                for line in p.read_text(encoding="utf-8").splitlines():
                    line = line.strip()
                    if not line or line.startswith("#"):
                        continue
                    parts = line.split("\t")
                    if len(parts) >= 2 and parts[0].strip() and parts[1].strip():
                        out.append((parts[0].strip(), parts[1].strip()))
            except OSError:
                out = []
        self._cache[iso] = tuple(out)
        return self._cache[iso]

    def languages(self) -> tuple[str, ...]:
        if not self.base.is_dir():
            return ()
        return tuple(sorted(p.stem for p in self.base.glob("*.tsv")
                            if not p.name.startswith("_")))
