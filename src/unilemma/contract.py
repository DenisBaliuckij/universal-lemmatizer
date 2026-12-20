"""The output contract — one shape for every tier, so callers never need to know
how a lemma was produced (design section 9)."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field


@dataclass
class Analysis:
    """One morphological reading of a surface form. A form can have several (Russian
    «книги»: gen.sg / nom.pl / acc.pl); choosing among them needs the sentence context,
    so all of them are returned for a parser or tagger to disambiguate."""
    lemma: str
    upos: str | None = None
    feats: str | None = None          # UD FEATS, e.g. "Case=Acc|Number=Plur"
    features: str | None = None       # the same reading in lingua-rules terms (lossless)
    confidence: float = 0.0
    origin: str = "fallback"


@dataclass
class TokenLemma:
    form: str
    lemma: str
    pos: str | None = None            # UPOS (UD v2), when the category is known
    features: str | None = None       # lingua-rules features every reading of `lemma` agrees on
    confidence: float = 0.0
    rule: str | None = None
    origin: str = "fallback"   # curated | generated | guessed | fallback
    feats: str | None = None          # UD FEATS every reading of `lemma` agrees on
    analyses: list[Analysis] = field(default_factory=list)   # all readings, best first


@dataclass
class LanguageTag:
    glottocode: str | None
    iso639_3: str | None
    status: str                 # known | generated | unknown
    confidence: float
    method: str                 # glotlid | interpretable | neural | hint | selected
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
    text: str | None = None            # the sentence itself (for CoNLL-U "# text =")
    notes: list[str] | None = None     # diagnostics, e.g. "rules_script_mismatch: ..."


@dataclass
class LemmatizeResult:
    segments: list[SegmentResult] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {"segments": [asdict(s) for s in self.segments]}

    def lemmas(self) -> list[str]:
        return [t.lemma for s in self.segments for t in s.tokens]
