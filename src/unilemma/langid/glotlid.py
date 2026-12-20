"""Language detection with GlotLID (Kargaran et al., cis-lmu/glotlid; Apache-2.0 plus notices).

A fastText classifier over character n-grams for 2,411 ISO 639-3 languages (v4: 2,581
labels such as "rus_Cyrl"). It is the first detector in "auto" mode: fast (~0.1 ms), on-site
(no text leaves the host) and far more accurate than the LLM, which tended to answer the
topic of a text instead of its language, or the trigram matcher over our small lexicons.

Configured by ULEMMA_GLOTLID=<path to model_v4.bin>; without it (or without the optional
`fasttext` package) `available` is False and the pipeline falls back to the other
detectors. Predictions below ULEMMA_GLOTLID_MIN (default 0.5) and the non-language labels
(zxx_*, und_*) are not trusted and also fall back.
"""
from __future__ import annotations

import threading

from . import Detection
from ..normalize import dominant_script

_MODELS: dict[str, object] = {}          # path -> loaded model, shared by all pipelines
_FAILED: dict[str, str] = {}             # path -> why loading failed (never retried)
_LOCK = threading.Lock()


class GlotLIDUnavailable(RuntimeError):
    """lid="glotlid" was asked for but the model is not configured or failed to load."""


def _load(path: str):
    with _LOCK:
        if path in _FAILED:
            raise GlotLIDUnavailable(_FAILED[path])
        if path not in _MODELS:
            try:
                import fasttext                               # optional dependency
                fasttext.FastText.eprint = lambda *a, **k: None   # silence the load warning
                _MODELS[path] = fasttext.load_model(path)
            except Exception as exc:  # noqa: BLE001 - remember it: a 15 s retry per request under the lock would serialise every request
                _FAILED[path] = f"GlotLID model {path} failed to load: {exc}"
                raise GlotLIDUnavailable(_FAILED[path]) from exc
        return _MODELS[path]


class GlotLID:
    def __init__(self, repo, cfg, model=None) -> None:
        self.repo = repo
        self.cfg = cfg
        self._model = model                                   # injectable (tests)

    @property
    def available(self) -> bool:
        if self._model is not None:
            return True
        path = getattr(self.cfg, "glotlid_path", None)
        if not path or str(path) in _FAILED:
            return False
        try:
            import fasttext  # noqa: F401
        except ImportError:
            return False
        from pathlib import Path
        return Path(path).is_file()

    def model(self):
        if self._model is None:
            self._model = _load(str(self.cfg.glotlid_path))
        return self._model

    def predict(self, text: str, k: int = 3) -> list[tuple[str, str, float]]:
        """[(iso639_3, script, probability)] best first."""
        labels, probs = self.model().predict(" ".join(text.split()), k=k)
        out = []
        for lab, p in zip(labels, probs):
            iso, _, script = lab.removeprefix("__label__").partition("_")
            out.append((iso, script, float(p)))
        return out

    def why_unavailable(self) -> str:
        path = getattr(self.cfg, "glotlid_path", None)
        if not path:
            return "GlotLID is not configured on this server (ULEMMA_GLOTLID is not set)"
        return _FAILED.get(str(path)) or f"GlotLID model or the fasttext package is missing ({path})"

    def detect(self, text: str) -> Detection | None:
        if not self.available or not text.strip():
            return None
        try:
            best = self.predict(text, k=1)
        except Exception:  # noqa: BLE001 - a detector failure must not break lemmatization
            return None
        if not best:
            return None
        iso, _script, p = best[0]
        if iso in ("zxx", "und") or p < self.cfg.glotlid_min_prob:
            return None
        code = self.repo.resolve(iso639_3=iso)
        return Detection(code, iso, round(p, 3), "glotlid", dominant_script(text),
                         "known" if code else "unknown")
