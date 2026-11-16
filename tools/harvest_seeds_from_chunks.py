#!/usr/bin/env python3
"""Harvest verified (form -> lemma) seed pairs from grammar-extraction chunks.

Step 2 of the coverage push: for rule-LESS languages (no lingua-rules Tier A), mine the paradigm
chunks already extracted from corpus grammars for genuinely-inflected (form != lemma) pairs, and
write few-shot seed lexicons + disjoint held-out gold. Verified from grammars, local, no web, no
fabrication. Pairs feed NeuralGenerator._exemplars via SeedRepo.

Usage: python harvest_seeds_from_chunks.py CHUNKS_DIR RULES_DIRS_FILE OUT_SEEDS OUT_GOLD [--min 6]
"""
from __future__ import annotations
import argparse, json, re
from pathlib import Path

KEEP_VARIETIES = {"standard_modern", "historical"}
# Open classes only: closed classes (pronouns, articles, numerals, adpositions...) are
# suppletive — their "paradigms" are distinct lemmas, so (form->lemma) would be wrong.
OPEN_CLASSES = {"nouns", "verbs", "adjectives", "adverbs"}
NOISE = re.compile(r"[#@\[\]{}*0-9]")      # extraction/OCR artefacts, note markers, digits
PUNCT = " \t.,;:!?'\"`´’()/\\|-–—…"
SEED_CAP = 8
GOLD_CAP = 6


def clean(tok: str) -> str:
    return (tok or "").strip().strip(PUNCT).strip()


def usable(form: str, lemma: str) -> bool:
    if not form or not lemma or form == lemma:
        return False
    if " " in form or " " in lemma:            # multi-word = syntax, not inflection
        return False
    if NOISE.search(form) or NOISE.search(lemma):
        return False
    # internal hyphen = morpheme-boundary artefact; markup tags = extraction noise
    if any(c in form or c in lemma for c in "-<>_=~"):
        return False
    # form and lemma must share a script (ASCII-Latin vs non-ASCII mismatch = translit artefact)
    if form.isascii() != lemma.isascii():
        return False
    if not (1 < len(form) <= 32 and 1 < len(lemma) <= 32):
        return False
    return True


def pairs_for_language(chunk_dir: Path):
    """Ordered unique (form, lemma) pairs from a language's standard-modern paradigms."""
    seen, out = set(), []
    for jf in sorted(chunk_dir.glob("*.json")):
        try:
            ans = json.loads(jf.read_text(encoding="utf-8")).get("answer") or {}
        except Exception:
            continue
        if ans.get("variety") not in KEEP_VARIETIES:
            continue
        for par in ans.get("paradigms") or []:
            if (par.get("category") or "").strip().lower() not in OPEN_CLASSES:
                continue                       # skip suppletive closed classes
            if par.get("irregular"):
                continue                       # irregular/suppletive lemmas mislead few-shot
            lemma = clean(par.get("lemma", ""))
            for fr in par.get("forms") or []:
                form = clean(fr.rsplit("|", 1)[-1]) if "|" in fr else ""
                if usable(form, lemma) and (form, lemma) not in seen:
                    seen.add((form, lemma))
                    out.append((form, lemma))
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("chunks_dir", type=Path)
    ap.add_argument("rules_dirs_file", type=Path, help="one lingua-rules code per line (Tier A)")
    ap.add_argument("out_seeds", type=Path)
    ap.add_argument("out_gold", type=Path)
    ap.add_argument("--min", type=int, default=6, help="min pairs to emit a language")
    args = ap.parse_args()

    tierA = {ln.strip() for ln in args.rules_dirs_file.read_text(encoding="utf-8").splitlines()
             if ln.strip()}
    args.out_seeds.mkdir(parents=True, exist_ok=True)
    args.out_gold.mkdir(parents=True, exist_ok=True)

    emitted, skipped_tierA, too_few, total_pairs = 0, 0, 0, 0
    summary = []
    for cd in sorted(p for p in args.chunks_dir.iterdir() if p.is_dir()):
        iso = cd.name
        if iso in tierA:                     # rule-less only
            skipped_tierA += 1
            continue
        pairs = pairs_for_language(cd)
        if len(pairs) < args.min:
            too_few += 1
            continue
        seed = pairs[:SEED_CAP]
        gold = pairs[SEED_CAP:SEED_CAP + GOLD_CAP]
        if len(gold) < 2:                    # need a real held-out set to be worth it
            too_few += 1
            continue
        hdr = f"# {iso} seed — harvested from corpus-grammar chunks (verified, no web). form\\tlemma\n"
        (args.out_seeds / f"{iso}.tsv").write_text(
            hdr + "".join(f"{f}\t{l}\n" for f, l in seed), encoding="utf-8")
        (args.out_gold / f"{iso}.tsv").write_text(
            f"# {iso} held-out gold (disjoint from seed) — form\\tlemma\n"
            + "".join(f"{f}\t{l}\n" for f, l in gold), encoding="utf-8")
        emitted += 1
        total_pairs += len(pairs)
        summary.append((iso, len(pairs), len(seed), len(gold)))

    summary.sort(key=lambda r: -r[1])
    print(f"rule-less chunk langs emitted: {emitted}")
    print(f"  skipped (already Tier A): {skipped_tierA}")
    print(f"  skipped (too few usable pairs): {too_few}")
    print(f"  avg pairs/emitted lang: {total_pairs/emitted:.1f}" if emitted else "  (none)")
    print("  top by pair count:")
    for iso, n, s, g in summary[:20]:
        print(f"    {iso:5} {n:>4} pairs  (seed {s}, gold {g})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
