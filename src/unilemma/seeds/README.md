# Seed lexicons — few-shot exemplars for neural generation

One `<iso639_3>.tsv` per language, each line `surface_form<TAB>lemma`. These are the
few-shot exemplars shown to the neural generator (`generate/neural.py`) when it has to
lemmatize a language that has **no lingua-rules grammar**.

## Why only same-language seeds

Measured on the lab GPU (qwen3-4b-instruct), Swahili held-out (eval words *not* in the seed):

| exemplars | accuracy |
|---|---|
| none (zero-shot) | 33% |
| same-family (Zulu, Bantu) | 17% |
| **same-language (Swahili seed)** | **67%** |

Same-language exemplars roughly double accuracy; cross-lingual or same-family exemplars
*regress* the model (it copies or over-truncates). So the generator uses a language's own
seed or nothing — it never borrows another language's exemplars.

## Adding a language

Drop `<iso>.tsv` here (or in a directory pointed to by `ULEMMA_SEEDS`). 6–12 pairs that
cover the language's main inflection patterns are enough; use different words from whatever
you expect to lemmatize. It is picked up at runtime — no code change. `ULEMMA_LLM_FEWSHOT`
caps how many are shown (default 8; 0 disables few-shot entirely).
