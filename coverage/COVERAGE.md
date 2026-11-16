# Universal Lemmatizer — Language Coverage Map

Denominator: **8,624 Glottolog languages** (from the grammar container's `glottolog_languages.csv`). Living (non-extinct): **7,390**.

Tiers: **A** rule-based (deterministic, inverts lingua-rules) · **B** seed few-shot neural (measured) · **C** zero-shot neural (model-known proxy = FLORES-200; *unmeasured quality*) · **D** fallback (identity/segmentation).

## Coverage by tier

| Tier | All languages | % | Living only | % (living) |
|------|--------------:|---|------------:|-----------:|
| A rule-based | 951 | 11.0% | 857 | 11.6% |
| B seed few-shot | 1 | 0.0% | 1 | 0.0% |
| C zero-shot (est.) | 68 | 0.8% | 67 | 0.9% |
| D fallback | 7,604 | 88.2% | 6,465 | 87.5% |
| **A+B (real lemmatization)** | **952** | **11.0%** | **858** | **11.6%** |
| **A+B+C (some capability)** | **1,020** | **11.8%** | **925** | **12.5%** |

## Gap analysis — fillable vs dark

- **Rules extractable but not yet compiled into lingua-rules:** 402 languages have `rule_forms>0` in the local inventory but no committed `.lp` rules → **Tier-A candidates** (upgrade path).
- **Seed-buildable gaps:** 2,100 languages in Tier C/D have local structured morphology (grammar files / dictionary / extracted rule forms) → **seeds could be built from on-host data without web search.**
  - of which Tier D (no capability today): 2,046
  - of which Tier C (would upgrade zero-shot→measured): 54
- **Dark long tail:** 5,558 Tier-D languages with *no* local morphology and not in FLORES-200 — genuinely resourceless (many extinct/unwritten); these rely on the fallback.
- Note: 7 seed language(s) also have rules (routed to A; seed is redundant there).

## By macroarea (tier counts)

| Macroarea | A | B | C | D | Total |
|-----------|--:|--:|--:|--:|------:|
| Africa | 210 | 0 | 22 | 2143 | 2375 |
| Papunesia | 197 | 0 | 9 | 2018 | 2224 |
| Eurasia | 291 | 1 | 33 | 1705 | 2030 |
| North America | 126 | 0 | 1 | 668 | 795 |
| South America | 66 | 0 | 3 | 649 | 718 |
| Australia | 58 | 0 | 0 | 331 | 389 |
| (unknown) | 3 | 0 | 0 | 90 | 93 |

## Top seed-buildable targets (living, Tier C/D, ranked by local material)

First 40 — have on-host grammar/dictionary data, so seeds are buildable locally:

| Language | ISO | Macroarea | Tier | rule_forms | grammar_files | dict |
|----------|-----|-----------|:----:|-----------:|--------------:|:----:|
| Harari | har | Africa | D | 1215 | 0 | — |
| Kannada | kan | Eurasia | C | 413 | 5 | — |
| Amdo Tibetan | adx | Eurasia | D | 380 | 68 | — |
| Yele | yle | Papunesia | D | 182 | 106 | — |
| Mauwake | mhl | Papunesia | D | 177 | 1 | — |
| Nung (Myanmar) | nun | Eurasia | D | 150 | 2 | — |
| Lonwolwol | crc | Papunesia | D | 104 | 0 | — |
| Filomeno Mata Totonac | tlp | North America | D | 102 | 4 | — |
| Occitan | oci | Eurasia | C | 91 | 0 | — |
| Kono (Guinea) | knu | Africa | D | 64 | 0 | — |
| Jehai | jhi | Eurasia | D | 63 | 0 | — |
| Mandara | tbf | Papunesia | D | 60 | 1 | — |
| Ersu | ers | Eurasia | D | 54 | 18 | — |
| Nyakyusa-Ngonde | nyy | Africa | D | 54 | 0 | — |
| Kituba (Congo) | mkw | Africa | D | 49 | 2 | — |
| Lojban | jbo | North America | D | 49 | 1 | — |
| Kove | kvc | Papunesia | D | 48 | 2 | — |
| Bafut | bfd | Africa | D | 44 | 1 | — |
| Kagayanen | cgc | Papunesia | D | 42 | 0 | — |
| Paiwan | pwn | Papunesia | D | 40 | 2 | Y |
| Tumbuka | tum | Africa | C | 39 | 3 | — |
| Northern Bobo Madaré | bbo | Africa | D | 39 | 0 | — |
| Interlingue (Occidental) | ile |  | D | 38 | 0 | — |
| Zauzou | zal | Eurasia | D | 37 | 0 | — |
| Chipaya | cap | South America | D | 36 | 17 | — |
| Kesawai | xes | Papunesia | D | 36 | 1 | — |
| Suabo | szp | Papunesia | D | 35 | 0 | — |
| Zoogocho Zapotec | zpq | North America | D | 34 | 10 | — |
| Southern Sotho | sot | Africa | C | 34 | 5 | — |
| Tindi | tin | Eurasia | D | 34 | 0 | — |
| 'Are'are | alu | Papunesia | D | 33 | 0 | — |
| Mingrelian | xmf | Eurasia | D | 32 | 25 | — |
| Dupaninan Agta | duo | Papunesia | D | 32 | 3 | Y |
| Southern Bai | bfs | Eurasia | D | 31 | 5 | — |
| Narungga | nnr | Australia | D | 30 | 3 | — |
| Araki | akr | Papunesia | D | 30 | 1 | — |
| Caddo | cad | North America | D | 29 | 116 | — |
| Arikara | ari | North America | D | 29 | 59 | — |
| Hadza | hts | Africa | D | 29 | 36 | — |
| Bugawac | buk | Papunesia | D | 29 | 1 | — |

## Caveats — ISO 639-3 code normalization required

Coverage is matched on Glottolog's ISO 639-3 assignments (individual-language codes). Some capability codes use **macrolanguage** or historical codes Glottolog does not carry, so they currently match no languoid and are **undercounted**:
- Seed codes unmatched: 3 (grn, mlg, swa) — e.g. swa→swh, grn→gug/gun, mlg→plt.
- Rule codes unmatched: 2 (ota, srd) — e.g. ota = Ottoman Turkish (historical).
- FLORES-200 codes unmatched: 14 (ajp, bos, est, grn, hrv, kon, ltg, lvs, nno, nob, srd, srp, twi, zho).
A macrolanguage↔individual normalization layer (SIL ISO-639-3 macrolanguage table) is the fix; it would credit these to their Glottolog member languoids. Headline shares are unaffected (handful of codes), but Tier B is distorted: **11 seed lexicons exist; only the 2 with individual codes (ind, zsm) are credited here.**

_Generated by `coverage/build_coverage_map.py`. Full per-language routing in `coverage/glottolog_coverage.csv` (8,624 rows)._
