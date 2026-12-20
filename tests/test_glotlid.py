"""GlotLID detector (stubbed model; the live model is tested when ULEMMA_GLOTLID is set)."""
import os

import pytest

from unilemma.config import Config
from unilemma.integration.lingua_rules import RuleRepo
from unilemma.langid.glotlid import GlotLID
from unilemma.pipeline import UniversalLemmatizer


class Stub:
    def __init__(self, label, p):
        self.label, self.p, self.calls = label, p, []

    def predict(self, text, k=1):
        self.calls.append(text)
        return (["__label__" + self.label], [self.p])


@pytest.fixture(scope="module")
def repo():
    r = RuleRepo(Config())
    if "en" not in r.languages():
        pytest.skip("lingua-rules checkout not found")
    return r


def _ul(stub):
    cfg = Config()
    cfg.llm_url = "http://stub"
    ul = UniversalLemmatizer(cfg, lid="auto")
    ul.glotlid = GlotLID(ul.repo, cfg, model=stub)
    return ul


def test_auto_uses_glotlid_first_and_skips_the_llm(repo, monkeypatch):
    ul = _ul(Stub("eng_Latn", 0.98))
    monkeypatch.setattr(ul.llm, "complete", lambda *a, **k: pytest.fail("LLM must not be asked"))
    seg = ul.lemmatize("The children were running.").segments[0]
    assert seg.language.method == "glotlid" and seg.language.iso639_3 == "eng"
    assert seg.tier == "A" and "child" in [t.lemma for t in seg.tokens]


def test_low_confidence_and_non_language_labels_fall_back(repo, monkeypatch):
    for label, p in (("eng_Latn", 0.2), ("zxx_Zxxx", 0.99), ("und_Latn", 0.9)):
        ul = _ul(Stub(label, p))
        monkeypatch.setattr(ul.llm, "complete", lambda *a, **k: "eng")
        seg = ul.lemmatize("The children were running.").segments[0]
        assert seg.language.method == "neural", (label, p)


def test_iso_without_rules_goes_to_generation(repo):
    iso = next(i for i in ("chv", "nog", "kom", "tab") if repo.resolve(iso639_3=i) is None)
    ul = _ul(Stub(f"{iso}_Cyrl", 0.99))
    seg = ul.lemmatize("Ачасем кĕнекесем вулаççĕ.").segments[0]
    assert seg.language.iso639_3 == iso and seg.language.method == "glotlid" and seg.tier != "A"


def test_newlines_are_flattened_for_fasttext(repo):
    stub = Stub("eng_Latn", 0.99)
    GlotLID(repo, Config(), model=stub).detect("one\ntwo\n three")
    assert stub.calls == ["one two three"]


@pytest.mark.skipif(not os.getenv("ULEMMA_GLOTLID"), reason="set ULEMMA_GLOTLID to the model file")
def test_live_glotlid():
    ul = UniversalLemmatizer(Config(), lid="glotlid")
    cases = {"Los niños comían manzanas. El presidente del gobierno de Bulgaria anunció medidas.": "spa",
             "Watoto walikuwa wakisoma vitabu shuleni.": "swh",
             "Àwọn ọmọdé ń ka ìwé ní ilé ìwé.": "yor",
             "Мальчики читали интересные книги.": "rus"}
    for text, iso in cases.items():
        assert ul.lemmatize(text).segments[0].language.iso639_3 == iso, text


def test_explicit_glotlid_never_falls_back_silently(repo, monkeypatch):
    from unilemma.langid.glotlid import GlotLIDUnavailable
    cfg = Config()
    cfg.glotlid_path = None
    ul = UniversalLemmatizer(cfg, lid="glotlid")
    with pytest.raises(GlotLIDUnavailable):
        ul.lemmatize("The children were running.")
    ul = _ul(Stub("eng_Latn", 0.1))
    ul.lid = "glotlid"
    seg = ul.lemmatize("The children were running.").segments[0]
    assert seg.language.method == "glotlid" and seg.language.iso639_3 is None   # unknown, not interp


def test_web_reports_missing_glotlid(monkeypatch):
    from fastapi.testclient import TestClient
    from unilemma.web import app as web
    monkeypatch.delenv("ULEMMA_GLOTLID", raising=False)
    web._lemmatizer.cache_clear()
    r = TestClient(web.create_app()).post("/api/lemmatize", json={"text": "cats", "lid": "glotlid"})
    assert r.status_code == 503 and "GlotLID" in r.json()["detail"]
    web._lemmatizer.cache_clear()


def test_failed_model_load_is_not_retried(tmp_path):
    from unilemma.langid import glotlid as g
    pytest.importorskip("fasttext")
    bad = tmp_path / "broken.bin"
    bad.write_bytes(b"not a model")
    cfg = Config()
    cfg.glotlid_path = bad
    gl = GlotLID(None, cfg)
    assert gl.available
    assert gl.detect("hello world") is None                  # load fails -> no answer
    assert not gl.available and "failed to load" in gl.why_unavailable()


def test_mixed_script_text_is_detected_per_sentence(repo):
    class ByScript:
        def predict(self, text, k=1):
            cyr = sum("а" <= c.lower() <= "я" for c in text)
            lat = sum("a" <= c.lower() <= "z" for c in text)
            return (["__label__rus_Cyrl" if cyr >= lat else "__label__eng_Latn"], [0.99])
    ul = _ul(ByScript())
    isos = [s.language.iso639_3 for s in ul.lemmatize("The children were playing. Мальчики читали книги.").segments]
    assert isos == ["eng", "rus"]
