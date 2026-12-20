"""Neural language detection — ask the configured LLM for an ISO 639-3 code.

Pluggable: with no LLM endpoint (or on any failure) `detect` returns None and the
pipeline falls back to the interpretable detector. Kept deliberately thin — a production
build would swap in GlotLID/OpenLID here (design section 3); the seam is the same.
"""
from __future__ import annotations

from . import Detection
from ..normalize import dominant_script

_SYSTEM = ("You are a language identifier. Identify the language the text is WRITTEN in "
           "(its words and grammar). Ignore what the text is about: names of countries, "
           "people, places or languages mentioned in it do not matter. Reply with a single "
           "ISO 639-3 language code (three lowercase letters) and nothing else. "
           "If unsure, reply 'und'.")


class NeuralLID:
    def __init__(self, repo, llm) -> None:
        self.repo = repo
        self.llm = llm

    @property
    def available(self) -> bool:
        return self.llm.available

    def detect(self, text: str) -> Detection | None:
        if not self.llm.available:
            return None
        raw = self.llm.complete(_SYSTEM, text[:2000])
        if not raw:
            return None
        iso = "".join(ch for ch in raw.strip().lower() if ch.isalpha())[:3]
        script = dominant_script(text)
        if len(iso) != 3 or iso == "und":
            return Detection(None, None, 0.0, "neural", script, "unknown")
        code = self.repo.resolve(iso639_3=iso)
        status = "known" if code else "unknown"
        return Detection(code, iso, 0.85, "neural", script, status)
