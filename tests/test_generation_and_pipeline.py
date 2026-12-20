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


def test_unknown_language_reuses_the_donor_lemmatizer(repo, tmp_path, monkeypatch):
    """Tier C template = an unchanged copy of the donor grammar, so the donor's cached
    lemmatizer is used; nothing is rebuilt per request."""
    from unilemma.config import Config
    from unilemma.pipeline import UniversalLemmatizer
    cfg = Config()
    cfg.generated_path = tmp_path
    cfg.llm_url = None
    ul = UniversalLemmatizer(cfg, lid="interpretable")
    monkeypatch.setattr(ul, "_donor_for", lambda text: "en")
    built = []
    real = ul._tier_a_for

    def spy(code):
        built.append(code)
        return real(code)
    monkeypatch.setattr(ul, "_tier_a_for", spy)
    r1 = ul.lemmatize("children were running", hint_language="zzz")
    r2 = ul.lemmatize("children were running", hint_language="zzz")
    assert r1.segments[0].tier == "C" and r1.segments[0].grammar.id == "zzz@template:en"
    assert [t.lemma for t in r1.segments[0].tokens] == [t.lemma for t in r2.segments[0].tokens]
    assert "child" in [t.lemma for t in r1.segments[0].tokens]
    assert built == ["en", "en"] and len(ul._tier_a) == 1     # one cached lemmatizer, reused
    assert (tmp_path / "zzz_from_en" / "lang.yaml").is_file()   # code still written out


def test_slot_count_is_cached_on_disk(repo, tmp_path, monkeypatch):
    from unilemma.lemmatizer.rulebased import RuleBasedLemmatizer
    monkeypatch.setenv("ULEMMA_INDEX_CACHE", str(tmp_path))
    first = RuleBasedLemmatizer(repo, "en")._gt_ok
    assert list(tmp_path.glob("en.*.slots.json"))
    monkeypatch.setattr(type(repo), "paradigm_slots",
                        lambda *a, **k: (_ for _ in ()).throw(AssertionError("re-probed")))
    assert RuleBasedLemmatizer(repo, "en")._gt_ok == first     # read from disk, not re-probed


def test_edited_generated_grammar_is_used_not_the_donor(repo, tmp_path, monkeypatch):
    """Code review 2026-12-20: once a linguist edits the adapted folder, its own lemmatizer
    must be used (the donor's cached one only while the folder is an unchanged copy)."""
    from unilemma.config import Config
    from unilemma.pipeline import UniversalLemmatizer
    cfg = Config()
    cfg.generated_path = tmp_path
    cfg.llm_url = None
    ul = UniversalLemmatizer(cfg, lid="interpretable")
    monkeypatch.setattr(ul, "_donor_for", lambda text: "en")
    ul.lemmatize("children play", hint_language="zzz")
    assert ul.lemmatizer_for_generated("zzz_from_en", "en") is ul._tier_a_for("en")
    exc = tmp_path / "zzz_from_en" / "data" / "nouns.exceptions.tsv"
    lines = exc.read_text(encoding="utf-8").splitlines()
    exc.write_text("\n".join(l.replace("child\t", "kid\t", 1) if l.startswith("child\t") else l
                             for l in lines) + "\n", encoding="utf-8")
    own = ul.lemmatizer_for_generated("zzz_from_en", "en")
    assert own is not ul._tier_a_for("en")
    assert own.analyze("children").lemma == "kid"
    r = ul.lemmatize("children play", hint_language="zzz")
    assert r.segments[0].tokens[0].lemma == "kid"
