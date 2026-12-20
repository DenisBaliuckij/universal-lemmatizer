"""Runtime configuration — the seam that makes integration *dynamic*.

Every external artifact set (grammar rules, ontologies, prompts, raw corpus, the
neural backend) is located by a path/URL resolved here, from environment variables
with local-checkout defaults. Nothing about which languages, rules or prompts exist
is hard-coded: the integration layer discovers them by scanning these locations at
runtime, so dropping a new language into lingua-rules or a new prompt into
linguist-prompts is picked up with no code change.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

_REPOS = Path(os.getenv("ULEMMA_REPOS_ROOT", r"C:\Repositories"))


def _path(env: str, default: Path) -> Path:
    v = os.getenv(env)
    return Path(v) if v else default


@dataclass
class Config:
    # --- artifact sources (dynamically scanned; see integration/*) ---
    lingua_rules_path: Path = field(default_factory=lambda: _path("ULEMMA_LINGUA_RULES", _REPOS / "lingua-rules"))
    ontologies_path: Path = field(default_factory=lambda: _path("ULEMMA_ONTOLOGIES", _REPOS / "ontologies"))
    prompts_path: Path = field(default_factory=lambda: _path("ULEMMA_LINGUIST_PROMPTS", _REPOS / "linguist-prompts"))
    corpus_path: Path | None = field(default_factory=lambda: (_path("ULEMMA_CORPUS", Path("")) if os.getenv("ULEMMA_CORPUS") else None))
    # bundled per-language sample corpora (<iso639_3>.txt) — the offline evidence the
    # interpretable detector matches against; an external corpus_path extends it.
    corpus_samples_path: Path = field(default_factory=lambda: Path(__file__).parent / "corpus_samples")
    # per-language seed lexicons (<iso639_3>.tsv, form<TAB>lemma) — few-shot exemplars for the
    # neural generator; same-language seeds lift quality, cross-lingual ones hurt, so only these.
    seeds_path: Path = field(default_factory=lambda: _path("ULEMMA_SEEDS", Path(__file__).parent / "seeds"))
    # where generated/provisional grammars are written (own tier, kept apart from curated rules)
    generated_path: Path = field(default_factory=lambda: _path("ULEMMA_GENERATED", _REPOS / "universal-lemmatizer" / "generated-grammars"))
    # GlotLID language identification (fastText model file, e.g. model_v4.bin); optional
    glotlid_path: Path | None = field(default_factory=lambda: Path(os.environ["ULEMMA_GLOTLID"]) if os.getenv("ULEMMA_GLOTLID") else None)
    glotlid_min_prob: float = field(default_factory=lambda: float(os.getenv("ULEMMA_GLOTLID_MIN", "0.5")))
    # the published standalone per-language modules (lemmatizers/<ISO 639-3>.py)
    modules_path: Path = field(default_factory=lambda: _path("ULEMMA_MODULES", Path(__file__).resolve().parents[2] / "lemmatizers"))

    # --- neural backend (OpenAI-compatible; e.g. the lab GPU LLM). Optional. ---
    llm_url: str | None = field(default_factory=lambda: os.getenv("ULEMMA_LLM_URL"))
    # default model = the one deployed on the lab GPU (the GPU host); override via env
    llm_model: str = field(default_factory=lambda: os.getenv("ULEMMA_LLM_MODEL", "qwen3:4b-instruct-2507-q4_K_M"))
    llm_api_key: str | None = field(default_factory=lambda: os.getenv("ULEMMA_LLM_API_KEY"))
    llm_timeout: float = field(default_factory=lambda: float(os.getenv("ULEMMA_LLM_TIMEOUT", "60")))
    # cap generated-answer length (num_predict/max_tokens) so a model can't run on past the timeout
    llm_max_tokens: int = field(default_factory=lambda: int(os.getenv("ULEMMA_LLM_MAX_TOKENS", "1024")))
    # number of few-shot exemplars shown to the neural generator (0 disables); lifts small-model quality
    llm_fewshot: int = field(default_factory=lambda: int(os.getenv("ULEMMA_LLM_FEWSHOT", "8")))
    # also ask the neural generator for UPOS + UD FEATS per word (off by default: the lemma-only
    # prompt is the one that was measured; a longer answer may cost a small model accuracy)
    llm_morph: bool = field(default_factory=lambda: os.getenv("ULEMMA_LLM_MORPH", "") in ("1", "true", "yes"))

    # --- detection thresholds (open-set rejection, design section 3) ---
    lid_min_score: float = field(default_factory=lambda: float(os.getenv("ULEMMA_LID_MIN_SCORE", "0.015")))

    @property
    def rules_dir(self) -> Path:
        """The lingua-rules `rules/` directory (per-language ASP + data)."""
        return self.lingua_rules_path / "rules"

    @property
    def llm_enabled(self) -> bool:
        return bool(self.llm_url)
