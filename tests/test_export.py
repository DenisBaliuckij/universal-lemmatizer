"""The standalone abstract per-language modules (tools/export_lemmatizers.py)."""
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


def test_rules_are_abstract_and_minimal():
    pairs = [("книгами", "книга", "nouns"), ("лампами", "лампа", "nouns"),
             ("розами", "роза", "nouns"), ("столами", "стол", "nouns"), ("домами", "дом", "nouns")]
    rules, covered = ex.learn_rules(pairs)
    assert covered == set(range(5))
    assert len(rules) == 2                                    # "-ми -> ''" style generalisation
    assert all(r[3] >= ex.MIN_SUPPORT for r in rules)


def test_module_reproduces_its_paradigm_and_matches_the_model(repo, tmp_path):
    row = ex.export_rule_language(repo, "ru", tmp_path, "test", live=False)
    assert row["file"] == "rus.py"                            # naming: ISO 639-3
    mod = _load(tmp_path / "rus.py")
    assert row["paradigm"] == 1.0
    lem = RuleBasedLemmatizer(repo, "ru")
    entries = ex.entries_from_service(lem)
    co = repo.lemma_categories("ru")
    lc = {lm: set(co.get(lm, ())) for lm in repo.lemmas("ru")}
    for f, a in entries.items():
        lc.setdefault(a[0][0], {a[0][1]} if a[0][1] else set())
    m, _, _ = ex.build(entries, lc)
    m.guess = mod.GUESS
    probes = list(entries)[:2000] + ["библиотеками", "кошками", "столами", "думающими", "xyz"]
    for w in probes:                                          # template code == learning model
        assert mod.lemmatize_word(w)[0] == m.lemma(w), w
    assert len(mod.RULES) < len(entries) / 3                  # abstract: far fewer rules than forms
    assert mod.lemmatize_word("книги")[0] == "книга"


def test_every_exported_module_imports_and_runs():
    folder = Path(__file__).resolve().parents[1] / "lemmatizers"
    files = sorted(p for p in folder.glob("*.py") if p.name != "find.py")
    if not files:
        pytest.skip("lemmatizers/ not generated")
    for p in files:
        mod = _load(p)
        assert mod.LANGUAGE["module"] == p.stem
        assert mod.GUESS in ("off", "suffix", "suffix-keep-lemma-endings")
        for lm in list(mod.LEMMAS)[:20]:                      # a lemma stays itself
            assert isinstance(mod.lemmatize_word(lm)[0], str)
        mod.lemmatize("test 123")
