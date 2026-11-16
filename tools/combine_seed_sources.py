#!/usr/bin/env python3
"""Union seed evidence across sources to capture near-miss languages.

Each single-source harvester (UniMorph, UD, kaikki) emits a language only if THAT source alone
clears the >=14-lemma bar, and skips languages already seeded by an earlier source. So a language
with, say, 8 usable lemmas in UniMorph and 8 different ones in UD is dropped by both — even though
their UNION (16) would qualify. This tool pools (form->lemma) pairs for every rule-less, not-yet-
seeded language across the cached sources, and emits a seed + lemma-disjoint gold for any language
whose combined evidence reaches the bar. Additive only: it never touches existing single-source
seeds, so the measured self-tests stay valid.

Reuses the single-source extractors and the shared verified filters. Reads the harvest CACHES
(no re-download, except one small UD codes file):
    unimorph_cache/<iso>            (one UniMorph TSV per language)
    ud_cache/<repo>.conllu          (one CoNLL-U treebank per UD repo)
    [--kaikki DUMP]                 (optional: also stream the Wiktextract dump)

Usage:
    python combine_seed_sources.py TIERA SEEN OUT_SEEDS OUT_GOLD \
        --unimorph-cache DIR --ud-cache DIR [--kaikki DUMP] [--names CSV]
"""
from __future__ import annotations
import argparse, importlib.util, json
from pathlib import Path

_HERE = Path(__file__).parent
def _load(name):
    spec = importlib.util.spec_from_file_location(name, _HERE / f"{name}.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

uni = _load("harvest_seeds_from_unimorph")
ud = _load("harvest_seeds_from_ud")
try:
    kk = _load("harvest_seeds_from_kaikki")
except Exception:  # noqa: BLE001
    kk = None

usable, select, load_names = uni.usable, uni.select, uni.load_names
SEED_CAP, GOLD_CAP = uni.SEED_CAP, uni.GOLD_CAP
ISO3 = ud.__dict__.get("ISO_HINT")  # not needed; iso comes from filenames/flags


def _add(pool: dict, iso: str, by_lemma: dict):
    """Merge a source's {lemma:[forms]} into the cross-source pool for one language."""
    tgt = pool.setdefault(iso, {})
    for lemma, forms in by_lemma.items():
        fs = tgt.setdefault(lemma, [])
        for f in forms:
            if f not in fs:
                fs.append(f)


def from_unimorph(cache: Path, keep) -> dict:
    pool = {}
    if not cache or not cache.is_dir():
        return pool
    for fp in sorted(cache.iterdir()):
        iso = fp.name.strip().lower()
        if len(iso) != 3 or not iso.isalpha() or not keep(iso):
            continue
        try:
            text = fp.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        _add(pool, iso, uni.pairs_by_lemma(text))
    return pool


def from_ud(cache: Path, keep) -> dict:
    pool = {}
    if not cache or not cache.is_dir():
        return pool
    flags = ud.parse_flags(ud.http_get(ud.FLAGS).decode("utf-8", "replace"))
    # map UD language name -> iso3 ; repo file stem is UD_<Name>-<TB>
    for fp in sorted(cache.glob("*.conllu")):
        repo = fp.stem
        lang = repo[3:].rsplit("-", 1)[0].replace("_", " ") if repo.startswith("UD_") else None
        if not lang or lang not in flags:
            continue
        iso = flags[lang][1].lower()
        if not keep(iso):
            continue
        try:
            conllu = fp.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        _add(pool, iso, ud.pairs_by_lemma(conllu))
    return pool


def from_kaikki(dump: Path, keep) -> dict:
    if not (kk and dump and dump.is_file()):
        return {}
    tierA = set(); seen = set()  # keep() already encodes the gate
    # reuse the streaming miner but gate with keep via a tiny wrapper: it checks tierA/seen,
    # so pass empties and filter by keep() on the result.
    by = kk.pairs_by_lemma_from_stream(kk.open_jsonl(dump), set(), set(), {"mul", "und"}, verbose=True)
    return {iso: bl for iso, bl in by.items() if keep(iso)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("tierA", type=Path)
    ap.add_argument("seen", type=Path, help="already-seeded iso codes (skip these)")
    ap.add_argument("out_seeds", type=Path)
    ap.add_argument("out_gold", type=Path)
    ap.add_argument("--unimorph-cache", type=Path, default=None)
    ap.add_argument("--ud-cache", type=Path, default=None)
    ap.add_argument("--kaikki", type=Path, default=None)
    ap.add_argument("--names", type=Path, default=None)
    ap.add_argument("--min", type=int, default=SEED_CAP + GOLD_CAP)
    # same code-switching / translation treebanks the single-source harvesters drop: their
    # "lemma" is another language (Turkish-German qtd, Turkish-English qti, Maghrebi-Arabic->French
    # qaf, Nigerian-Pidgin->English pcm, isolating Vietnamese vie). Never valid monolingual seeds.
    ap.add_argument("--exclude", default="pcm,qtd,qti,qaf,vie")
    args = ap.parse_args()

    tierA = {l.strip() for l in args.tierA.read_text(encoding="utf-8").splitlines() if l.strip()}
    seen = {l.strip() for l in args.seen.read_text(encoding="utf-8").splitlines() if l.strip()}
    exclude = {s.strip() for s in args.exclude.split(",") if s.strip()}
    names = load_names(args.names)
    keep = lambda iso: bool(iso) and iso not in tierA and iso not in seen and iso not in exclude  # noqa: E731

    pool: dict = {}
    for src in (from_unimorph(args.unimorph_cache, keep),
                from_ud(args.ud_cache, keep),
                from_kaikki(args.kaikki, keep)):
        for iso, bl in src.items():
            _add(pool, iso, bl)

    args.out_seeds.mkdir(parents=True, exist_ok=True)
    args.out_gold.mkdir(parents=True, exist_ok=True)
    name_map, emitted, summary = {}, 0, []
    for iso, by_lemma in pool.items():
        if len(by_lemma) < args.min:
            continue
        seed, gold = select(by_lemma)
        if len(seed) < SEED_CAP or len(gold) < 2:
            continue
        nm = names.get(iso, iso)
        (args.out_seeds / f"{iso}.tsv").write_text(
            f"# {iso} ({nm}) seed — UNION of UniMorph + UD + kaikki (verified). form\\tlemma\n"
            + "".join(f"{f}\t{l}\n" for f, l in seed), encoding="utf-8")
        (args.out_gold / f"{iso}.tsv").write_text(
            f"# {iso} ({nm}) held-out gold — union source, lemma-disjoint from seed. form\\tlemma\n"
            + "".join(f"{f}\t{l}\n" for f, l in gold), encoding="utf-8")
        name_map[iso] = nm; emitted += 1
        summary.append((iso, nm, len(by_lemma)))
    (args.out_seeds / "_names.json").write_text(
        json.dumps(name_map, ensure_ascii=False, indent=0, sort_keys=True), encoding="utf-8")
    summary.sort(key=lambda r: -r[2])
    print(f"\nunion near-miss languages emitted: {emitted}")
    for iso, nm, n in summary:
        print(f"    {iso}  {nm:26.26}  {n:>4} lemmas (union)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
