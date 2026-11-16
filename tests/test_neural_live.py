"""Live smoke tests for the neural paths against a REAL OpenAI-compatible backend
(the lab GPU LLM on the GPU host). Skipped unless ULEMMA_LLM_URL is set, so offline and
CI runs are unaffected — these only fire where the GPU is actually reachable.

On the GPU host (GPU at localhost), inside the lab network so no data leaves:

    set -a; . scripts/lab-gpu.env; set +a
    PYTHONPATH=src python -m pytest tests/test_neural_live.py -v
"""
import os

import pytest

from unilemma.config import Config
from unilemma.generate.neural import NeuralGenerator
from unilemma.integration.lingua_rules import RuleRepo
from unilemma.integration.ontologies import OntologyRepo
from unilemma.integration.prompts import PromptRepo
from unilemma.langid.neural import NeuralLID
from unilemma.llm import LLMClient
from unilemma.pipeline import UniversalLemmatizer

pytestmark = pytest.mark.skipif(
    not os.getenv("ULEMMA_LLM_URL"),
    reason="set ULEMMA_LLM_URL (lab GPU) to run live neural tests",
)


@pytest.fixture(scope="module")
def cfg():
    return Config()


def test_backend_reachable(cfg):
    """The configured endpoint answers an OpenAI-compatible chat call."""
    llm = LLMClient(cfg)
    assert llm.available
    out = llm.complete("Reply with exactly the single word: pong", "ping")
    assert out is not None and "pong" in out.lower()


@pytest.mark.parametrize("text,iso", [
    ("The children were playing with the boxes.", "eng"),
    ("Кошки бегали по дому весь день.", "rus"),
])
def test_neural_lid_identifies_language(cfg, text, iso):
    """Neural LID returns the right ISO 639-3 code, tagged method='neural'."""
    lid = NeuralLID(RuleRepo(cfg), LLMClient(cfg))
    det = lid.detect(text)
    assert det is not None
    assert det.method == "neural"
    assert det.iso639_3 == iso


def test_neural_generation_produces_lemmas(cfg):
    """Neural generation (Tier C) asks the GPU for citation forms and parses them."""
    gen = NeuralGenerator(RuleRepo(cfg), PromptRepo(cfg), OntologyRepo(cfg),
                          LLMClient(cfg), cfg)
    toks = gen.lemmatize(["gatos", "casas", "perros"], iso="spa", name="spanish")
    assert toks is not None
    lemmas = {t.form: t.lemma for t in toks}
    assert lemmas["gatos"] == "gato"
    assert lemmas["casas"] == "casa"
    assert all(t.origin == "generated" for t in toks)


def test_pipeline_neural_lid_routes_to_tier_a(cfg):
    """End to end: neural detection -> a language with rules -> Tier A lemmatizer."""
    ul = UniversalLemmatizer(cfg, lid="neural")
    res = ul.lemmatize("The mice were hiding.")
    seg = res.segments[0]
    assert seg.language.method == "neural"
    assert seg.tier == "A"
    assert "mouse" in res.lemmas()
