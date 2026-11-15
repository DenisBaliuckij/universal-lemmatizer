"""Dynamic adapter onto the ontologies repository.

ontologies/files/OntoLing.json is the general GOLD-based linguistics ontology; per-language
instances (OntoKon.json for Konabère, etc.) share its shape and carry meta.iso_code. This
adapter surfaces the Morphology section as compact evidence for the neural generation prompt,
and finds a language-specific ontology by ISO code when one exists. Discovered by scanning
files/, so a new OntoXyz.json is picked up with no change here.
"""
from __future__ import annotations

import functools
import json
from pathlib import Path


class OntologyRepo:
    def __init__(self, cfg) -> None:
        self.files: Path = Path(cfg.ontologies_path) / "files"

    @functools.cache
    def _load_all(self) -> tuple[dict, ...]:
        docs = []
        if self.files.is_dir():
            for p in sorted(self.files.glob("*.json")):
                try:
                    docs.append(json.loads(p.read_text(encoding="utf-8")))
                except (OSError, json.JSONDecodeError):
                    continue
        return tuple(docs)

    def general_morphology(self, max_chars: int = 1500) -> str:
        for doc in self._load_all():
            morph = doc.get("Morphology")
            if morph and not doc.get("meta", {}).get("iso_code"):   # the base ontology
                return json.dumps(morph, ensure_ascii=False)[:max_chars]
        return ""

    def language_ontology(self, iso639_3: str | None) -> dict | None:
        if not iso639_3:
            return None
        for doc in self._load_all():
            if doc.get("meta", {}).get("iso_code") == iso639_3:
                return doc
        return None
