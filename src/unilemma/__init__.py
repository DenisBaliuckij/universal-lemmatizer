"""Universal lemmatizer.

Pipeline (see the mother-of-lemmatizers design): text -> language detection ->
apply an existing lemmatizer, or generate one if absent -> lemmas. Detection and
generation each come in an interpretable and a neural variant. Grammar rules,
ontologies and prompts are pulled in dynamically from the lingua-rules, ontologies
and linguist-prompts repositories at runtime.

Quick use::

    import unilemma
    unilemma.lemmatize("The children play.").lemmas()      # ['the', 'child', 'play', ...]
    unilemma.lemmatize_pairs("The children play.")          # [('The','the'), ('children','child'), ...]
"""
from __future__ import annotations

from typing import TYPE_CHECKING

__version__ = "0.1.0"

if TYPE_CHECKING:  # avoid importing the (heavier) pipeline at package import time
    from .contract import LemmatizeResult

__all__ = ["lemmatize", "lemmatize_pairs", "__version__"]

_ENGINE = {}  # (lid, generation) -> UniversalLemmatizer, built lazily and reused


def _engine(lid: str = "auto", generation: str = "template"):
    key = (lid, generation)
    eng = _ENGINE.get(key)
    if eng is None:
        from .config import Config
        from .pipeline import UniversalLemmatizer
        eng = UniversalLemmatizer(Config(), lid=lid, generation=generation)
        _ENGINE[key] = eng
    return eng


def lemmatize(text: str, *, hint: str | None = None, lid: str = "auto",
              generation: str = "template") -> "LemmatizeResult":
    """Lemmatize ``text`` and return the full result contract (segments, tokens, language).

    ``hint`` forces a language (code or ISO 639-3); ``lid`` selects language detection
    (auto|interpretable|neural); ``generation`` selects the fallback generator for
    rule-less languages (template|neural). Runs fully offline when no LLM backend is set.
    """
    return _engine(lid, generation).lemmatize(text, hint_language=hint)


def lemmatize_pairs(text: str, *, hint: str | None = None, lid: str = "auto",
                    generation: str = "template") -> list[tuple[str, str]]:
    """Convenience: return a flat list of ``(surface_form, lemma)`` pairs across all segments."""
    res = lemmatize(text, hint=hint, lid=lid, generation=generation)
    return [(t.form, t.lemma) for s in res.segments for t in s.tokens]
