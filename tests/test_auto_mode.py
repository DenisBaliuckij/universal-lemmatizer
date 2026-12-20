"""Auto mode (the web UI default): regressions found 2026-12-19 on real UD text.

Colleagues reported that the lemmatizer "lemmatizes nothing". Causes on the code side:
 - a correct neural answer was thrown away when its ISO code did not literally match a
   lingua-rules lang.yaml (macrolanguage swa vs individual swh), and the weak interpretable
   guess was used instead (Swahili -> Parachi rules -> every word unchanged);
 - detection ran per sentence, so one topic-laden sentence flipped the language;
 - lexicons written in a different script than the text could never match, silently.
"""
import pytest

from unilemma.config import Config
from unilemma.integration.lingua_rules import RuleRepo
from unilemma.pipeline import UniversalLemmatizer


@pytest.fixture(scope="module")
def repo():
    r = RuleRepo(Config())
    if "en" not in r.languages():
        pytest.skip("lingua-rules checkout not found")
    return r


def _stub(cfg_lid="auto"):
    cfg = Config()
    cfg.llm_url = "http://stub"
    cfg.glotlid_path = None            # these tests exercise the LLM stage of auto mode
    return UniversalLemmatizer(cfg, lid=cfg_lid)


def test_resolve_macrolanguage_to_individual(repo):
    sw = [c for c, li in repo.languages().items() if li.iso639_3 == "swh" and repo.has_rules(c)]
    if not sw:
        pytest.skip("no Swahili (swh) rules in this checkout")
    assert repo.resolve(iso639_3="swa") == sw[0]


def test_auto_keeps_neural_answer_without_rules(repo, monkeypatch):
    ul = _stub()
    # a real language that has no lingua-rules grammar: must NOT be replaced by a random
    # interpretable guess with rules; it goes to generation (tier C / none) as itself
    iso = next((i for i, _ in ul.available_seed_languages()
                if repo.resolve(iso639_3=i) is None), None)
    if not iso:
        pytest.skip("every candidate has rules here")
    monkeypatch.setattr(ul.llm, "complete", lambda system, user, **k: iso)
    res = ul.lemmatize("Umwana arasoma igitabo.")
    seg = res.segments[0]
    assert seg.language.iso639_3 == iso
    assert seg.tier != "A"


def test_detection_is_document_level(repo, monkeypatch):
    ul = _stub()
    calls = []

    def fake(system, user, **k):
        calls.append(user)
        return "eng"
    monkeypatch.setattr(ul.llm, "complete", fake)
    res = ul.lemmatize("The children were playing. The dogs were running. Houses stood there.")
    assert len(res.segments) == 3
    assert len(calls) == 1                       # one detection for the whole same-script text
    assert {s.language.iso639_3 for s in res.segments} == {"eng"}


def test_other_script_sentence_detected_separately(repo, monkeypatch):
    ul = _stub()
    monkeypatch.setattr(ul.llm, "complete",
                        lambda system, user, **k: "rus" if any("а" <= c <= "я" for c in user.lower())
                        and not any("a" <= c <= "z" for c in user.lower()) else "eng")
    res = ul.lemmatize("The children were playing. Мальчики читали книги.")
    isos = [s.language.iso639_3 for s in res.segments]
    assert isos == ["eng", "rus"]


def test_script_mismatch_is_reported(repo):
    tam = repo.resolve(iso639_3="tam")
    if not tam:
        pytest.skip("no Tamil rules")
    ul = UniversalLemmatizer(Config(), lid="interpretable")
    res = ul.lemmatize("குழந்தைகள் புத்தகங்களைப் படித்தனர்", lemmatizer=tam)
    notes = res.segments[0].notes or []
    assert any(n.startswith("rules_script_mismatch") for n in notes)
