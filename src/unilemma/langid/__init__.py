"""Language detection — two approaches (interpretable corpus-match, neural) behind one
Detection result, plus open-set rejection (design section 3)."""
from dataclasses import dataclass


@dataclass
class Detection:
    code: str | None          # lingua-rules language code, or None if unknown
    iso639_3: str | None
    confidence: float
    method: str               # interpretable | neural | hint | selected
    script: str
    status: str               # known | unknown
