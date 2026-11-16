#!/usr/bin/env python3
"""Build a language-coverage map for the universal lemmatizer over the full Glottolog list.

Routes every Glottolog language to the best available lemmatization tier and flags which
gaps are *fillable* from local resources. Pure analysis — reads existing data, writes a CSV
+ a Markdown report. No network, no fabrication.

Tiers (priority A > B > C > D):
  A  Rule-based      : ISO in lingua-rules/rules/  -> deterministic lemmatization (inverts Clingo).
  B  Seed few-shot   : rule-less but has src/unilemma/seeds/<iso>.tsv -> measured few-shot neural.
  C  Zero-shot       : no rules/seed but in FLORES-200 -> model plausibly knows it (UNMEASURED).
  D  Fallback        : none of the above -> identity/segmentation best-effort.

Fillability (independent of tier, from languages_data_inventory.csv):
  seed_buildable : has local structured morphology to build a seed from
                   (rule_forms>0 OR has_dictionary OR total_grammar_files>=GRAMMAR_MIN).
"""
from __future__ import annotations
import csv, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
GLOTTOLOG = DATA / "glottolog_languages.csv"
RULES_DIRS = DATA / "lingua_rules_dirs.txt"   # raw dir names under lingua-rules/rules/
SEED_ISO = DATA / "seed_iso.txt"
# Shared with the runtime SeedRepo: individual ISO 639-3 -> macrolanguage code whose seed covers
# it. Seeds are keyed by macro code (UniMorph convention); Glottolog uses the individual code.
MACRO_ALIASES = HERE.parent / "src" / "unilemma" / "seeds" / "_macro_aliases.tsv"


def load_macro_aliases() -> dict:
    out: dict[str, str] = {}
    if not MACRO_ALIASES.is_file():
        return out
    for line in MACRO_ALIASES.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        toks = line.replace("\t", " ").split()
        if len(toks) >= 2 and toks[0].isalpha() and toks[1].isalpha():
            out[toks[0].lower()] = toks[1].lower()
    return out

# lingua-rules stores major languages under ISO 639-1 (2-letter) dirs and some dialect/
# historical variants with a "_suffix". Normalize every rule dir to an ISO 639-3 code so it
# matches Glottolog. (SIL/ISO 639 mappings; Kurdish ku→kmr Northern, Swahili sw→swh.)
ISO1_TO_ISO3 = {
    "de": "deu", "en": "eng", "es": "spa", "fi": "fin", "fr": "fra", "fy": "fry",
    "id": "ind", "it": "ita", "ku": "kmr", "pl": "pol", "pt": "por", "ru": "rus",
    "sw": "swh", "tr": "tur",
}
VARIANT_TO_ISO3 = {   # dialect / historical variant dirs
    "fr_acadian": "fra", "it_hist": "ita", "it_sardinian": "srd",
    "ku_hewrami": "hac", "ku_hist": "kmr", "pt_hist": "por",
}


def rules_iso() -> set[str]:
    """ISO 639-3 codes covered by lingua-rules, normalizing 2-letter and variant dirs."""
    out: set[str] = set()
    for d in (ln.strip() for ln in RULES_DIRS.read_text(encoding="utf-8").splitlines()):
        if not d:
            continue
        if len(d) == 3 and d.isalpha():
            out.add(d)
        elif d in VARIANT_TO_ISO3:
            out.add(VARIANT_TO_ISO3[d])
        elif d in ISO1_TO_ISO3:
            out.add(ISO1_TO_ISO3[d])
        else:
            base = d.split("_")[0]
            out.add(ISO1_TO_ISO3.get(base, base))
    return out
FLORES_ISO = DATA / "flores200_iso.txt"
INVENTORY = Path(r"C:\Repositories\langembed_skeleton\languages_data_inventory.csv")

GRAMMAR_MIN = 1          # >=1 grammar file counts as "has local grammar material"
OUT_CSV = HERE / "glottolog_coverage.csv"
OUT_MD = HERE / "COVERAGE.md"

DEAD = {"extinct"}       # endangerment statuses treated as non-living for the "living" cut


def load_set(p: Path) -> set[str]:
    return {ln.strip() for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()}


def to_int(s: str) -> int:
    try:
        return int(float(s))
    except (TypeError, ValueError):
        return 0


def main() -> int:
    rules = rules_iso()
    seeds = load_set(SEED_ISO)
    flores = load_set(FLORES_ISO)
    indiv_to_macro = load_macro_aliases()   # credit a macro-coded seed to its individual languoid

    # inventory keyed by iso639_3 and glottocode
    inv_by_iso: dict[str, dict] = {}
    inv_by_glotto: dict[str, dict] = {}
    with INVENTORY.open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            rec = {
                "rule_forms": to_int(row.get("rule_forms", "")),
                "rule_paradigms": to_int(row.get("rule_paradigms", "")),
                "grammar_files": to_int(row.get("total_grammar_files", "")),
                "has_dict": str(row.get("has_dictionary", "")).strip().lower() == "true",
            }
            iso = (row.get("iso639_3") or "").strip()
            glo = (row.get("glottocode") or "").strip()
            if iso:
                inv_by_iso[iso] = rec
            if glo:
                inv_by_glotto[glo] = rec

    # glottolog iso universe, for detecting capability codes that match no languoid
    glotto_iso: set[str] = set()
    with GLOTTOLOG.open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            v = (row.get("iso639_3") or "").strip()
            if v:
                glotto_iso.add(v)
    unmatched = {
        "rules": sorted(rules - glotto_iso),
        "seeds": sorted(seeds - glotto_iso),
        "flores": sorted(flores - glotto_iso),
    }

    rows_out = []
    counts = {"A": 0, "B": 0, "C": 0, "D": 0}
    living_counts = {"A": 0, "B": 0, "C": 0, "D": 0}
    macro = {}  # macroarea -> tier -> count
    seed_buildable_by_tier = {"A": 0, "B": 0, "C": 0, "D": 0}
    rules_extractable_not_compiled = 0   # inventory has rule_forms>0 but not in lingua-rules
    seed_in_rules = 0                    # sanity: seed langs that also have rules

    with GLOTTOLOG.open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            iso = (row.get("iso639_3") or "").strip()
            glo = (row.get("glottocode") or "").strip()
            name = row.get("name", "")
            family = row.get("family", "")
            area = (row.get("macroareas") or "").split(";")[0].strip()
            endg = (row.get("endangerment_status") or "").strip()

            has_rules = bool(iso) and iso in rules
            has_seed = bool(iso) and (iso in seeds or indiv_to_macro.get(iso) in seeds)
            in_flores = bool(iso) and iso in flores

            inv = inv_by_iso.get(iso) or inv_by_glotto.get(glo) or {}
            inv_rule_forms = inv.get("rule_forms", 0)
            inv_grammar = inv.get("grammar_files", 0)
            inv_dict = inv.get("has_dict", False)

            seed_buildable = (inv_rule_forms > 0) or inv_dict or (inv_grammar >= GRAMMAR_MIN)

            if has_rules:
                tier = "A"
            elif has_seed:
                tier = "B"
            elif in_flores:
                tier = "C"
            else:
                tier = "D"

            if has_seed and has_rules:
                seed_in_rules += 1
            if (inv_rule_forms > 0) and not has_rules:
                rules_extractable_not_compiled += 1

            counts[tier] += 1
            if endg not in DEAD:
                living_counts[tier] += 1
            macro.setdefault(area or "(unknown)", {"A": 0, "B": 0, "C": 0, "D": 0})[tier] += 1
            if seed_buildable:
                seed_buildable_by_tier[tier] += 1

            rows_out.append({
                "name": name, "iso639_3": iso, "glottocode": glo, "family": family,
                "macroarea": area, "endangerment": endg, "tier": tier,
                "has_rules": int(has_rules), "has_seed": int(has_seed),
                "flores200": int(in_flores), "inv_rule_forms": inv_rule_forms,
                "inv_grammar_files": inv_grammar, "inv_has_dict": int(inv_dict),
                "seed_buildable": int(seed_buildable),
            })

    total = len(rows_out)
    living_total = sum(living_counts.values())

    with OUT_CSV.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows_out[0].keys()))
        w.writeheader()
        w.writerows(rows_out)

    def pct(n, d):
        return f"{100*n/d:.1f}%" if d else "0%"

    # Top fillable gaps: Tier C/D but seed_buildable, living, ranked by local material
    fillable = [r for r in rows_out
                if r["tier"] in ("C", "D") and r["seed_buildable"]
                and r["endangerment"] not in DEAD]
    fillable.sort(key=lambda r: (r["inv_rule_forms"], r["inv_grammar_files"]), reverse=True)

    md = []
    md.append("# Universal Lemmatizer — Language Coverage Map\n")
    md.append(f"Denominator: **{total:,} Glottolog languages** "
              f"(from the grammar container's `glottolog_languages.csv`). "
              f"Living (non-extinct): **{living_total:,}**.\n")
    md.append("Tiers: **A** rule-based (deterministic, inverts lingua-rules) · "
              "**B** seed few-shot neural (measured) · **C** zero-shot neural "
              "(model-known proxy = FLORES-200; *unmeasured quality*) · "
              "**D** fallback (identity/segmentation).\n")

    md.append("## Coverage by tier\n")
    md.append("| Tier | All languages | % | Living only | % (living) |")
    md.append("|------|--------------:|---|------------:|-----------:|")
    labels = {"A": "A rule-based", "B": "B seed few-shot", "C": "C zero-shot (est.)",
              "D": "D fallback"}
    for t in ("A", "B", "C", "D"):
        md.append(f"| {labels[t]} | {counts[t]:,} | {pct(counts[t], total)} "
                  f"| {living_counts[t]:,} | {pct(living_counts[t], living_total)} |")
    real = counts["A"] + counts["B"]
    real_live = living_counts["A"] + living_counts["B"]
    md.append(f"| **A+B (real lemmatization)** | **{real:,}** | **{pct(real, total)}** "
              f"| **{real_live:,}** | **{pct(real_live, living_total)}** |")
    md.append(f"| **A+B+C (some capability)** | "
              f"**{real+counts['C']:,}** | **{pct(real+counts['C'], total)}** "
              f"| **{real_live+living_counts['C']:,}** "
              f"| **{pct(real_live+living_counts['C'], living_total)}** |\n")

    md.append("## Gap analysis — fillable vs dark\n")
    md.append(f"- **Rules extractable but not yet compiled into lingua-rules:** "
              f"{rules_extractable_not_compiled:,} languages have `rule_forms>0` in the local "
              f"inventory but no committed `.lp` rules → **Tier-A candidates** (upgrade path).")
    buildable_cd = seed_buildable_by_tier["C"] + seed_buildable_by_tier["D"]
    md.append(f"- **Seed-buildable gaps:** {buildable_cd:,} languages in Tier C/D have local "
              f"structured morphology (grammar files / dictionary / extracted rule forms) → "
              f"**seeds could be built from on-host data without web search.**")
    md.append(f"  - of which Tier D (no capability today): {seed_buildable_by_tier['D']:,}")
    md.append(f"  - of which Tier C (would upgrade zero-shot→measured): "
              f"{seed_buildable_by_tier['C']:,}")
    dark = counts["D"] - seed_buildable_by_tier["D"]
    md.append(f"- **Dark long tail:** {dark:,} Tier-D languages with *no* local morphology and "
              f"not in FLORES-200 — genuinely resourceless (many extinct/unwritten); "
              f"these rely on the fallback.")
    if seed_in_rules:
        md.append(f"- Note: {seed_in_rules} seed language(s) also have rules "
                  f"(routed to A; seed is redundant there).")
    md.append("")

    md.append("## By macroarea (tier counts)\n")
    md.append("| Macroarea | A | B | C | D | Total |")
    md.append("|-----------|--:|--:|--:|--:|------:|")
    for area in sorted(macro, key=lambda a: -sum(macro[a].values())):
        c = macro[area]
        tot = sum(c.values())
        md.append(f"| {area} | {c['A']} | {c['B']} | {c['C']} | {c['D']} | {tot} |")
    md.append("")

    md.append("## Top seed-buildable targets (living, Tier C/D, ranked by local material)\n")
    md.append("First 40 — have on-host grammar/dictionary data, so seeds are buildable locally:\n")
    md.append("| Language | ISO | Macroarea | Tier | rule_forms | grammar_files | dict |")
    md.append("|----------|-----|-----------|:----:|-----------:|--------------:|:----:|")
    for r in fillable[:40]:
        md.append(f"| {r['name']} | {r['iso639_3'] or '—'} | {r['macroarea']} | {r['tier']} "
                  f"| {r['inv_rule_forms']} | {r['inv_grammar_files']} "
                  f"| {'Y' if r['inv_has_dict'] else '—'} |")
    md.append("")
    md.append("## Caveats — ISO 639-3 code normalization required\n")
    md.append("Coverage is matched on Glottolog's ISO 639-3 assignments (individual-language "
              "codes). Some capability codes use **macrolanguage** or historical codes Glottolog "
              "does not carry, so they currently match no languoid and are **undercounted**:")
    md.append(f"- Seed codes unmatched: {len(unmatched['seeds'])} "
              f"({', '.join(unmatched['seeds']) or 'none'}) — e.g. swa→swh, grn→gug/gun, mlg→plt.")
    md.append(f"- Rule codes unmatched: {len(unmatched['rules'])} "
              f"({', '.join(unmatched['rules']) or 'none'}) — e.g. ota = Ottoman Turkish (historical).")
    md.append(f"- FLORES-200 codes unmatched: {len(unmatched['flores'])} "
              f"({', '.join(unmatched['flores'])}).")
    md.append("A macrolanguage↔individual normalization layer (SIL ISO-639-3 macrolanguage table) "
              "is the fix; it would credit these to their Glottolog member languoids. Headline "
              "shares are unaffected (handful of codes), but Tier B is distorted: **11 seed "
              "lexicons exist; only the 2 with individual codes (ind, zsm) are credited here.**\n")
    md.append(f"_Generated by `coverage/build_coverage_map.py`. Full per-language routing in "
              f"`coverage/glottolog_coverage.csv` ({total:,} rows)._")

    OUT_MD.write_text("\n".join(md) + "\n", encoding="utf-8")

    # console summary
    print(f"Languages: {total:,} (living {living_total:,})")
    for t in ("A", "B", "C", "D"):
        print(f"  Tier {t}: {counts[t]:>5,}  ({pct(counts[t], total)})  "
              f"living {living_counts[t]:,}")
    print(f"  A+B real: {real:,} ({pct(real, total)}) | +C: {real+counts['C']:,} "
          f"({pct(real+counts['C'], total)})")
    print(f"Rules extractable-not-compiled: {rules_extractable_not_compiled:,}")
    print(f"Seed-buildable in C/D: {buildable_cd:,} (dark tail: {dark:,})")
    print(f"Wrote {OUT_CSV.name} and {OUT_MD.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
