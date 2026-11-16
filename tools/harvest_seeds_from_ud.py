#!/usr/bin/env python3
"""Harvest few-shot seed lexicons from Universal Dependencies treebanks (external verified source).

Second external source after UniMorph. UD (https://universaldependencies.org) ships gold-annotated
CoNLL-U treebanks for ~150 languages; column 2 is the surface FORM, column 3 the gold LEMMA,
column 4 the UPOS. For every rule-less language (no lingua-rules grammar, not already seeded) we
mine genuinely-inflected open-class (form != lemma) pairs and emit a seed + lemma-disjoint gold,
reusing the exact UniMorph-harvester filters (open class, no markup/script-mix/abbreviation,
unambiguous forms). Verified gold, no web scrape, no fabrication.

Code mapping: UD treebank repos are UD_<Language>-<Treebank>; UD's own codes_and_flags.yaml maps
each language NAME -> (lcode, iso3). Repo listing uses the GitHub API (~3 calls); the .conllu files
themselves are fetched from raw.githubusercontent.com (not API-rate-limited).

Runs on the GPU host (reaches github). Usage mirrors the UniMorph harvester:
    python harvest_seeds_from_ud.py RULES_DIRS_FILE SEEN_ISO_FILE OUT_SEEDS OUT_GOLD \
        [--cache DIR] [--names GLOTTOLOG_CSV]
SEEN_ISO_FILE = iso codes already seeded (so UD does not duplicate UniMorph); one per line.
"""
from __future__ import annotations
import argparse, importlib.util, json, re, sys, time
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

# reuse the UniMorph harvester's verified filters / selection / name loader
_U = Path(__file__).with_name("harvest_seeds_from_unimorph.py")
_spec = importlib.util.spec_from_file_location("uni_harvest", _U)
uni = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(uni)
usable, select, load_names, clean = uni.usable, uni.select, uni.load_names, uni.clean
SEED_CAP, GOLD_CAP = uni.SEED_CAP, uni.GOLD_CAP

API = "https://api.github.com/orgs/UniversalDependencies/repos?per_page=100&page={}"
RAW = "https://raw.githubusercontent.com/UniversalDependencies/{repo}/master/{fname}"
FLAGS = "https://raw.githubusercontent.com/UniversalDependencies/docs-automation/master/codes_and_flags.yaml"
UA = {"User-Agent": "unilemma-seed-harvester"}
OPEN_UPOS = {"NOUN", "VERB", "ADJ", "ADV"}
SPLITS = ("test", "dev", "train")           # prefer small files first


def http_get(url: str, rng: int = 0, tries: int = 3) -> bytes | None:
    for i in range(tries):
        try:
            hdr = dict(UA)
            if rng:
                hdr["Range"] = f"bytes=0-{rng}"
            with urlopen(Request(url, headers=hdr), timeout=40) as r:
                return r.read()
        except HTTPError as e:
            if e.code == 404:
                return None
            if e.code in (403, 429):
                time.sleep(5 * (i + 1)); continue
            if e.code == 416:               # range not satisfiable -> file smaller than range
                return http_get(url, rng=0, tries=1)
            return None
        except (URLError, TimeoutError, OSError):
            time.sleep(2 * (i + 1))
    return None


def parse_flags(text: str) -> dict[str, tuple[str, str]]:
    """language name -> (lcode, iso3) from codes_and_flags.yaml (parsed without a YAML lib)."""
    out, name, lcode, iso3 = {}, None, None, None
    for line in text.splitlines():
        if line and not line[0].isspace() and line.rstrip().endswith(":"):
            if name and lcode and iso3:
                out[name] = (lcode, iso3)
            name, lcode, iso3 = line.rstrip()[:-1].strip(), None, None
        else:
            s = line.strip()
            if s.startswith("lcode:"):
                lcode = s.split(":", 1)[1].strip()
            elif s.startswith("iso3:"):
                iso3 = s.split(":", 1)[1].strip()
    if name and lcode and iso3:
        out[name] = (lcode, iso3)
    return out


def list_ud_repos() -> list[str]:
    repos, page = [], 1
    while True:
        body = http_get(API.format(page))
        if not body:
            break
        chunk = json.loads(body)
        if not chunk:
            break
        repos += [r["name"] for r in chunk if r.get("name", "").startswith("UD_")]
        if len(chunk) < 100:
            break
        page += 1; time.sleep(1)
    return sorted(set(repos))


def fetch_conllu(repo: str, lcode: str, tb: str, cache: Path | None) -> str | None:
    if cache:
        cp = cache / f"{repo}.conllu"
        if cp.is_file():
            return cp.read_text(encoding="utf-8", errors="replace")
    for split in SPLITS:
        fname = f"{lcode}_{tb}-ud-{split}.conllu"
        rng = 0 if split != "train" else 1_500_000      # only sample the big train files
        body = http_get(RAW.format(repo=repo, fname=fname), rng=rng)
        if body is not None:
            text = body.decode("utf-8", errors="replace")
            if cache:
                cache.mkdir(parents=True, exist_ok=True)
                (cache / f"{repo}.conllu").write_text(text, encoding="utf-8")
            return text
    return None


def pairs_by_lemma(conllu: str) -> dict[str, list[str]]:
    """lemma -> distinct usable inflected forms from open-class tokens; drop ambiguous forms."""
    raw, form_lemmas = [], {}
    for line in conllu.splitlines():
        if not line or line[0] == "#":
            continue
        c = line.split("\t")
        if len(c) < 5 or "-" in c[0] or "." in c[0]:     # skip multiword-token ranges / empty nodes
            continue
        form, lemma, upos = clean(c[1]), clean(c[2]), c[3].strip().upper()
        if upos not in OPEN_UPOS or lemma in ("_", ""):
            continue
        if not usable(form, lemma):
            continue
        raw.append((form, lemma))
        form_lemmas.setdefault(form, set()).add(lemma)
    out: dict[str, list[str]] = {}
    for form, lemma in raw:
        if len(form_lemmas[form]) != 1:
            continue
        fs = out.setdefault(lemma, [])
        if form not in fs:
            fs.append(form)
    return {lm: fs for lm, fs in out.items() if fs}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("rules_dirs_file", type=Path)
    ap.add_argument("seen_iso_file", type=Path, help="iso codes already seeded (skip these)")
    ap.add_argument("out_seeds", type=Path)
    ap.add_argument("out_gold", type=Path)
    ap.add_argument("--cache", type=Path, default=None)
    ap.add_argument("--names", type=Path, default=None)
    ap.add_argument("--min", type=int, default=SEED_CAP + GOLD_CAP)
    # code-switching / translation treebanks whose "lemma" is another language or English-lexified:
    # Naija (English lemmas), Turkish-German / Turkish-English (mixed), Maghrebi Arabic-French
    # (lemma is a French gloss). Not valid monolingual seeds.
    ap.add_argument("--exclude", default="pcm,qtd,qti,qaf,vie",
                    help="comma-separated iso codes to skip (code-switch/translation treebanks)")
    args = ap.parse_args()
    exclude = {s.strip() for s in args.exclude.split(",") if s.strip()}

    tierA = {l.strip() for l in args.rules_dirs_file.read_text(encoding="utf-8").splitlines() if l.strip()}
    seen = {l.strip() for l in args.seen_iso_file.read_text(encoding="utf-8").splitlines() if l.strip()}
    names = load_names(args.names)
    args.out_seeds.mkdir(parents=True, exist_ok=True)
    args.out_gold.mkdir(parents=True, exist_ok=True)

    flags = parse_flags(http_get(FLAGS).decode("utf-8", "replace"))
    print(f"UD languages in codes_and_flags: {len(flags)}", flush=True)
    repos = list_ud_repos()
    print(f"UD treebank repos: {len(repos)}", flush=True)

    emitted, skipped, too_few, no_data, no_code = 0, 0, 0, 0, 0
    done_iso, summary, name_map = set(), [], {}
    for repo in repos:
        lang = repo[3:].rsplit("-", 1)[0].replace("_", " ")   # UD_Ancient_Greek-PROIEL -> "Ancient Greek"
        if lang not in flags:
            no_code += 1; continue
        lcode, iso = flags[lang]
        iso = iso.lower()
        if iso in tierA or iso in seen or iso in done_iso or iso in exclude:
            skipped += 1; continue
        tb = repo.rsplit("-", 1)[1].lower()
        conllu = fetch_conllu(repo, lcode, tb, args.cache)
        if conllu is None:
            no_data += 1; continue
        by_lemma = pairs_by_lemma(conllu)
        if len(by_lemma) < args.min:
            too_few += 1; continue
        seed, gold = select(by_lemma)
        if len(seed) < SEED_CAP or len(gold) < 2:
            too_few += 1; continue
        nm = names.get(iso, lang)
        (args.out_seeds / f"{iso}.tsv").write_text(
            f"# {iso} ({nm}) seed — Universal Dependencies {repo} (gold). form\\tlemma\n"
            + "".join(f"{f}\t{l}\n" for f, l in seed), encoding="utf-8")
        (args.out_gold / f"{iso}.tsv").write_text(
            f"# {iso} ({nm}) held-out gold — UD {repo}, lemma-disjoint from seed. form\\tlemma\n"
            + "".join(f"{f}\t{l}\n" for f, l in gold), encoding="utf-8")
        done_iso.add(iso); name_map[iso] = nm; emitted += 1
        summary.append((iso, nm, repo, len(by_lemma)))

    (args.out_seeds / "_names.json").write_text(
        json.dumps(name_map, ensure_ascii=False, indent=0, sort_keys=True), encoding="utf-8")
    summary.sort(key=lambda r: -r[3])
    print(f"\nrule-less UD langs emitted: {emitted}")
    print(f"  skipped (Tier A / already seeded): {skipped}")
    print(f"  skipped (too few lemmas):          {too_few}")
    print(f"  no conllu fetched:                 {no_data}")
    print(f"  repo name not in codes_and_flags:  {no_code}")
    for iso, nm, repo, n in summary:
        print(f"    {iso}  {nm:26.26}  {n:>5} lemmas  ({repo})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
