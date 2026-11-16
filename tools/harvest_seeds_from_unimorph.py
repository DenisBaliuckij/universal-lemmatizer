#!/usr/bin/env python3
"""Harvest few-shot seed lexicons from UniMorph gold paradigms (external verified source).

Step 3 of the coverage push. Local grammar data is ~exhausted by Tier A (lingua-rules), so
real Tier-B scale needs external VERIFIED morphology. UniMorph (https://unimorph.github.io)
publishes one GitHub repo per language, keyed by ISO 639-3, each a TSV of gold
`lemma <TAB> inflected_form <TAB> MSD` triples hand-curated from reference grammars/wiktionary.

For every UniMorph language that has NO lingua-rules grammar (rule-less => Tier B territory),
mine genuinely-inflected open-class (form != lemma) pairs and emit a seed lexicon +
a LEMMA-DISJOINT held-out gold set (gold lemmas never appear among the seed lemmas, so the
self-test measures generalization to unseen words, not memorization). Verified, no web scrape,
no fabrication. Pairs feed NeuralGenerator._exemplars via SeedRepo.

Runs on the GPU host (reaches github.com / raw.githubusercontent.com; firewalled to the lab network).

Usage:
    python harvest_seeds_from_unimorph.py RULES_DIRS_FILE OUT_SEEDS OUT_GOLD \
        [--cache DIR] [--names GLOTTOLOG_CSV] [--min 14] [--only iso,iso,...]
"""
from __future__ import annotations
import argparse, csv, json, re, sys, time, unicodedata
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

API = "https://api.github.com/orgs/unimorph/repos?per_page=100&page={}"
RAW = "https://raw.githubusercontent.com/unimorph/{iso}/{branch}/{iso}"
UA = {"User-Agent": "unilemma-seed-harvester"}  # generic; no user identity (privacy rule)

# Open classes only. Closed classes (PRO, DET, ART, NUM, ADP, CONJ, AUX, PART, CLF, INTJ) are
# suppletive/function words: their "paradigms" would teach the model wrong lemmatization.
OPEN_POS = {"N", "V", "ADJ", "ADV"}
NOISE = re.compile(r"[#@\[\]{}*0-9]")          # extraction artefacts, note markers, digits
PUNCT = " \t.,;:!?'\"`´’()/\\|–—…"
SEED_CAP = 8
GOLD_CAP = 6


def clean(tok: str) -> str:
    return (tok or "").strip().strip(PUNCT).strip()


def _script_family(ch: str) -> str | None:
    """'LATIN' / 'CYRILLIC' / 'GREEK' / 'ARABIC' / 'DEVANAGARI' ... from the Unicode name."""
    try:
        return unicodedata.name(ch).split(" ")[0]
    except ValueError:
        return None


def single_script(tok: str) -> bool:
    """True if all letters share one script family. Keeps Latin+diacritics (all LATIN);
    rejects Latin+Cyrillic homoglyph corruption (e.g. UniMorph Kyrgyz 'жуугaнсыңap')."""
    fams = {f for ch in tok if ch.isalpha() and (f := _script_family(ch))}
    return len(fams) <= 1


def n_letters(tok: str) -> int:
    return sum(ch.isalpha() for ch in tok)


def wordlike(tok: str) -> bool:
    """A real inflectable word, not an abbreviation/acronym/number/markup fragment."""
    if "." in tok:                              # abbreviation marker (Bp., Dr., Mo.)
        return False
    if any(ch.isspace() for ch in tok):         # any Unicode whitespace = multiword
        return False
    if tok.isupper() and n_letters(tok) > 1:    # acronym (EU, NATO, CD)
        return False
    if not single_script(tok):                  # mixed-script homoglyph corruption
        return False
    return True


def usable(form: str, lemma: str, min_lemma_letters: int = 3) -> bool:
    if not form or not lemma or form == lemma:
        return False
    if form.lower() == lemma.lower():          # differ only in case = not morphology (sentence-initial)
        return False
    if NOISE.search(form) or NOISE.search(lemma):
        return False
    if any(c in form or c in lemma for c in "<>_=~-"):  # markup, morpheme boundaries, affix entries (-suffix)
        return False
    if form.isascii() != lemma.isascii():      # cross-script pair = transliteration artefact
        return False
    if not (1 < len(form) <= 32 and 1 < len(lemma) <= 32):
        return False
    if not wordlike(form) or not wordlike(lemma):
        return False
    # lemma must be a contentful word, not a 1-2 letter particle/abbreviation stub
    if n_letters(lemma) < min_lemma_letters:
        return False
    return True


def http_get(url: str, tries: int = 3) -> bytes | None:
    for i in range(tries):
        try:
            with urlopen(Request(url, headers=UA), timeout=30) as r:
                return r.read()
        except HTTPError as e:
            if e.code == 404:
                return None
            if e.code in (403, 429):            # rate-limited: back off
                time.sleep(5 * (i + 1))
                continue
            return None
        except (URLError, TimeoutError, OSError):
            time.sleep(2 * (i + 1))
    return None


def list_unimorph_isos() -> list[str]:
    """Every UniMorph repo whose name is a bare ISO 639-3 code (3 lowercase letters)."""
    isos, page = [], 1
    while True:
        body = http_get(API.format(page))
        if not body:
            break
        repos = json.loads(body)
        if not repos:
            break
        for r in repos:
            name = r.get("name", "")
            if re.fullmatch(r"[a-z]{3}", name):
                isos.append(name)
        if len(repos) < 100:
            break
        page += 1
        time.sleep(1)
    return sorted(set(isos))


def fetch_unimorph(iso: str, cache: Path | None) -> str | None:
    if cache:
        cp = cache / iso
        if cp.is_file():
            return cp.read_text(encoding="utf-8", errors="replace")
    for branch in ("master", "main"):
        body = http_get(RAW.format(iso=iso, branch=branch))
        if body is not None:
            text = body.decode("utf-8", errors="replace")
            if cache:
                cache.mkdir(parents=True, exist_ok=True)
                (cache / iso).write_text(text, encoding="utf-8")
            return text
    return None


def pairs_by_lemma(text: str) -> dict[str, list[str]]:
    """lemma -> list of distinct usable inflected forms, from a UniMorph TSV.

    Forms that are ambiguous (the same surface string analysed under more than one lemma) are
    dropped entirely — they cannot be scored or taught as a single (form->lemma) mapping."""
    raw_pairs: list[tuple[str, str]] = []
    form_lemmas: dict[str, set[str]] = {}
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        cols = line.split("\t")
        if len(cols) < 3:
            continue
        lemma, form, msd = clean(cols[0]), clean(cols[1]), cols[2].strip()
        pos = msd.split(";")[0].split(".")[0].strip().upper()  # "V.PTCP" -> "V"
        if pos not in OPEN_POS:
            continue
        if not usable(form, lemma):
            continue
        raw_pairs.append((form, lemma))
        form_lemmas.setdefault(form, set()).add(lemma)
    out: dict[str, list[str]] = {}
    for form, lemma in raw_pairs:
        if len(form_lemmas[form]) != 1:         # ambiguous surface form -> unscorable, skip
            continue
        forms = out.setdefault(lemma, [])
        if form not in forms:
            forms.append(form)
    return {lm: fs for lm, fs in out.items() if fs}


def select(by_lemma: dict[str, list[str]]):
    """One (form,lemma) exemplar per lemma; lemma-disjoint seed/gold split."""
    # Prefer normal word-length lemmas (4-12 letters) over very short stubs or long compounds,
    # which surface abbreviations/rare forms. Deterministic.
    def rank(l: str):
        nl = n_letters(l)
        common = 0 if l[:1].islower() else 1      # prefer common nouns/verbs over proper names
        return (0 if 4 <= nl <= 12 else 1, common, abs(nl - 7), nl, l)
    lemmas = sorted(by_lemma, key=rank)
    chosen = []
    for lemma in lemmas:
        forms = by_lemma[lemma]
        if not forms:
            continue
        # the form most changed from the lemma = clearest inflection signal
        form = max(forms, key=lambda f: (abs(len(f) - len(lemma)), f != lemma))
        chosen.append((form, lemma))
        if len(chosen) >= SEED_CAP + GOLD_CAP:
            break
    seed = chosen[:SEED_CAP]
    gold = chosen[SEED_CAP:SEED_CAP + GOLD_CAP]
    return seed, gold


def load_names(csv_path: Path | None) -> dict[str, str]:
    names: dict[str, str] = {}
    if not csv_path or not csv_path.is_file():
        return names
    with csv_path.open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            iso = (row.get("iso639_3") or row.get("iso_639_3") or row.get("iso639P3code")
                   or row.get("iso") or "").strip().lower()
            nm = (row.get("name") or row.get("Name") or "").strip()
            if iso and nm and iso not in names:
                names[iso] = nm
    return names


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("rules_dirs_file", type=Path, help="one lingua-rules iso3 per line (Tier A)")
    ap.add_argument("out_seeds", type=Path)
    ap.add_argument("out_gold", type=Path)
    ap.add_argument("--cache", type=Path, default=None, help="dir to cache downloaded UniMorph files")
    ap.add_argument("--names", type=Path, default=None, help="glottolog csv for iso->name")
    ap.add_argument("--min", type=int, default=SEED_CAP + GOLD_CAP,
                    help="min distinct lemmas to emit a language")
    ap.add_argument("--only", default="", help="comma-separated iso list to restrict to")
    args = ap.parse_args()

    tierA = {ln.strip() for ln in args.rules_dirs_file.read_text(encoding="utf-8").splitlines()
             if ln.strip()}
    names = load_names(args.names)
    args.out_seeds.mkdir(parents=True, exist_ok=True)
    args.out_gold.mkdir(parents=True, exist_ok=True)

    only = {s.strip() for s in args.only.split(",") if s.strip()}
    all_isos = sorted(only) if only else list_unimorph_isos()
    print(f"UniMorph languages discovered: {len(all_isos)}", flush=True)

    emitted, skipped_tierA, too_few, no_data = 0, 0, 0, 0
    summary = []
    name_map = {}
    for iso in all_isos:
        if iso in tierA:                       # rule-less only; Tier A uses the rule engine
            skipped_tierA += 1
            continue
        text = fetch_unimorph(iso, args.cache)
        if text is None:
            no_data += 1
            continue
        by_lemma = pairs_by_lemma(text)
        if len(by_lemma) < args.min:
            too_few += 1
            continue
        seed, gold = select(by_lemma)
        if len(seed) < SEED_CAP or len(gold) < 2:
            too_few += 1
            continue
        nm = names.get(iso, iso)
        (args.out_seeds / f"{iso}.tsv").write_text(
            f"# {iso} ({nm}) seed — UniMorph gold paradigms (verified). form\\tlemma\n"
            + "".join(f"{f}\t{l}\n" for f, l in seed), encoding="utf-8")
        (args.out_gold / f"{iso}.tsv").write_text(
            f"# {iso} ({nm}) held-out gold — UniMorph, lemma-disjoint from seed. form\\tlemma\n"
            + "".join(f"{f}\t{l}\n" for f, l in gold), encoding="utf-8")
        name_map[iso] = nm
        emitted += 1
        summary.append((iso, nm, len(by_lemma)))

    (args.out_seeds / "_names.json").write_text(
        json.dumps(name_map, ensure_ascii=False, indent=0, sort_keys=True), encoding="utf-8")

    summary.sort(key=lambda r: -r[2])
    print(f"\nrule-less UniMorph langs emitted: {emitted}")
    print(f"  skipped (already Tier A):        {skipped_tierA}")
    print(f"  skipped (too few lemmas):        {too_few}")
    print(f"  no data / fetch failed:          {no_data}")
    print(f"  seeds -> {args.out_seeds}")
    print(f"  gold  -> {args.out_gold}")
    print("  emitted (by distinct lemma count):")
    for iso, nm, n in summary:
        print(f"    {iso}  {nm:30.30}  {n:>6} lemmas")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
