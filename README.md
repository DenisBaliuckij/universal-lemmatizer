# universal-lemmatizer

A **universal lemmatizer** prototype. It takes text in any language and returns lemmas,
following one flow:

```
text ─▶ language detection ─▶ apply an existing lemmatizer         ─▶ lemmas
                           └▶ or, if none exists, generate one ────┘
```

Both decisions come in **two variants**, exactly as in the concept:

| Stage | Interpretable variant | Neural variant |
|---|---|---|
| **Language detection** | match the text against held corpora / lexicons (transparent trigram + lexical-overlap scoring, script-gated, open-set rejection) | ask the configured LLM for an ISO 639-3 code |
| **Lemmatizer generation** (when a language has no rules) | adapt a **template** grammar: clone a donor language's rules and remap affixes | synthesise from **all artifacts**: prompts + ontology + donor template → LLM |

When a language *does* have rules, they are applied directly (Tier A). The neural variants
are **pluggable**: with no LLM endpoint configured they return nothing and the pipeline
falls back to the interpretable variant, so the whole thing runs offline.

This implements the design in the **`mother-of-lemmatizers-design`** repository.

## Dynamic integration

Nothing about which languages, rules, prompts or ontologies exist is hard-coded. Each of
the three source repositories is read **at runtime** and discovered by scanning, so adding
material to any of them is picked up with no code change here:

| Repository | What is pulled in | Adapter |
|---|---|---|
| **lingua-rules** | Clingo (ASP) grammar rules + TSV lexicons per language; the real engine is driven to generate forms, which Tier A **inverts** into a lemmatizer | `integration/lingua_rules.py` |
| **ontologies** | GOLD-based `OntoLing.json` morphology + per-language instances, as evidence for neural generation | `integration/ontologies.py` |
| **linguist-prompts** | per-language lemmatizer-building prompts for the neural generation path | `integration/prompts.py` |

Locations are resolved in `config.py` from environment variables (`ULEMMA_LINGUA_RULES`,
`ULEMMA_ONTOLOGIES`, `ULEMMA_LINGUIST_PROMPTS`, `ULEMMA_LLM_URL`, …) with local-checkout
defaults.

## How Tier A works (inverting lingua-rules)

lingua-rules *generates* forms (lemma → form). Lemmatization is the inverse, built two ways
and combined:

1. **Reverse index (exact):** every irregular (`exceptions.tsv`) and every generated form of
   every known lemma maps form → lemma.
2. **Generate-and-test guesser (productive):** for an out-of-vocabulary word, hypothesise
   stems by undoing suffixation, then *generate* each stem's paradigm through the real engine
   and keep a stem only if it actually produces the surface form. The rules decide what is
   valid — no morphology is re-encoded here.

## Install & run

```bash
python -m venv .venv
.venv\Scripts\python.exe -m pip install -e .          # clingo, pyyaml, requests
set PYTHONPATH=src

# lemmatize (interpretable detection + existing rules)
python -m unilemma.cli "The children were playing with the boxes."
python -m unilemma.cli "Кошки бегали по дому весь день."
python -m unilemma.cli --json "Die Kinder spielten im Garten."

# force a language, pick variants
python -m unilemma.cli --hint ru "..."
python -m unilemma.cli --lid neural --generate neural "..."   # needs ULEMMA_LLM_URL
```

Point the neural variants at the lab GPU LLM (data stays inside the HSE network).
Run this **on corpus-host**, where the GPU endpoint is localhost; `scripts/lab-gpu.env`
holds the ready values:

```bash
set -a; . scripts/lab-gpu.env; set +a      # ULEMMA_LLM_URL + model (qwen3:4b-instruct-2507)
python -m unilemma.cli --lid neural "The children were playing."
```

Live smoke tests for the neural paths run only when `ULEMMA_LLM_URL` is set:

```bash
PYTHONPATH=src python -m pytest tests/test_neural_live.py -v
```

## Output contract (one shape for every tier)

```json
{ "segments": [ { "span": [0,18],
  "language": { "iso639_3": "eng", "status": "known", "confidence": 0.87, "method": "interpretable", "script": "Latin" },
  "tier": "A", "grammar": { "id": "en@curated", "status": "curated", "sources": ["lingua-rules:en"] },
  "tokens": [ { "form": "children", "lemma": "child", "features": "number=plural", "confidence": 0.97, "origin": "curated" } ] } ] }
```

## Prototype scope & honest limits

- **Works now, offline:** interpretable detection (en/ru/de/fi sample corpora + any lingua-rules
  lexicon), Tier A for the ~958 languages that have rules, the uniform JSON contract.
- **Pluggable (needs an LLM endpoint):** neural detection and neural generation. Tested against
  a stubbed backend.
- **Function words** (the, and, with…) have no rules in lingua-rules and fall back to themselves —
  a closed-class list is future work.
- **Detection** is corpus-matching over small samples; a production build would swap in
  GlotLID/OpenLID at the same seam (design §3). Provide richer text via `ULEMMA_CORPUS`.
- **Template adaptation** currently clones a donor grammar and applies literal affix overrides;
  sound-correspondence / affix induction (design §7) is future work.
- Space-less scripts (Thai, CJK) are not yet segmented.

## Tests

```bash
PYTHONPATH=src .venv/Scripts/python.exe -m pytest tests/ -q
```

23 tests, run against the real lingua-rules engine (they skip if the checkout is absent).
