"""Export every supported language's lemmatizer as a standalone, abstract Python module.

One file per language, lemmatizers/<ISO 639-3>.py (naming: unilemma/modules.py), stdlib only.
Each module is written the way a grammar is written, not as a list of word forms:

  LEMMAS      the lexicon: lemma -> its categories (nouns, verbs, ...)
  RULES       abstract paradigm rules  "form ending -> lemma ending (category)", e.g.
              Russian ("ами", "а", "nouns"): книгами -> книга. Learned as the SMALLEST set
              of rules that explains the language's whole generated paradigm (greedy set
              cover over every alignment of each form/lemma pair, up to 3 extra letters of
              context); a rule must explain at least 2 forms, otherwise its forms stay
              exceptions.
  EXCEPTIONS  only the forms the rules cannot explain (suppletion, irregulars, ambiguity)
  GUESS       whether RULES may also be applied to words whose lemma is NOT in the
              lexicon; decided per language by a 5-fold self-check on held-out lemmas
              (on only if it beats leaving words unchanged).

Lemmatizing a word: EXCEPTIONS -> a RULE that yields a known lemma of the rule's category
-> the word itself if it is a lemma -> (GUESS on) the best-supported rule with the longest
ending -> unchanged.

Every module is TESTED and the results written to its docstring and to the catalogue:
  golden   lingua-rules tests/<code>/*.paradigm.yaml (expected forms -> lemma)
  ud       real text: Universal Dependencies treebank tokens vs gold lemmas (+ identity)
  seedgold held-out gold of seed languages (benchmarks/gold/<iso>.tsv)
  agree    same lemma as the live unilemma service on real text

usage: python tools/export_lemmatizers.py OUT_DIR [--rules-commit SHA] [--only c1,c2]
          [--seeds] [--ud-cache DIR --flags codes_and_flags.yaml] [--no-live]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

from unilemma.config import Config
from unilemma.integration.lingua_rules import RuleRepo
from unilemma.integration.seeds import SeedRepo
from unilemma.lemmatizer.rulebased import RuleBasedLemmatizer
from unilemma.modules import module_name_for

from unilemma.codegen import (  # noqa: F401  (re-exported for tests)
    FOLDS, GUESS_MODES, MARGIN, MAX_CTX, MIN_SUPPORT, TEMPLATE, Model, _WORD, acc, alignments,
    build, entries_from_service, learn_rules, self_check, write_module)


# ----------------------------------------------------------------------------------------
# tests
def golden_cases(lr_tests: Path, code: str):
    import yaml
    for gf in sorted((lr_tests / code).glob("*.paradigm.yaml")):
        for g in yaml.safe_load_all(gf.read_text(encoding="utf-8")):
            if not isinstance(g, dict):
                continue
            lemma = str(g.get("lemma", ""))
            for c in g.get("cases") or []:
                form = str(c.get("expected", "") or "")
                if form and lemma and _WORD.fullmatch(form):
                    yield form, lemma


def ud_pairs(ud_cache: Path, flags: dict, iso: str, limit=3000):
    for f in sorted(ud_cache.glob("UD_*.conllu")):
        if flags.get(f.stem[3:].split("-")[0], ("", ""))[1] != iso:
            continue
        out = []
        for line in f.read_text(encoding="utf-8", errors="replace").splitlines():
            c = line.split("\t")
            if len(c) > 3 and c[0].isdigit() and c[3] != "PUNCT" and _WORD.fullmatch(c[1]):
                out.append((c[1], c[2]))
                if len(out) >= limit:
                    break
        return out
    return []


def export_rule_language(repo, code, out: Path, commit: str, lr_tests: Path | None = None,
                         ud: list | None = None, live: bool = True) -> dict:
    li = repo.languages()[code]
    lem = RuleBasedLemmatizer(repo, code)
    entries = entries_from_service(lem)
    cats_of = repo.lemma_categories(code)
    lemma_cats = {lm: set(cats_of.get(lm, ())) for lm in repo.lemmas(code)}
    for f, ans in entries.items():                            # lemmas seen only in exceptions
        lemma_cats.setdefault(ans[0][0], {ans[0][1]} if ans[0][1] else set())
    m, n_pairs, covered = build(entries, lemma_cats)
    sc = self_check(entries, lemma_cats)
    m.guess = sc["guess"]
    module = module_name_for(repo, code)
    tests: dict = {"paradigm": acc([(f, a[0][0]) for f, a in entries.items() if " " not in f], m.lemma)}
    if lr_tests:
        gold = list(golden_cases(lr_tests, code))
        if gold:
            tests["golden"], tests["golden_n"] = acc(gold, m.lemma), len(gold)
    if ud:
        tests.update(ud=acc(ud, m.lemma), ud_n=len(ud), ud_identity=acc(ud, lambda w: w))
        if live:
            tests["ud_service"] = acc(ud, lambda w: lem.analyze(w).lemma)
            tests["agree"] = round(sum(m.lemma(w) == lem.analyze(w).lemma for w, _ in ud) / len(ud), 3)
    lp = sorted(p.name for p in li.dir.glob("*.lp"))
    source = f"lingua-rules rules/{code}/ @ {commit} ({', '.join(lp)} + data/*.tsv)"
    language = {"module": module, "code": code, "name": li.name, "iso639_3": li.iso639_3,
                "kind": "rules", "source": f"lingua-rules@{commit}"}
    write_module(out, module, f"Lemmatizer for {li.name} ({li.iso639_3 or code}) - rule-based, "
                 f"from lingua-rules", source, language, m, n_pairs, covered, sc, tests)
    return {"file": f"{module}.py", "code": code, "name": li.name, "iso": li.iso639_3, "kind": "rules",
            "lemmas": len(m.lemmas), "rules": len(m.rules), "exceptions": len(m.exceptions),
            "forms": n_pairs, "covered": covered, "guess": m.guess, "selfcheck": sc["score"], **tests}


def export_seed_language(seeds: SeedRepo, iso: str, name: str, out: Path, gold_dir: Path) -> dict:
    pairs = seeds.pairs(iso)
    entries: dict[str, list] = {}
    for form, lemma in pairs:
        entries.setdefault(form.lower(), [(lemma, "")])
        entries.setdefault(lemma.lower(), [(lemma, "")])
    lemma_cats = {lemma: set() for _, lemma in pairs}
    m, n_pairs, covered = build(entries, lemma_cats)
    sc = self_check(entries, lemma_cats)
    m.guess = sc["guess"]
    tests: dict = {"paradigm": acc([(f, a[0][0]) for f, a in entries.items()], m.lemma)}
    gf = gold_dir / f"{iso}.tsv"
    if gf.is_file():
        gold = [tuple(l.split("\t")[:2]) for l in gf.read_text(encoding="utf-8").splitlines()
                if l.count("\t") >= 1 and not l.startswith("#")]
        gold = [(f, l) for f, l in gold if f and l and _WORD.fullmatch(f)]
        if gold:
            tests.update(seedgold=acc(gold, m.lemma), seedgold_n=len(gold),
                         seedgold_identity=acc(gold, lambda w: w))
    source = (f"universal-lemmatizer src/unilemma/seeds/{iso}.tsv "
              f"(verified form-lemma pairs; see DATA_SOURCES.md)")
    language = {"module": iso, "code": iso, "name": name, "iso639_3": iso, "kind": "seeds",
                "source": f"seeds/{iso}.tsv"}
    write_module(out, iso, f"Lemmatizer for {name} ({iso}) - from verified seed pairs", source,
                 language, m, n_pairs, covered, sc, tests)
    return {"file": f"{iso}.py", "code": iso, "name": name, "iso": iso, "kind": "seeds",
            "lemmas": len(m.lemmas), "rules": len(m.rules), "exceptions": len(m.exceptions),
            "forms": n_pairs, "covered": covered, "guess": m.guess, "selfcheck": sc["score"], **tests}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--rules-commit", default="unknown")
    ap.add_argument("--only", default="")
    ap.add_argument("--seeds", action="store_true", help="export the rule-less seed languages")
    ap.add_argument("--ud-cache")
    ap.add_argument("--flags")
    ap.add_argument("--no-live", action="store_true")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    cfg = Config()
    repo = RuleRepo(cfg)
    only = set(filter(None, a.only.split(",")))
    flags = {}
    if a.flags:
        sys.path.insert(0, str(Path(__file__).parent))
        from harvest_seeds_from_ud import parse_flags
        flags = {k.replace(" ", "_"): v for k, v in
                 parse_flags(Path(a.flags).read_text(encoding="utf-8")).items()}
    lr_tests = Path(cfg.lingua_rules_path) / "tests"
    rows = []
    if not a.seeds:
        codes = sorted(c for c in repo.languages() if repo.has_rules(c) and (not only or c in only))
        for i, code in enumerate(codes):
            t0 = time.time()
            iso = repo.languages()[code].iso639_3
            ud = ud_pairs(Path(a.ud_cache), flags, iso) if a.ud_cache and iso and "_" not in code else []
            try:
                r = export_rule_language(repo, code, out, a.rules_commit, lr_tests, ud, not a.no_live)
            except Exception as e:  # noqa: BLE001
                print(f"ERR {code}: {e!r}", file=sys.stderr, flush=True)
                continue
            rows.append(r)
            print(i, code, r["lemmas"], r["rules"], r["exceptions"], r.get("golden"), r.get("ud"),
                  r.get("ud_identity"), r.get("ud_service"), f"{time.time() - t0:.1f}s", flush=True)
    else:
        seeds = SeedRepo(cfg)
        try:
            names = json.loads((Path(cfg.seeds_path) / "_names.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            names = {}
        gold_dir = Path(__file__).resolve().parents[1] / "benchmarks" / "gold"
        for iso in sorted(seeds.languages()):
            if repo.resolve(iso639_3=iso) or (only and iso not in only):
                continue
            try:
                r = export_seed_language(seeds, iso, names.get(iso, iso), out, gold_dir)
            except Exception as e:  # noqa: BLE001
                print(f"ERR seed {iso}: {e!r}", file=sys.stderr, flush=True)
                continue
            rows.append(r)
            print(iso, r["lemmas"], r["rules"], r["exceptions"], r.get("seedgold"), flush=True)
    (out / "_index.json").write_text(json.dumps(rows, ensure_ascii=False, indent=0), encoding="utf-8")
    print("exported", len(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())
