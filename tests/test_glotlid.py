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
