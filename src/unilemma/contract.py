"""The output contract — one shape for every tier, so callers never need to know
how a lemma was produced (design section 9)."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field


@dataclass
class TokenLemma:
    form: str
    lemma: str
    pos: str | None = None
    features: str | None = None
    confidence: float = 0.0
    rule: str | None = None
    origin: str = "fallback"   # curated | generated | guessed | fallback


@dataclass
class LanguageTag:
    glottocode: str | None
    iso639_3: str | None
    status: str                 # known | generated | unknown
    confidence: float
    method: str                 # interpretable | neural | hint | ensemble
    script: str | None = None
    embedded: str | None = None


@dataclass
class GrammarRef:
    id: str
    status: str                 # curated | provisional
    sources: list[str] = field(default_factory=list)


@dataclass
class SegmentResult:
    span: list[int]
    language: LanguageTag
    tier: str                   # A | B | C | none
    grammar: GrammarRef | None
    tokens: list[TokenLemma] = field(default_factory=list)
    donors: list[dict] | None = None   # for unknown languages: ranked relatives


@dataclass
class LemmatizeResult:
    segments: list[SegmentResult] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {"segments": [asdict(s) for s in self.segments]}

    def lemmas(self) -> list[str]:
        return [t.lemma for s in self.segments for t in s.tokens]
