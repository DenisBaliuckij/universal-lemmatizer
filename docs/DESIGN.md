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

### 5.3 Step 1 — compile extractable languages into Tier A (2026-11-16)

**Correction to an initial mis-measurement.** The first coverage run used a *stale local*
lingua-rules checkout (958 rule dirs) as Tier A, which undercounted: `origin/master` already had
**1,258** rule dirs (backlog batches #25–#51 had merged). So the true Tier-A baseline was
**1,249 (14.5%)**, not 951, and the "402 extractable-not-compiled" was computed against the
stale 958. Against master only **104** are genuinely uncompiled.

Ran the deterministic CPU-only synthesis harness (`.../grammar_rules/batch_conversion/
pipeline.py`) over the 402: 298 OK — but **all 298 were already on master** (synthesis
reproduced them), so they added **zero** new coverage. The real remainder is the 104 that even
the batch process could not land: 97 `nothing_usable` (no standard-modern paradigms after
filtering), 5 `test_failed`, 2 no host chunks.

**Salvaged the 5 test_failed → genuinely new Tier A.** Each had rules synthesized but a few
golden cells came from extraction/OCR noise (artefacts like `#`/`@` that will not ground).
Salvage tool (`batch_conversion/salvage.py`): demote each failing lemma to the exceptions table
(memorized, isolated from class rules); drop the few that will not ground even memorized (tlp
keeps 1 real irregular as an exception). No fabrication — only unreliable cells removed. All pass
lint + full golden tests: **har 567/567, kan 117/117, adx 76/76, tlp 28/28, ser 3/3** (Harari,
Kannada, Amdo Tibetan, Filomeno Mata Totonac, Kitanemuk). Shipped as lingua-rules **PR #52**
(branch `grammar-rules-tierA-fill`; master is protected so direct merge is impossible).

**Lessons:** (1) always measure coverage against `origin/master`, not a local checkout;
(2) `rule_forms>0` in the inventory ≠ a usable rule-set — 97/104 have no standard-modern
inflection in their grammars. No GPU used; sci-novelty ingest untouched.

**Net Step-1 result:** Tier A **1,249 → 1,254** once PR #52 merges (+5 genuinely new). The big
extractable backlog was already landed; the lever with real headroom is **Step 2 (seeds)**.

### 5.4 Step 2 — seeds from local grammar chunks (2026-11-16)

Harvested verified `(form→lemma)` seed pairs from the paradigm chunks already extracted on
corpus-host (`tools/harvest_seeds_from_chunks.py`): rule-less languages only, open classes only
(nouns/verbs/adjectives — pronouns/articles are suppletive and would teach *wrong*
lemmatization), standard-modern variety, with noise filters (markup tags, morpheme-boundary
hyphens, script mismatch, multiword, OCR artefacts). Pairs feed `SeedRepo` →
`NeuralGenerator._exemplars`, same mechanism as the web seeds.

**Honest ceiling finding:** of 1,971 chunk languages, **1,256 are already Tier A** and **~706
have too few clean inflection pairs**; only **~9 rule-less languages** clear the bar, and after
quality review **6** are trustworthy: **oci** (Occitan verbs), **ike** (Inuktitut noun cases),
**str** (N. Straits Salish verbs), **xaa** (Andalusian Arabic nouns), **mhl** (Mauwake),
**tum** (Tumbuka). Tier B **1 → 7**. The grammar-extraction data is essentially *consumed by
Tier A*; the rule-less remainder is sparse/noisy. The `~1,800 "seed-buildable"` figure from the
inventory (`has_dictionary`/`grammar_files` flags) **overcounts** — those flags do not imply
clean `(form,lemma)` inflection pairs exist.

**Conclusion — the real Tier-B lever is external verified sources**, not local data: UniMorph
(~170 langs, millions of gold paradigms) + Universal Dependencies (~150 langs, gold lemmas),
both reachable from the host. That is the deferred bulk-sourcing option and the recommended next
step for scaling Tier B beyond a handful.

### 5.5 Step 3 — seeds from UniMorph (external verified source) (2026-11-16)

`tools/harvest_seeds_from_unimorph.py` fetches UniMorph (one GitHub repo per language, keyed by
ISO 639-3, gold `lemma<TAB>form<TAB>MSD` triples) and, for every **rule-less** language (not in
`coverage/data/tierA_iso3.txt`), emits a seed lexicon + a held-out gold set. Same open-class /
noise / script filters as Step 2, plus a methodology upgrade: a **lemma-disjoint** seed↔gold
split — the eight seed exemplars and the six gold items come from *different* lemmas, so the
self-test measures generalization to unseen words, not form memorization. Stdlib only (urllib/
csv/json/re) → runs directly with host `python3`, no pip, no container needed. Parser unit-tested
locally (closed classes, digits, multiword, script mismatch all dropped; participles/adjectives
kept; 8/6 disjoint split verified).

Run on corpus-host (reaches github): `python3 harvest_seeds_from_unimorph.py tierA_iso3.txt
out_seeds out_gold --cache unimorph_cache --names /home/s939/glottolog/glottolog_languages.csv`.
Candidates land in a staging dir for quality review before promotion to `src/unilemma/seeds/`
+ `benchmarks/gold/`, then a GPU self-test (`benchmarks/eval_seeds.py`) proves seeded vs
zero-shot lift, same as the overnight web-seed loop.

## Open threads / future work
- Bulk auto-seeding from UniMorph (~170 langs, verified paradigms) + Universal Dependencies
  (~150 langs, gold lemmas) + kaikki/Wiktextract (thousands, noisier) — all reachable from host.
- Auto-seed from the 20 TB corpus + local dictionaries for languages with local data.
- Bigger GPU model for the neural path; residual errors (seed-lemma hallucination, invariant
  over-strip, suppletive plurals).
