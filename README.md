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

## Install

```bash
python -m venv .venv
.venv/Scripts/python.exe -m pip install -e .          # clingo, pyyaml, requests
```

## Command line

Installs a `unilemma` command (or run `python -m unilemma.cli`):

```bash
unilemma "The children were playing with the boxes."     # human-readable
unilemma "Кошки бегали по дому весь день." --format tsv   # form<TAB>lemma per line
unilemma --file article.txt --format lemmas --out out.txt # file in / file out
cat corpus.txt | unilemma --format conllu --hint rus      # stdin, CoNLL-U for a parser
unilemma "Die Kinder spielten." --format json             # full contract

# pick variants
unilemma --hint ru "..."
unilemma --lid neural --generate neural "..."             # needs ULEMMA_LLM_URL
```

Formats: `text` (default) · `tsv` · `lemmas` · `conllu` (alias `conll`) · `json`.

### Morphology for parsing (CoNLL-U)

Every token carries, besides the lemma, a UD v2 view of its morphology so the output can be
fed to a dependency parser as pre-tagged CoNLL-U (HEAD/DEPREL are left `_` for the parser):

```
# text = Мальчики читали интересные книги.
1  мальчики    мальчик     NOUN  _  Case=Nom|Number=Plur               _ _ _  Origin=curated|LR=case:nominative,number:plural
2  читали      читать      VERB  _  Number=Plur|Tense=Past|VerbForm=Fin _ _ _ Origin=curated|LR=number:plural,verb_form:past
4  книги       книга       NOUN  _  _                                   _ _ _  Origin=curated|Analyses=книга/NOUN/Case:Acc,Number:Plur;книга/NOUN/Case:Gen,Number:Sing;книга/NOUN/Case:Nom,Number:Plur
```

- **UPOS** from the lingua-rules category (nouns→NOUN, verbs→VERB, adjectives→ADJ,
  pronouns→PRON, articles→DET).
- **FEATS** in UD names (`src/unilemma/ud.py` maps all 19 lingua-rules dimensions). Only the
  features that *every* reading of the chosen lemma agrees on — no context-free guessing.
  Pairs without a UD equivalent (e.g. `case=oblique`, `noun_class=…`) stay in `LR=` in MISC.
- **All readings** (`analyses` in JSON, `Analyses=` in MISC): lemma/UPOS/FEATS of each
  possible analysis, so a tagger or parser can choose the right one in context
  (`unilemma.conllu.parse_analyses` decodes it).
- Words lemmatized by the suffix guesser get the readings that the same edit script
  produces in the language's own paradigms.
- Neural tier: set `ULEMMA_LLM_MORPH=1` to also ask the LLM for UPOS + UD FEATS (validated
  against UD; off by default because the lemma-only prompt is the measured one).
- Web/API: `POST api/lemmatize` returns a `conllu` field; `{"format": "conllu"}` returns the
  CoNLL-U text itself. Evaluation on UD treebanks: `benchmarks/ud_morph_eval.py`.

## Use as a library

```python
import unilemma

unilemma.lemmatize("The children play.").lemmas()     # ['the', 'child', 'play', ...]
unilemma.lemmatize_pairs("The children play.")        # [('The','the'), ('children','child'), ...]
unilemma.lemmatize("Los gatos duermen.", hint="spa")  # full LemmatizeResult contract
```

## Pointing the neural path at a GPU model

The neural variants are optional and target any OpenAI-compatible endpoint. Point them at a
local/on-prem GPU model so text stays on your own network. **A larger model markedly lifts
accuracy** — the few-shot seeding effect is measured at ~2–2.7× over zero-shot (see `docs/DESIGN.md`):

```bash
set -a; . scripts/lab-gpu.env; set +a      # example: ULEMMA_LLM_URL + ULEMMA_LLM_MODEL
# or just:
export ULEMMA_LLM_URL=http://127.0.0.1:11434/v1
export ULEMMA_LLM_MODEL=<a-stronger-instruct-model>
unilemma --lid neural "The children were playing."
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
  "tokens": [ { "form": "children", "lemma": "child", "pos": "NOUN", "feats": "Number=Plur",
                "features": "number=plural", "confidence": 0.97, "origin": "curated",
                "analyses": [ { "lemma": "child", "upos": "NOUN", "feats": "Number=Plur", ... } ] } ] } ] }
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

## Coverage

Of Glottolog's 8,624 languages, the current routing is roughly **Tier A 1,254** (real
lingua-rules rules), **Tier B 241** (verified few-shot seeds harvested from UniMorph,
Universal Dependencies and kaikki/Wiktextract — all open-licensed gold), Tier C (zero-shot),
Tier D (none). A+B is ~17% of languages and climbing; the seed harvesters live in `tools/` and
the measured lift is in `docs/DESIGN.md`.

## Tests

```bash
PYTHONPATH=src .venv/Scripts/python.exe -m pytest -q
```

43 tests, run against the real lingua-rules engine (they skip if the checkout is absent).
CI runs the same suite on each push (`.gitlab-ci.yml`).
