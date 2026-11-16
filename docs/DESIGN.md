# Universal Lemmatizer — Design & Development Log

> Running notes that will seed the formal lemmatizer document. Append as work proceeds;
> keep decisions, rationale, and measured findings, not just outcomes.

## 1. Purpose

A **universal lemmatizer**: given arbitrary text, detect its language, then reduce each word
to its lemma (dictionary/citation form) — for *any* language, falling back gracefully when a
language has no dedicated resources. Built for НИУ ВШЭ / ЛАНС multilingual corpus work;
neural paths run on the lab GPU so text stays on-site.

Package `unilemma` (repo `C:\Repositories\universal-lemmatizer`, git `main`). Draws on three
sibling repos at runtime (nothing hard-coded): `lingua-rules` (Clingo grammar rules),
`ontologies` (morphology ontologies), `linguist-prompts` (LLM linguist prompts).

## 2. Architecture

Pipeline (`pipeline.py` → `UniversalLemmatizer`): **detect language → route to a lemmatization
strategy → emit lemmas with provenance (tier, origin, confidence)**. Every stage has an
**interpretable** variant and a **neural** variant; neural is pluggable and degrades to
interpretable/offline when no GPU is configured.

- **Language ID** (`langid/`): `interpretable.py` (trigram + lexical-overlap vs bundled sample
  corpora, script-gated, open-set) | `neural.py` (LLM returns ISO 639-3).
- **Lemmatization strategy**, by capability tier:
  - **Tier A — rule-based** (`lemmatizer/rulebased.py`): inverts the real `lingua-rules` Clingo
    engine. lingua-rules only *generates* (lemma→form); Tier A builds a reverse index
    (exceptions + generated paradigms of known lemmas) plus a generate-and-test guesser for OOV.
  - **Generation for rule-less languages** (`generate/`): `template.py` (clone a donor language's
    grammar + affix overrides) | `neural.py` (`NeuralGenerator`: task-first prompt + capped
    reference excerpts + few-shot seed exemplars → LLM).
- **Dynamic integration** (`integration/*.py`, resolved via `ULEMMA_*` env in `config.py`): all
  sibling repos scanned at runtime. `RuleRepo`, `OntologyRepo`, `PromptRepo`, `SeedRepo`.

Env: `ULEMMA_LLM_URL/MODEL/TIMEOUT/MAX_TOKENS/FEWSHOT`, `ULEMMA_SEEDS`, `ULEMMA_REPOS_ROOT`,
`ULEMMA_LINGUA_RULES`, `ULEMMA_ONTOLOGIES`, `ULEMMA_LINGUIST_PROMPTS`, `ULEMMA_CORPUS`,
`ULEMMA_LID_MIN_SCORE`. CLI: `unilemma` (`--lid`, `--generate`, `--hint`, `--json`).

## 3. Neural path — lab GPU wiring (commit a2ad799)

Endpoint = corpus-host OpenAI-compatible router `http://127.0.0.1:11434/v1`, model
`qwen3:4b-instruct-2507-q4_K_M`. Firewalled to the HSE network → neural paths only work *on*
corpus-host (text never leaves). `scripts/lab-gpu.env` holds ready values.

**Root-caused failure & fix:** the old prompt led with the uncapped linguist-prompts artifact
(~10 KB), which (a) tripped the 120 s timeout and (b) steered the 4B model to emit an ontology
spec instead of lemmas. Fix: **task-first** prompt, artifacts demoted to short capped excerpts,
`max_tokens` cap. 28 tests pass (23 offline + 5 live GPU smoke tests, gated on `ULEMMA_LLM_URL`).

## 4. Few-shot via per-language seed lexicons (commits ec13783 … c8ee7f4)

**Key measured finding: same-language few-shot exemplars roughly *double* neural-generation
accuracy; cross-lingual / same-family exemplars *hurt* this 4B model.**

- Design: `src/unilemma/seeds/<iso>.tsv` (`form<TAB>lemma`), loaded by `SeedRepo` at runtime.
  `NeuralGenerator._exemplars(iso)` returns that language's seed capped by `ULEMMA_LLM_FEWSHOT`
  (default 8), or `[]` → zero-shot. **Never borrows another language's exemplars.**
- Rejected experiments (don't repeat): mixed typologically-diverse set (55→36%), typology-matched
  banks (55→45%), same-family Zulu-for-Swahili (33→17%). All regressed.
- **Overnight self-test (11 languages, held-out gold disjoint from seeds):**
  seeded **38/57 (67%)** vs zero-shot **19/57 (33%)**, +19. Biggest gains where zero-shot fails
  the morphology (Bantu noun-class prefixes: Zulu +5, Xhosa/Malay/Guarani +3). ~0 gain where the
  model already handles it (Cebuano, Tagalog) or the pattern is irregular/suppletive (Hausa).
- Seeds so far (11): swa, tgl, ind, zul, xho, zsm, ceb, hau, mlg, som, grn. Three languages were
  **skipped rather than fabricated** (yor analytic, amh Ge'ez not web-verifiable, quz degenerate).

## 5. Coverage over all languages (in progress — 2026-11-16)

Goal: route **every** language to the best available tier and measure coverage honestly.

- **Denominator:** Glottolog language list from the grammar container on corpus-host
  (`/home/s939/glottolog/glottolog_languages.csv`): **8,624 languages**, 7,865 with ISO 639-3.
  (1,234 extinct, ~750 moribund/nearly-extinct — most have little/no digital morphology.)
- **Capability signals assembled locally:**
  - Tier A (rules): **938** ISO codes in `lingua-rules/rules/`.
  - Tier B (seeds): **11** seed lexicons.
  - Zero-shot candidate (model-known proxy): FLORES-200 language set.
  - Resource/fillability: `languages_data_inventory.csv` (3,287 langs) — `rule_forms`,
    grammar-file counts, `has_dictionary` → flags *fillable* gaps vs the dark long tail.
- **Deliverable:** `coverage/build_coverage_map.py` → `coverage/glottolog_coverage.csv` (per
  language: tier + signals) + `coverage/COVERAGE.md` (counts, breakdowns, gap analysis).
- Decision (user, 2026-11-16): build the **coverage map first**, before any bulk seed-building,
  to see exactly where the gaps are.

### 5.1 Results (`coverage/COVERAGE.md`, 2026-11-16)

Over all **8,624** Glottolog languages (7,390 living):

| Tier | All | Living |
|------|----:|-------:|
| A rule-based (real) | 951 (11.0%) | 857 |
| B seed few-shot (measured) | 1 | 1 |
| C zero-shot (model-known est.) | 68 | 67 |
| D fallback | 7,604 (88.2%) | 6,465 |
| **A+B+C = some capability** | **1,020 (11.8%)** | **925** |

**Gap analysis (the actionable part):**
- **402** languages have extracted `rule_forms>0` locally but no committed `.lp` → **Tier-A
  upgrade candidates** (compile existing rules).
- **2,100** Tier-C/D languages have local grammar files / dictionaries / extracted rule forms →
  **seeds buildable from on-host data, no web search** (e.g. Harari 1,215 rule-forms; Amdo
  Tibetan; Yele 106 grammar files). These are the high-value seed targets.
- **5,558** Tier-D languages are genuinely dark (no local morphology, not high-resource) — many
  extinct/unwritten; rely on fallback. This is the realistic ceiling of "all languages."

### 5.2 Two bugs found & fixed while building the map (verify-before-report paid off)

1. **Missing 2-letter rule dirs.** lingua-rules stores *major* languages under ISO 639-1 dirs
   (`de`, `fr`, `ru`, `fi`, `it`, `es`, `pl`, `pt`, `tr`, `sw`, `id`, …) + variant suffixes
   (`it_sardinian`, `fr_acadian`, `ku_hewrami`). A naive `^[a-z]{3}$` filter dropped all 20,
   wrongly putting French/Russian/German/Italian/Polish into Tier C. Fixed with a documented
   `ISO1_TO_ISO3` + `VARIANT_TO_ISO3` alias map → Tier A 937→951.
2. **Macrolanguage↔individual mismatch.** Seeds/FLORES use macrolanguage codes Glottolog does
   not carry (swa→swh, grn→gug, mlg→plt; FLORES zho/srp/hrv/…). These matched no languoid and
   were undercounted. Documented as a required normalization layer (SIL ISO-639-3 macrolanguage
   table); headline shares unaffected.

**Strategic finding:** the 11 overnight seeds mostly targeted languages that *already* have
Tier-A rules (ceb, hau, tgl, xho, zul, som, ind) — so they add little *new* coverage (only zsm
is a credited rule-less seed). Future seed-building should target the **2,100 rule-less,
seed-buildable** languages instead, to maximize new coverage rather than duplicate Tier A.

Artifacts: `coverage/build_coverage_map.py` (reproducible), `coverage/glottolog_coverage.csv`
(8,624-row per-language routing), `coverage/COVERAGE.md` (report), `coverage/data/` (inputs).

### 5.3 Step 1 executed — compiled 298 extractable languages into Tier A (2026-11-16)

The 402 "extractable-not-compiled" languages already had paradigm chunks extracted on
corpus-host (`/mnt/text-corpus/grammar_rules/chunks/<iso>/`, `rule_forms>0`) but were never
synthesized. Ran the existing deterministic, CPU-only synthesis harness
(`corpus-host-infra/text-corpus-tools/grammar_rules/batch_conversion/pipeline.py`) locally over
400 of them (2 had no host chunks): `synthesize.py` → `lint_language` → full golden-test pass.

**Result: 298 OK**, 97 `nothing_usable` (no standard-modern paradigms survived filtering), 5
`test_failed` (har 2/569, kan 5/122, adx 30/106, tlp 6/40, ser 5/8 — deferred for salvage).
Each OK language gets `rules/<iso>/` + `tests/<iso>/` validated by construction (includes
Sumerian, Navajo, Chechen, and many low-resource languages). Committed to lingua-rules branch
`grammar-rules-extractable-fill` (`rules/` 958 → 1,256).

**Coverage impact:** Tier A **951 → 1,249** (+298), real lemmatization **11.0% → 14.5%**;
extractable-not-compiled **402 → 104**. No GPU used (synthesis is pure CPU over pre-extracted
chunks), so the sci-novelty ingest was untouched.

Follow-ups: salvage the 5 test_failed (mark the few failing cells as exceptions — the pipeline's
own mechanism for irregulars); the 97 nothing_usable mostly lack standard-modern inflection in
their grammars. Next coverage lever = Step 2 (seeds for the ~1,800 remaining rule-less but
seed-buildable languages).

## Open threads / future work
- Bulk auto-seeding from UniMorph (~170 langs, verified paradigms) + Universal Dependencies
  (~150 langs, gold lemmas) + kaikki/Wiktextract (thousands, noisier) — all reachable from host.
- Auto-seed from the 20 TB corpus + local dictionaries for languages with local data.
- Bigger GPU model for the neural path; residual errors (seed-lemma hallucination, invariant
  over-strip, suppletive plurals).
