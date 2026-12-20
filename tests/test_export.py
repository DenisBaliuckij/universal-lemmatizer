"""The standalone per-language modules (tools/export_lemmatizers.py) must make the same
decisions as the live Tier A lemmatizer, apart from generate-and-test (engine-only)."""
import importlib.util
import sys
from pathlib import Path

import pytest

from unilemma.config import Config
from unilemma.integration.lingua_rules import RuleRepo
from unilemma.lemmatizer.rulebased import RuleBasedLemmatizer

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import export_lemmatizers as ex  # noqa: E402


@pytest.fixture(scope="module")
def repo():
    r = RuleRepo(Config())
    if "ru" not in r.languages():
        pytest.skip("lingua-rules checkout not found")
    return r


def _load(path: Path):
    spec = importlib.util.spec_from_file_location(path.stem + "_exported", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_exported_module_matches_live(repo, tmp_path):
    code = "ru"
    ex.export_rule_language(repo, code, tmp_path, "test")
    mod = _load(tmp_path / f"{code}.py")
    live = RuleBasedLemmatizer(repo, code)
    # every table form: identical by construction
    for w in list(mod.FORMS)[:3000]:
        assert mod.lemmatize_word(w)[0] == live.analyze(w).lemma, w
    # unknown words: the suffix rules reproduce the live script guesser
    for w in ["библиотеками", "кошками", "столами", "думающими", "красивейшими"]:
        if live._gt_ok:
            pytest.skip("generate-and-test active for this language")
        assert mod.lemmatize_word(w)[0] == live.analyze(w).lemma, w
    assert mod.LANGUAGE["code"] == code and mod.LANGUAGE["kind"] == "rules"


def test_passing_rules_pruning_is_lossless(repo):
    live = RuleBasedLemmatizer(repo, "ru")
    ratio = live.guesser.get("min_ratio")
    if ratio is None:
        pytest.skip("guesser off for ru")
    rules = {r[0]: r for r in ex.passing_rules(live._scripts, ratio)}
    words = [w for w in live._index if " " not in w][:4000]
    for w in words + [w + "ами" for w in words[:500]]:
        full = live._apply_scripts(live._scripts, w, ratio)
        mine = ex.apply_rules(rules, w)
        assert (full.lemma if full else None) == (mine[0] if mine else None), w
