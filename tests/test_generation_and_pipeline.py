import pytest

from unilemma.config import Config
from unilemma.generate.neural import NeuralGenerator
from unilemma.generate.template import TemplateAdapter
from unilemma.integration.lingua_rules import RuleRepo
from unilemma.langid.neural import NeuralLID
from unilemma.lemmatizer.rulebased import RuleBasedLemmatizer
from unilemma.llm import LLMClient
from unilemma.pipeline import UniversalLemmatizer


@pytest.fixture(scope="module")
def repo():
    r = RuleRepo(Config())
    if "en" not in r.languages():
        pytest.skip("lingua-rules checkout not found")
    return r


def test_template_adaptation_clones_donor_and_lemmatizes(repo, tmp_path):
    cfg = Config()
    cfg.generated_path = tmp_path / "generated"
    adapter = TemplateAdapter(repo, cfg)
    ref = adapter.adapt(target_code="tst", target_iso="tst", donor_code="en", target_name="Testish")
    assert ref.status == "provisional" and "template-adaptation" in ref.sources
    gen_repo = adapter.repo_for_generated()
    lem = RuleBasedLemmatizer(gen_repo, "tst")
    # borrowed English rules still invert: a regular plural lemmatizes via the clone
    assert lem.analyze("cats").lemma == "cat"


def test_neural_paths_are_graceful_without_backend(repo):
    cfg = Config()
    cfg.llm_url = None
    llm = LLMClient(cfg)
    assert llm.available is False
    assert NeuralLID(repo, llm).detect("hello world") is None
    ng = NeuralGenerator(repo, __import__("unilemma.integration.prompts", fromlist=["PromptRepo"]).PromptRepo(cfg),
                         __import__("unilemma.integration.ontologies", fromlist=["OntologyRepo"]).OntologyRepo(cfg),
                         llm, cfg)
    assert ng.lemmatize(["gatos"], iso="spa", name="spanish") is None


def test_pipeline_english_tier_a_end_to_end():
    cfg = Config()
    if "en" not in RuleRepo(cfg).languages():
        pytest.skip("lingua-rules checkout not found")
    ul = UniversalLemmatizer(cfg, lid="interpretable")
    res = ul.lemmatize("The children play with boxes.")
    seg = res.segments[0]
    assert seg.language.iso639_3 == "eng" and seg.tier == "A"
    assert seg.grammar.status == "curated"
    lemmas = set(res.lemmas())
    assert {"child", "play", "box"} <= lemmas


def test_pipeline_result_is_json_serialisable():
    cfg = Config()
    if "en" not in RuleRepo(cfg).languages():
        pytest.skip("lingua-rules checkout not found")
    import json
    res = UniversalLemmatizer(cfg, lid="interpretable").lemmatize("Dogs run.")
    json.dumps(res.to_dict())   # must not raise
    assert res.to_dict()["segments"][0]["tokens"]


def test_template_adaptation_is_idempotent(repo, tmp_path):
    """Re-adapting the same target from the same donor must not rewrite the files: the index
    cache is keyed by file mtimes, so a rewrite forced a cold rebuild on every request."""
    from unilemma.config import Config
    from unilemma.generate.template import TemplateAdapter
    cfg = Config()
    cfg.generated_path = tmp_path
    ad = TemplateAdapter(repo, cfg)
    ad.adapt(target_code="xyz", target_iso=None, donor_code="en", target_name="xyz", dir_name="xyz_from_en")
    f = tmp_path / "xyz_from_en" / "lang.yaml"
    before = f.stat().st_mtime_ns
    ad.adapt(target_code="xyz", target_iso=None, donor_code="en", target_name="xyz", dir_name="xyz_from_en")
    assert f.stat().st_mtime_ns == before
