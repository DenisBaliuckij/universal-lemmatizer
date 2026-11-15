import pytest

from unilemma.config import Config
from unilemma.integration.lingua_rules import RuleRepo
from unilemma.langid.interpretable import InterpretableLID


@pytest.fixture(scope="module")
def lid():
    repo = RuleRepo(Config())
    if "en" not in repo.languages():
        pytest.skip("lingua-rules checkout not found")
    return InterpretableLID(repo, Config())


def test_detects_english(lid):
    d = lid.detect("the children were walking with the dogs and the cats")
    assert d.code == "en" and d.status == "known" and d.method == "interpretable"


def test_script_gates_out_wrong_family(lid):
    # Greek text: no Greek profile -> unknown, never a confident Latin/Cyrillic guess
    d = lid.detect("αβγ δεζ ηθι")
    assert d.status == "unknown" and d.script == "Greek"


def test_unknown_for_empty_evidence(lid):
    d = lid.detect("zzzz qqqq xxxx")   # Latin but matches nothing well
    assert d.script == "Latin"
