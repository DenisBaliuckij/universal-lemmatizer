# Overnight seed-expansion run — STATUS

Autonomous loop: expand per-language seed lexicons for rule-less languages by web-sourcing
verified (form -> lemma) pairs, then self-test seed benefit on the GPU. Updated each tick.

## Tick step 0 — finish the PDF overwrite (until done)
The revised lemmatizer-survey PDF is staged at
`C:\Repositories\langembed_skeleton\ЛАНС_обзор_лемматизаторов.ОБНОВЛЁННЫЙ.pdf` but the original
`…\ЛАНС_обзор_лемматизаторов.pdf` was locked by an open viewer. Each tick, try to copy the staged
sibling over the original (PowerShell `Copy-Item -Force`). If it still errors as locked, skip and
retry next tick. Once it succeeds, delete the sibling and remove this step.

## Procedure per tick (one language)
1. Read this file; pick the first language in QUEUE not yet in DONE.
2. WebSearch for that language's inflectional morphology / lemma examples (noun plural->singular,
   verb->citation form). VERIFY pairs against the results. If you cannot verify ~10 solid pairs,
   mark it SKIPPED with the reason and move on — never fabricate morphology.
3. Write 8 verified pairs to `src/unilemma/seeds/<iso>.tsv`, and 5-6 *disjoint* verified pairs to
   `benchmarks/gold/<iso>.tsv`. Add the iso->name entry to NAMES in `benchmarks/eval_seeds.py`.
4. Sync the repo to corpus-host (`~/unilemma-lab`), commit locally.
5. Every 3 languages (and at the end): run `benchmarks/eval_seeds.py` on the GPU (detached),
   record the per-language zero-shot vs seeded deltas here.
6. Update DONE / SKIPPED below. When QUEUE is exhausted: final self-test, commit, write a
   summary table here, then STOP the loop (ScheduleWakeup stop:true).

## QUEUE (rule-less, model-known, typologically diverse)
hau (Hausa) · zsm (Malay) · ceb (Cebuano) · mlg (Malagasy) ·
amh (Amharic) · som (Somali) · quz (Quechua) · grn (Guarani)

## DONE (seeded vs zero-shot, self-test 2026-11-15T20:42Z)
- swa (Swahili) — seeded 4/6 vs zero-shot 2/6 (+2)
- tgl (Tagalog) — seeded 4/5 vs zero-shot 4/5 (+0; one flip each way)
- ind (Indonesian) — seeded 5/6 vs zero-shot 4/6 (+1)
- zul (Zulu) — seeded 5/6 vs zero-shot 0/6 (+5)
- TOTAL so far: seeded 18/23 (78%) vs zero-shot 10/23 (43%), +8 over 4 languages.
- xho (Xhosa) — seed+gold written (web-verified Bantu class prefixes); pending next self-test.

## SKIPPED
- yor (Yoruba) — predominantly analytic: plurality marked by the free particle «àwọn», not by
  affixes; "major word classes do not have inflectional properties" (Ajiboye; UD Yorùbá). Surface
  form ≈ lemma, so a seed lexicon has nothing to teach. (web-verified 2026-11-15)

## NOTES
- Self-test harness: `benchmarks/eval_seeds.py`; results append to `benchmarks/results.tsv`
  and the host log `~/unilemma-lab/selftest.log`.
- Only same-language seeds help (measured); never add cross-lingual exemplars.
- Keep the host gentle: the self-test nices itself and sleeps between GPU calls; the
  sci-novelty world-vector ingest is running on the same GPU — do not add heavy parallel load.
