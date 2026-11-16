# Universal Lemmatizer — Design & Development Log

> Running notes that will seed the formal lemmatizer document. Append as work proceeds;
> keep decisions, rationale, and measured findings, not just outcomes.

## 1. Purpose

A **universal lemmatizer**: given arbitrary text, detect its language, then reduce each word
to its lemma (dictionary/citation form) — for *any* language, falling back gracefully when a
language has no dedicated resources. Built for the lab multilingual corpus work;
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

Endpoint = the GPU host OpenAI-compatible router `http://127.0.0.1:11434/v1`, model
`qwen3:4b-instruct-2507-q4_K_M`. Firewalled to the lab network → neural paths only work *on*
the GPU host (text never leaves). `scripts/lab-gpu.env` holds ready values.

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

- **Denominator:** Glottolog language list from the grammar container on the GPU host
  (`the Glottolog languages CSV (glottolog_languages.csv)`): **8,624 languages**, 7,865 with ISO 639-3.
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
the GPU host (`tools/harvest_seeds_from_chunks.py`): rule-less languages only, open classes only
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

Quality review of the first run caught and fixed four contamination classes (abbreviation
declensions, UniMorph's Kyrgyz Latin+Cyrillic homoglyph corruption, ambiguous forms, multiword
leaks); added filters for intra-token script mixing, abbreviations/acronyms, and case-only pairs.
**65 rule-less UniMorph languages, 63 promoted** (oci/mlg kept from Step 2). Tier B **7 → 51**.

### 5.6 Macrolanguage normalization + UD + measured lift (2026-11-16)

**Macrolanguage normalization.** UniMorph (and much NLP data) keys by ISO 639-3 *macrolanguage*
codes; Glottolog and lingua-rules use the *individual* code, so 22 seeds (Estonian, Persian,
Azerbaijani, Oromo, Pashto, Uzbek, Aymara, Haida, Arabic, Swahili…) went uncredited.
`src/unilemma/seeds/_macro_aliases.tsv` (one source of truth, resolved empirically against
Glottolog) maps individual→macro; `SeedRepo` reuses a macro seed for the individual code at
runtime, and `build_coverage_map` credits the individual languoid. 8 point at rule-less languoids
→ Tier B **51 → 59**; the other 10 map to already-Tier-A languages (redundant, alias kept correct).

**Step 4 — Universal Dependencies.** `tools/harvest_seeds_from_ud.py` mines gold (form, lemma) from
UD CoNLL-U treebanks (open-class UPOS), reusing the UniMorph filters. UD language→ISO via UD's own
`codes_and_flags.yaml` (parsed without a YAML lib); repo list via GitHub API, `.conllu` via raw
URLs (not API-rate-limited). Excluded code-switching / translation treebanks whose "lemma" is
another language (Naija→English, Turkish-German, Turkish-English, Maghrebi-Arabic→French glosses)
and isolating Vietnamese (case-only "pairs"). **46 net-new languages** (Croatian, Serbian, Old
Georgian, Javanese, Moksha, Sicilian, Middle Armenian, Old Occitan, Bambara, Nepali, Odia, Veps,
Livvi, Zazaki, S. Kurdish, Prakrit, many indigenous American/Tupí). Tier B **59 → 94** (living 84);
A+B+C real **15.2% → 16.1%**.

**Measured lift (GPU self-test, benchmarks/eval_seeds.py, qwen3-4b, lemma-disjoint held-out gold):**
**zero-shot 25% → seeded 51% (roughly double; +93/367 over ~64 languages)** — confirms UniMorph/UD
gold seeds transfer the overnight-loop finding at scale. Lift concentrates where the model fails the
morphology zero-shot (e.g. Oromo 0→3/6); neutral where it is already right (Nynorsk/Bokmål) or the
script is very hard (tonal Amuzgo/Otomi 0→0). Per-language table in `benchmarks/results.tsv`.

**Independent confirmation on UD-only gold (2026-11-16, 46 UD languages × 6 held-out = 276 items):**
**zero-shot 17.0% (47/276) → seeded 31.2% (86/276), ≈1.83×.** 19 languages improved, 24 unchanged,
3 regressed by one (noise). Biggest rescues where the model fails cold: Kangri 0→5/6, Nheengatu
0→5/6, Bambara 0→4/6, Gorontalo/Khoekhoe/Ruuli/Sicilian 0/1→3-4/6. Absolute accuracy is lower than
the UniMorph slice because UD's rule-less tail skews to harder low-resource languages — a floor of 9
Amazonian/Tupí/polysynthetic languages (arr, cpg, ctn, mpu, nhi, olo, qpm, xpg, zza) score 0/6 both
ways: few-shot has a ceiling there, and those are the cases a future Tier-A **rule** engine would
target. No language showed a net loss, so none pruned.

### 5.7 Step 5 — seeds from kaikki.org / Wiktextract (2026-11-16)

Third external verified source. `tools/harvest_seeds_from_kaikki.py` streams the raw English-
Wiktextract dump (~2.9 GB gz / ~25 GB, cached on `a local cache directory`) once at low RAM, mining open-class
inflected (form→lemma) pairs from each entry's `forms` list (dropping the `canonical`-tagged lemma
form, `raw_tags`-only noise, and a SKIP_TAGS set: romanization/alternative/abbreviation/…), reusing the
UniMorph verified filters and emitting a lemma-disjoint held-out gold. Restricted to **3-letter ISO
639-3 `lang_code`s** (treated as ISO 639-3) — this sidesteps the Wiktionary 639-1↔639-3 crosswalk and
skips the already-Tier-A majors (en/fr/de/ru…), so what remains is exactly the rule-less long tail.
Per-language collection capped at 300 lemmas to bound memory across the multilingual stream.

462 rule-less languages had usable pairs; **166 cleared the ≥14-lemma bar and were promoted** (Scots,
Silesian, Bavarian, Mingrelian, Kumyk, S. Altai, Inari/Lule Saami, Middle English, Old Spanish, many
minority + historical languages). Spot-checked across 7 scripts (Latin, Cyrillic, Georgian, Arabic):
genuine inflections, noise within tolerance. **Tier B 94 → 241 (living 212); A+B real 15.6% → 17.3%**;
Tier C 37 → 26 (11 promoted from zero-shot to measured few-shot). NB: the coverage builder reads
`coverage/data/seed_iso.txt` (a file, not a glob) — regenerate it from the seeds dir after adding seeds.

**Measured lift (GPU self-test, 42-language diverse sample × 6 held-out = 252 items):**
**zero-shot 12.3% (31/252) → seeded 32.9% (83/252), ≈2.7×** — the strongest lift of the three sources,
consistent with the kaikki tail being hard zero-shot. Independent third confirmation (UniMorph ≈2×,
UD ≈1.83×, kaikki ≈2.7×) that verified gold seeds transfer the effect across sources, scripts and
families. Prior UD run preserved as `benchmarks/results_ud.tsv`.

### 6. Productization (2026-11-16)

The research scaffold is now usable software: a `unilemma` CLI (`--file/--out`, formats
text/tsv/lemmas/conll/json) and a one-import library API (`unilemma.lemmatize`,
`unilemma.lemmatize_pairs`) over the same pipeline, so lemmatizing a corpus is one command or
one call. The neural path routes to **any** OpenAI-compatible endpoint via env
(`ULEMMA_LLM_URL`/`ULEMMA_LLM_MODEL`) — pointing it at a stronger GPU model is the measured
accuracy lever (no code change). CI (`.gitlab-ci.yml`) runs the suite (43 tests) on each push.

**Cross-source combination (null result).** `tools/combine_seed_sources.py` unions evidence
across the UniMorph/UD/kaikki caches for rule-less, not-yet-seeded languages. Over the
UniMorph+UD caches it produced only the four code-switching treebanks the single-source
harvesters already exclude (qtd/qti/qaf/pcm) → **zero valid new languages**. The per-source
harvests already captured the available monolingual signal; the tool remains for future caches.

## Open threads / future work
- UniMorph + UD + kaikki now harvested (Tier B 241); cross-source union adds nothing valid.
  Next scale sources are noisier still (per-edition Wiktextract for non-English glosses; the
  20 TB corpus auto-seed below).
- UD/kaikki historical & unmatched codes (pro, axm, cpg, qpm, xpg, rsk, xnt, mga…) have seeds but no
  Glottolog row to credit — extend the normalization layer.
- ~~Re-run the GPU self-test over the 46 UD seeds~~ DONE 2026-11-16: zero-shot 17% → seeded 31%
  (≈1.83×); no net-loss language, nothing pruned. The 9-language 0/6 floor (Amazonian/Tupí/
  polysynthetic) is the natural target for a future rule engine rather than few-shot.
- Auto-seed from the 20 TB corpus + local dictionaries for languages with local data.
- Bigger GPU model for the neural path; residual errors (seed-lemma hallucination, invariant
  over-strip, suppletive plurals).
