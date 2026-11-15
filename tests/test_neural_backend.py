"""The neural branches with a stubbed backend (no real LLM needed)."""
import pytest

from unilemma.config import Config
from unilemma.integration.lingua_rules import RuleRepo
from unilemma.pipeline import UniversalLemmatizer


@pytest.fixture(scope="module")
def have_en():
    if "en" not in RuleRepo(Config()).languages():
        pytest.skip("lingua-rules checkout not found")


def test_neural_lid_routes_to_tier_a(have_en, monkeypatch):
    cfg = Config()
    cfg.llm_url = "http://stub"            # makes the backend "available"
    ul = UniversalLemmatizer(cfg, lid="neural")
    monkeypatch.setattr(ul.llm, "complete", lambda system, user, **k: "eng")
    res = ul.lemmatize("children play")
    seg = res.segments[0]
    assert seg.language.method == "neural" and seg.language.iso639_3 == "eng"
    assert seg.tier == "A" and "child" in res.lemmas()


def test_neural_generation_uses_backend_json(have_en, monkeypatch):
    cfg = Config()
    cfg.llm_url = "http://stub"
    ul = UniversalLemmatizer(cfg, lid="interpretable", generation="neural")
    # force the generation path and stub the model's JSON answer
    monkeypatch.setattr(ul.neural_gen.llm, "complete_json",
                        lambda system, user, **k: {"gatos": "gato", "casas": "casa"})
    toks = ul.neural_gen.lemmatize(["gatos", "casas"], iso="spa", name="spanish", donor_code="en")
    assert [t.lemma for t in toks] == ["gato", "casa"]
    assert all(t.origin == "generated" for t in toks)
