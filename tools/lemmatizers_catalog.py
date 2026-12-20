"""Merge the per-shard _index.json files of export_lemmatizers.py into lemmatizers/ and
write lemmatizers/LEMMATIZERS.md (one row per language, linked to its module).

usage: python tools/lemmatizers_catalog.py SHARD_DIR [SHARD_DIR ...] --out lemmatizers
"""
import argparse
import json
import shutil
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("shards", nargs="+")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    rows = {}
    for d in map(Path, a.shards):
        idx = d / "_index.json"
        if not idx.is_file():
            continue
        for r in json.loads(idx.read_text(encoding="utf-8")):
            r.setdefault("file", f"{r['code']}.py")
            src = d / r["file"]
            if src.is_file():
                shutil.copy2(src, out / src.name)
                rows[r["file"]] = r
    rows = sorted(rows.values(), key=lambda r: (str(r["name"]).casefold(), r["code"]))
    (out / "_index.json").write_text(json.dumps(rows, ensure_ascii=False, indent=0), encoding="utf-8")
    n_rules = sum(r["kind"] == "rules" for r in rows)
    n_seeds = sum(r["kind"] == "seeds" for r in rows)
    guess_on = sum(r.get("guess") not in (None, False, "off") for r in rows)
    small = sum(r["lemmas"] < 50 for r in rows)
    ud = [r for r in rows if r.get("ud") is not None]
    gold = [r for r in rows if r.get("golden") is not None]
    sg = [r for r in rows if r.get("seedgold") is not None]

    def mean(xs):
        xs = [x for x in xs if x is not None]
        return f"{sum(xs) / len(xs):.3f}" if xs else "-"
    lines = [
        "# Lemmatizers: one abstract, readable module per supported language",
        "",
        f"{len(rows)} languages: {n_rules} rule-based (from lingua-rules) and {n_seeds} built from "
        "verified seed pairs. Each module is standalone (Python standard library only) and is "
        "written like a grammar: **LEMMAS** (the lexicon with categories), **RULES** (the smallest "
        "set of abstract paradigm rules `form ending -> lemma ending (category)` that explains the "
        "generated paradigm), **EXCEPTIONS** (only forms the rules cannot explain) and **GUESS** "
        "(whether rules may be applied to words outside the lexicon, decided by a self-check). "
        "The docstring of each module explains the procedure and lists its test results.",
        "",
        "## How to find the lemmatizer of a language",
        "",
        "- **File name = ISO 639-3 code:** `lemmatizers/<iso639-3>.py`, e.g. `rus.py` (Russian), "
        "`deu.py` (German), `tam.py` (Tamil). Dialects and historical stages: "
        "`<iso639-3>_<variant>.py`, e.g. `fra_acadian.py`, `ita_hist.py`.",
        "- **Any other code or a name:** `python lemmatizers/find.py ru` (ISO 639-1), "
        "`... swa` (macrolanguage -> its member language, here `swh.py`), `... Russian` (name). "
        "In Python: `import find; lem = find.load(\"ru\"); lem.lemmatize(\"...\")`.",
        "- **Machine-readable index:** `lemmatizers/_index.json`.",
        "- No file for a language = not supported yet (no lingua-rules grammar and no seeds).",
        "",
        "Run one: `python lemmatizers/rus.py \"мальчики читали книги\"`.",
        "",
        "## Tests (every module)",
        "",
        f"- **golden**: lingua-rules paradigm tests, {len(gold)} languages, mean {mean(r['golden'] for r in gold)}.",
        f"- **ud**: real text (Universal Dependencies, up to 3,000 words, all parts of speech), "
        f"{len(ud)} languages: module {mean(r['ud'] for r in ud)}, leaving words unchanged "
        f"{mean(r['ud_identity'] for r in ud)}, live service {mean(r.get('ud_service') for r in ud)}.",
        f"- **seedgold**: held-out gold of seed languages, {len(sg)} languages: module "
        f"{mean(r['seedgold'] for r in sg)}, leaving words unchanged {mean(r.get('seedgold_identity') for r in sg)}.",
        f"- **paradigm**: every form the grammar generates (should be 1.0).",
        "",
        f"Honest picture: {small} of {len(rows)} languages have fewer than 50 lemmas; guessing for "
        f"unknown words passes its self-check in {guess_on}. For most languages the lemmatizer "
        "only knows the words its grammar lists. Regenerate with `tools/export_lemmatizers.py` "
        "+ `tools/lemmatizers_catalog.py` after lingua-rules changes.",
        "",
        "| language | module | ISO 639-3 | kind | lemmas | rules | exceptions | guess | golden | ud (identity) | seedgold |",
        "|---|---|---|---|---:|---:|---:|---|---:|---|---:|",
    ]
    for r in rows:
        udc = f"{r['ud']} ({r['ud_identity']})" if r.get("ud") is not None else ""
        lines.append(f"| {r['name']} | [{r['file']}]({r['file']}) | {r.get('iso') or ''} | {r['kind']} | "
                     f"{r['lemmas']} | {r['rules']} | {r['exceptions']} | {r.get('guess') or 'off'} | "
                     f"{r.get('golden') if r.get('golden') is not None else ''} | {udc} | "
                     f"{r.get('seedgold') if r.get('seedgold') is not None else ''} |")
    (out / "LEMMATIZERS.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    # the standalone lookup (find.py), with the macrolanguage table of the service
    from unilemma.integration.lingua_rules import _MACRO
    tpl = (Path(__file__).with_name("find_template.py")).read_text(encoding="utf-8")
    (out / "find.py").write_text(tpl.replace("{macro}", json.dumps(_MACRO, sort_keys=True)),
                                 encoding="utf-8")
    print(len(rows), "modules;", n_rules, "rules;", n_seeds, "seeds")


if __name__ == "__main__":
    main()
