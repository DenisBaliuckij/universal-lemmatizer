#!/usr/bin/env python3
"""Harvest few-shot seed lexicons from kaikki.org / Wiktextract (external, high-coverage source).

Third external source after UniMorph and Universal Dependencies. kaikki.org publishes the
machine-readable Wiktextract extraction of Wiktionary. The English-edition raw dump
(`raw-wiktextract-data.jsonl.gz`, ~2.9GB gz / ~25GB raw, one JSON object per line) covers
thousands of languages glossed in English — by far the widest language inventory available.

Each entry: {"word": LEMMA, "lang_code": CODE, "lang": NAME, "pos": POS,
             "forms": [{"form": SURFACE, "tags": [...]}, ...], ...}
The lemma's own citation form is tagged "canonical"; inflected forms carry tags like
plural / past / participle / genitive. We mine genuinely-inflected open-class (form != lemma)
pairs and emit a seed + a LEMMA-DISJOINT held-out gold, reusing the exact UniMorph-harvester
filters (open class, no markup / script-mix / abbreviation, unambiguous forms).

Wiktionary codes are a mix of ISO 639-1 (2-letter, major langs) and ISO 639-3 (3-letter, the long
tail). We process ONLY 3-letter lang_codes (treated as ISO 639-3) — same discipline as the UniMorph
harvester. This sidesteps the 639-1->639-3 crosswalk AND skips the major languages (all already
Tier A), so what remains is exactly the rule-less long tail kaikki uniquely adds. Verified gold,
no fabrication; noisier than UniMorph/UD so filters are applied strictly and ambiguous forms dropped.

Runs on corpus-host (reaches kaikki.org). Streams the gz line-by-line (low RAM) and caps collected
lemmas per language, so memory stays small despite the 25GB stream.

Usage:
    # full dump (downloads to --cache if absent, else streams an existing local file):
    python harvest_seeds_from_kaikki.py RULES_DIRS_FILE SEEN_ISO_FILE OUT_SEEDS OUT_GOLD \
        --dump /mnt/text-corpus/kaikki_harvest/raw-wiktextract-data.jsonl.gz [--names GLOTTOLOG_CSV]
    # validate parsing on a small local file (e.g. the Simple-English extract):
    python harvest_seeds_from_kaikki.py RULES_DIRS_FILE SEEN_ISO_FILE OUT OUT --sample FILE.jsonl
"""
from __future__ import annotations
import argparse, gzip, importlib.util, io, json, re, sys, time
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

# reuse the UniMorph harvester's verified filters / selection / name loader
_U = Path(__file__).with_name("harvest_seeds_from_unimorph.py")
_spec = importlib.util.spec_from_file_location("uni_harvest", _U)
uni = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(uni)
usable, select, load_names, clean = uni.usable, uni.select, uni.load_names, uni.clean
SEED_CAP, GOLD_CAP = uni.SEED_CAP, uni.GOLD_CAP

DUMP_URL = "https://kaikki.org/dictionary/raw-wiktextract-data.jsonl.gz"
UA = {"User-Agent": "unilemma-seed-harvester"}             # generic; no user identity (privacy rule)

# kaikki/Wiktextract pos -> our open-class set. "name" (proper nouns) deliberately excluded.
OPEN_POS = {"noun", "verb", "adj", "adv"}
ISO3 = re.compile(r"^[a-z]{3}$")
# form tags that mark a non-inflection we must never treat as a (form->lemma) training pair:
SKIP_TAGS = {"canonical", "romanization", "transliteration", "romanisation",
             "alternative", "obsolete", "archaic", "rare", "misspelling",
             "abbreviation", "initialism", "acronym", "error-corrected"}
# a per-language collection cap: we only need SEED_CAP+GOLD_CAP good pairs, so stop hoarding once a
# language has plenty of candidate lemmas (keeps RAM tiny across the full multilingual stream).
LEMMA_CAP = 300


def forms_pairs(entry: dict) -> list[tuple[str, str]]:
    """(inflected_form, lemma) pairs from one kaikki entry, open-class only, canonical/noise dropped."""
    if entry.get("pos") not in OPEN_POS:
        return []
    lemma = entry.get("word")
    forms = entry.get("forms")
    if not lemma or not isinstance(forms, list):
        return []
    out = []
    for fm in forms:
        if not isinstance(fm, dict):
            continue
        tags = set(fm.get("tags", []) or [])
        if tags & SKIP_TAGS:                       # canonical/romanization/alt-form/abbrev etc.
            continue
        if not tags:                               # only raw_tags (un-normalized) -> too noisy, skip
            continue
        surface = clean(fm.get("form", ""))
        if not usable(surface, lemma):             # shared verified filter (script, markup, len, !=)
            continue
        out.append((surface, lemma))
    return out


def pairs_by_lemma_from_stream(lines, tierA: set, seen: set, exclude: set,
                               verbose: bool = False) -> dict[str, dict[str, list[str]]]:
    """Stream JSONL lines once; return {iso3: {lemma: [distinct inflected forms]}} for rule-less langs.

    Ambiguous surface forms (one surface analysed under >1 lemma within a language) are dropped, as in
    the UniMorph/UD harvesters. Per-language collection is capped at LEMMA_CAP lemmas to bound memory."""
    # per-language staging: raw pair list + form->lemmas ambiguity map; finalized lazily at the end
    raw: dict[str, list[tuple[str, str]]] = {}
    form_lemmas: dict[str, dict[str, set]] = {}
    capped: set[str] = set()
    n = 0
    for line in lines:
        n += 1
        if verbose and n % 1_000_000 == 0:
            print(f"  ...{n:,} lines, {len(raw)} rule-less langs seen", flush=True)
        if not line.strip():
            continue
        try:
            e = json.loads(line)
        except (ValueError, UnicodeDecodeError):
            continue
        iso = (e.get("lang_code") or "").strip().lower()
        if not ISO3.match(iso) or iso in tierA or iso in seen or iso in exclude:
            continue
        if iso in capped:
            continue
        pairs = forms_pairs(e)
        if not pairs:
            continue
        rl = raw.setdefault(iso, [])
        fm_map = form_lemmas.setdefault(iso, {})
        for form, lemma in pairs:
            rl.append((form, lemma))
            fm_map.setdefault(form, set()).add(lemma)
        if len({lm for _, lm in rl}) >= LEMMA_CAP:
            capped.add(iso)
    # finalize: drop ambiguous surfaces, dedupe forms per lemma
    out: dict[str, dict[str, list[str]]] = {}
    for iso, rl in raw.items():
        fm_map = form_lemmas[iso]
        by_lemma: dict[str, list[str]] = {}
        for form, lemma in rl:
            if len(fm_map[form]) != 1:             # ambiguous surface -> unscorable, skip
                continue
            fs = by_lemma.setdefault(lemma, [])
            if form not in fs:
                fs.append(form)
        by_lemma = {lm: fs for lm, fs in by_lemma.items() if fs}
        if by_lemma:
            out[iso] = by_lemma
    return out


def http_download(url: str, dest: Path, tries: int = 3) -> bool:
    dest.parent.mkdir(parents=True, exist_ok=True)
    for i in range(tries):
        try:
            with urlopen(Request(url, headers=UA), timeout=120) as r, open(dest, "wb") as fh:
                while True:
                    chunk = r.read(1 << 20)
                    if not chunk:
                        break
                    fh.write(chunk)
            return True
        except (HTTPError, URLError, TimeoutError, OSError) as ex:
            print(f"  download attempt {i+1} failed: {ex}", flush=True)
            time.sleep(5 * (i + 1))
    return False


def open_jsonl(path: Path):
    """Yield text lines from a .jsonl or .jsonl.gz file, streaming (never loads the whole file)."""
    if path.suffix == ".gz":
        with gzip.open(path, "rt", encoding="utf-8", errors="replace") as fh:
            yield from fh
    else:
        with open(path, "rt", encoding="utf-8", errors="replace") as fh:
            yield from fh


def emit(by_iso: dict[str, dict[str, list[str]]], out_seeds: Path, out_gold: Path,
         names: dict[str, str], min_lemmas: int) -> int:
    out_seeds.mkdir(parents=True, exist_ok=True)
    out_gold.mkdir(parents=True, exist_ok=True)
    name_map, summary, emitted = {}, [], 0
    for iso, by_lemma in by_iso.items():
        if len(by_lemma) < min_lemmas:
            continue
        seed, gold = select(by_lemma)
        if len(seed) < SEED_CAP or len(gold) < 2:
            continue
        nm = names.get(iso, iso)
        (out_seeds / f"{iso}.tsv").write_text(
            f"# {iso} ({nm}) seed — kaikki.org / Wiktextract (Wiktionary gold). form\\tlemma\n"
            + "".join(f"{f}\t{l}\n" for f, l in seed), encoding="utf-8")
        (out_gold / f"{iso}.tsv").write_text(
            f"# {iso} ({nm}) held-out gold — kaikki.org, lemma-disjoint from seed. form\\tlemma\n"
            + "".join(f"{f}\t{l}\n" for f, l in gold), encoding="utf-8")
        name_map[iso] = nm; emitted += 1
        summary.append((iso, nm, len(by_lemma)))
    (out_seeds / "_names.json").write_text(
        json.dumps(name_map, ensure_ascii=False, indent=0, sort_keys=True), encoding="utf-8")
    summary.sort(key=lambda r: -r[2])
    print(f"\nrule-less kaikki langs emitted: {emitted}")
    for iso, nm, k in summary:
        print(f"    {iso}  {nm:26.26}  {k:>4} lemmas")
    return emitted


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("rules_dirs_file", type=Path)
    ap.add_argument("seen_iso_file", type=Path, help="iso codes already seeded (skip these)")
    ap.add_argument("out_seeds", type=Path)
    ap.add_argument("out_gold", type=Path)
    ap.add_argument("--dump", type=Path, default=None,
                    help="path to raw-wiktextract-data.jsonl.gz (downloaded if missing)")
    ap.add_argument("--sample", type=Path, default=None,
                    help="process a local .jsonl(.gz) instead of the full dump (for validation)")
    ap.add_argument("--names", type=Path, default=None)
    ap.add_argument("--min", type=int, default=SEED_CAP + GOLD_CAP)
    ap.add_argument("--exclude", default="", help="comma-separated iso codes to skip")
    args = ap.parse_args()

    tierA = {l.strip() for l in args.rules_dirs_file.read_text(encoding="utf-8").splitlines() if l.strip()}
    seen = {l.strip() for l in args.seen_iso_file.read_text(encoding="utf-8").splitlines() if l.strip()}
    exclude = {s.strip() for s in args.exclude.split(",") if s.strip()}
    names = load_names(args.names)

    src = args.sample
    if src is None:
        if args.dump is None:
            ap.error("need --dump PATH or --sample FILE")
        src = args.dump
        if not src.is_file():
            print(f"downloading dump -> {src} ...", flush=True)
            if not http_download(DUMP_URL, src):
                print("download failed", file=sys.stderr); return 2
    print(f"streaming {src} (Tier A {len(tierA)}, already-seen {len(seen)})", flush=True)

    by_iso = pairs_by_lemma_from_stream(open_jsonl(src), tierA, seen, exclude, verbose=True)
    print(f"rule-less languages with usable pairs: {len(by_iso)}", flush=True)
    emit(by_iso, args.out_seeds, args.out_gold, names, args.min)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
