# Universal Lemmatizer — Language Coverage Map

Denominator: **8,624 Glottolog languages** (from the grammar container's `glottolog_languages.csv`). Living (non-extinct): **7,390**.

Tiers: **A** rule-based (deterministic, inverts lingua-rules) · **B** seed few-shot neural (measured) · **C** zero-shot neural (model-known proxy = FLORES-200; *unmeasured quality*) · **D** fallback (identity/segmentation).

## Coverage by tier

| Tier | All languages | % | Living only | % (living) |
|------|--------------:|---|------------:|-----------:|
| A rule-based | 1,254 | 14.5% | 1,116 | 15.1% |
| B seed few-shot | 241 | 2.8% | 212 | 2.9% |
| C zero-shot (est.) | 26 | 0.3% | 26 | 0.4% |
| D fallback | 7,103 | 82.4% | 6,036 | 81.7% |
| **A+B (real lemmatization)** | **1,495** | **17.3%** | **1,328** | **18.0%** |
| **A+B+C (some capability)** | **1,521** | **17.6%** | **1,354** | **18.3%** |

## Gap analysis — fillable vs dark

- **Rules extractable but not yet compiled into lingua-rules:** 99 languages have `rule_forms>0` in the local inventory but no committed `.lp` rules → **Tier-A candidates** (upgrade path).
- **Seed-buildable gaps:** 1,643 languages in Tier C/D have local structured morphology (grammar files / dictionary / extracted rule forms) → **seeds could be built from on-host data without web search.**
  - of which Tier D (no capability today): 1,627
  - of which Tier C (would upgrade zero-shot→measured): 16
- **Dark long tail:** 5,476 Tier-D languages with *no* local morphology and not in FLORES-200 — genuinely resourceless (many extinct/unwritten); these rely on the fallback.
- Note: 17 seed language(s) also have rules (routed to A; seed is redundant there).

## By macroarea (tier counts)

| Macroarea | A | B | C | D | Total |
|-----------|--:|--:|--:|--:|------:|
| Africa | 266 | 38 | 9 | 2062 | 2375 |
| Papunesia | 289 | 17 | 5 | 1913 | 2224 |
| Eurasia | 369 | 130 | 10 | 1521 | 2030 |
| North America | 157 | 36 | 0 | 602 | 795 |
| South America | 99 | 17 | 2 | 600 | 718 |
| Australia | 71 | 3 | 0 | 315 | 389 |
| (unknown) | 3 | 0 | 0 | 90 | 93 |

## Top seed-buildable targets (living, Tier C/D, ranked by local material)

First 40 — have on-host grammar/dictionary data, so seeds are buildable locally:

| Language | ISO | Macroarea | Tier | rule_forms | grammar_files | dict |
|----------|-----|-----------|:----:|-----------:|--------------:|:----:|
| Yele | yle | Papunesia | D | 182 | 106 | — |
| Nung (Myanmar) | nun | Eurasia | D | 150 | 2 | — |
| Lonwolwol | crc | Papunesia | D | 104 | 0 | — |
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
| Interlingue (Occidental) | ile |  | D | 38 | 0 | — |
| Zauzou | zal | Eurasia | D | 37 | 0 | — |
| Chipaya | cap | South America | D | 36 | 17 | — |
| Suabo | szp | Papunesia | D | 35 | 0 | — |
| Zoogocho Zapotec | zpq | North America | D | 34 | 10 | — |
| Tindi | tin | Eurasia | D | 34 | 0 | — |
| 'Are'are | alu | Papunesia | D | 33 | 0 | — |
| Dupaninan Agta | duo | Papunesia | D | 32 | 3 | Y |
| Southern Bai | bfs | Eurasia | D | 31 | 5 | — |
| Narungga | nnr | Australia | D | 30 | 3 | — |
| Araki | akr | Papunesia | D | 30 | 1 | — |
| Caddo | cad | North America | D | 29 | 116 | — |
| Arikara | ari | North America | D | 29 | 59 | — |
| Sabanê | sae | South America | D | 28 | 1 | — |
| Yaqui | yaq | North America | D | 28 | 1 | — |
| Urim | uri | Papunesia | D | 26 | 96 | — |
| Kemezung | dmo | Africa | D | 26 | 1 | — |
| Magi | gkd | Papunesia | D | 24 | 0 | — |
| Phola | ypg | Eurasia | D | 23 | 1 | — |
| Bench | bcq | Africa | D | 23 | 1 | — |
| Worodougou | jud | Africa | D | 23 | 1 | — |
| Lakkia | lbc | Eurasia | D | 23 | 0 | — |
| Yapese | yap | Papunesia | D | 22 | 4 | — |
| Ebang | hbn | Africa | D | 22 | 1 | — |
| Q'anjob'al | kjb | North America | D | 20 | 54 | — |
| Karitiana | ktn | South America | D | 20 | 21 | — |

## Caveats — ISO 639-3 code normalization required

Coverage is matched on Glottolog's ISO 639-3 assignments (individual-language codes). Some capability codes use **macrolanguage** or historical codes Glottolog does not carry, so they currently match no languoid and are **undercounted**:
- Seed codes unmatched: 52 (ajp, ara, axm, aym, aze, bal, bua, cre, din, est, fas, frm, grn, gub, hai, hrv, hsi, kok, kon, ltg, mao, mga, mlg, nep, nno, nob, nrf, okm, ori, orm, ovd, pka, pra, pus, qpm, que, rom, rsk, sgs, sqi, srp, swa, tmh, tpw, uzb, wlm, xnt, xpq, xqa, yid, zgh, zza) — e.g. swa→swh, grn→gug/gun, mlg→plt.
- Rule codes unmatched: 4 (bnt, ota, sla, srd) — e.g. ota = Ottoman Turkish (historical).
- FLORES-200 codes unmatched: 14 (ajp, bos, est, grn, hrv, kon, ltg, lvs, nno, nob, srd, srp, twi, zho).
A macrolanguage↔individual normalization layer (SIL ISO-639-3 macrolanguage table) is the fix; it would credit these to their Glottolog member languoids. Headline shares are unaffected (handful of codes), but Tier B is distorted: **11 seed lexicons exist; only the 2 with individual codes (ind, zsm) are credited here.**

_Generated by `coverage/build_coverage_map.py`. Full per-language routing in `coverage/glottolog_coverage.csv` (8,624 rows)._
