"""CLI + top-level API: the productized surface for using the lemmatizer on real text."""
import io
import json
from contextlib import redirect_stdout

import pytest

from unilemma.config import Config
from unilemma.integration.lingua_rules import RuleRepo


def _en_available() -> bool:
    return "en" in RuleRepo(Config()).languages()


def _run(argv):
    from unilemma.cli import main
    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = main(argv)
    return rc, buf.getvalue()


# ---- top-level convenience API -------------------------------------------
def test_toplevel_lemmatize_importable_and_returns_result():
    import unilemma
    assert hasattr(unilemma, "lemmatize")
    if not _en_available():
        pytest.skip("lingua-rules checkout not found")
    res = unilemma.lemmatize("The children play.")
    assert "child" in set(res.lemmas()) and "play" in set(res.lemmas())


def test_toplevel_pairs_returns_form_lemma_tuples():
    import unilemma
    if not _en_available():
        pytest.skip("lingua-rules checkout not found")
    pairs = unilemma.lemmatize_pairs("The children play.")
    assert isinstance(pairs, list) and all(isinstance(p, tuple) and len(p) == 2 for p in pairs)
    d = dict(pairs)
    assert d.get("children") == "child"


# ---- CLI output formats ---------------------------------------------------
def test_cli_tsv_format_is_form_tab_lemma():
    if not _en_available():
        pytest.skip("lingua-rules checkout not found")
    rc, out = _run(["The children play.", "--format", "tsv", "--lid", "interpretable"])
    assert rc == 0
    rows = [ln.split("\t") for ln in out.strip().splitlines() if "\t" in ln]
    d = {f: l for f, l in rows}
    assert d.get("children") == "child" and d.get("play") == "play"


def test_cli_json_format_parses_and_has_segments():
    if not _en_available():
        pytest.skip("lingua-rules checkout not found")
    rc, out = _run(["The children play.", "--format", "json", "--lid", "interpretable"])
    assert rc == 0
    data = json.loads(out)
    assert "segments" in data and data["segments"]


def test_cli_lemmas_only_format():
    if not _en_available():
        pytest.skip("lingua-rules checkout not found")
    rc, out = _run(["The children play.", "--format", "lemmas", "--lid", "interpretable"])
    assert rc == 0
    toks = out.split()
    assert "child" in toks and "play" in toks


# ---- CLI file in / out ----------------------------------------------------
def test_cli_file_input_and_output(tmp_path):
    if not _en_available():
        pytest.skip("lingua-rules checkout not found")
    src = tmp_path / "in.txt"
    src.write_text("The children play.", encoding="utf-8")
    dst = tmp_path / "out.tsv"
    rc, _ = _run(["--file", str(src), "--format", "tsv", "--out", str(dst), "--lid", "interpretable"])
    assert rc == 0
    body = dst.read_text(encoding="utf-8")
    assert "children\tchild" in body


def test_cli_errors_without_input():
    with pytest.raises(SystemExit):
        _run(["--format", "tsv"])  # no text, no file, no stdin content in test
