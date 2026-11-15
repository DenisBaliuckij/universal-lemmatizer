"""Dynamic adapter onto the linguist-prompts repository.

linguist-prompts holds, per language, prompts for building a lemmatizer / an ontology
(languages/<name>/lemmatization/prompts.md, languages/<name>/building_lemmatizer*.md).
This adapter discovers them by scanning languages/, so a prompt added to the repo is
available immediately. Used by the neural generation path.
"""
from __future__ import annotations

import functools
from pathlib import Path


class PromptRepo:
    def __init__(self, cfg) -> None:
        self.base: Path = Path(cfg.prompts_path) / "languages"

    @functools.cache
    def languages(self) -> tuple[str, ...]:
        if not self.base.is_dir():
            return ()
        return tuple(sorted(d.name for d in self.base.iterdir() if d.is_dir()))

    def lemmatization_prompt(self, name: str | None) -> str | None:
        """Best available lemmatizer-building prompt for a language directory name."""
        if not name:
            return None
        d = self.base / name.lower()
        if not d.is_dir():
            return None
        candidates = [
            d / "lemmatization" / "prompts.md",
            *sorted(d.glob("building_lemmatizer*.md")),
            *sorted(d.glob("en_building_lemmatizer*.md")),
        ]
        for p in candidates:
            if p.is_file():
                try:
                    return p.read_text(encoding="utf-8")
                except OSError:
                    continue
        return None

    @staticmethod
    def generic_building_prompt() -> str:
        return ("Act as a computational morphologist. Given a word list in the named "
                "language, return the dictionary citation form (lemma) of each word. Use "
                "the provided linguistic ontology and any template grammar as evidence. "
                "Respond ONLY as a JSON object mapping each surface form to its lemma.")
