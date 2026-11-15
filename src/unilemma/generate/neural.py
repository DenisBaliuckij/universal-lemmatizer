"""Neural generation — synthesise lemmas from all available artifacts (design Tier C,
"нейронный с использованием всех имеющихся артефактов").

Assembles a prompt from: the linguist-prompts lemmatizer-building template for the
language, the general (and any language-specific) ontology's morphology, and a donor
template grammar sample — then asks the LLM for each word's lemma. Pluggable: returns
None when no LLM is configured, so the pipeline falls back to template adaptation.
"""
from __future__ import annotations

import json

from ..contract import TokenLemma


class NeuralGenerator:
    def __init__(self, repo, prompts, ontos, llm, cfg) -> None:
        self.repo = repo
        self.prompts = prompts
        self.ontos = ontos
        self.llm = llm
        self.cfg = cfg

    @property
    def available(self) -> bool:
        return self.llm.available

    def _assemble(self, words, iso, name, donor_code):
        parts = [self.prompts.lemmatization_prompt(name) or self.prompts.generic_building_prompt()]
        morph = self.ontos.general_morphology()
        if morph:
            parts.append(f"\n\n# Linguistic ontology (morphology)\n{morph}")
        lo = self.ontos.language_ontology(iso)
        if lo:
            parts.append(f"\n\n# Language ontology meta\n{json.dumps(lo.get('meta', {}), ensure_ascii=False)}")
        if donor_code and donor_code in self.repo.languages():
            sample = [f"{lm}" for lm in list(self.repo.lemmas(donor_code))[:20]]
            parts.append(f"\n\n# Donor template grammar: {donor_code} (sample lemmas)\n{', '.join(sample)}")
        system = ("You are a computational morphologist building a lemmatizer. Use the ontology and "
                  "template evidence. Respond ONLY with a JSON object mapping each surface form to its "
                  "lemma (dictionary citation form).")
        user = ("".join(parts) +
                f"\n\n# Language\niso639_3={iso or 'unknown'} name={name or 'unknown'}"
                f"\n\n# Lemmatize these surface forms\n{json.dumps(words, ensure_ascii=False)}")
        return system, user

    def lemmatize(self, words: list[str], *, iso: str | None, name: str | None,
                  donor_code: str | None = None) -> list[TokenLemma] | None:
        if not self.llm.available:
            return None
        system, user = self._assemble(words, iso, name, donor_code)
        mapping = self.llm.complete_json(system, user)
        if not isinstance(mapping, dict):
            return None
        out = []
        for w in words:
            lemma = mapping.get(w) or mapping.get(w.lower())
            if isinstance(lemma, str) and lemma:
                out.append(TokenLemma(form=w, lemma=lemma, confidence=0.7, origin="generated",
                                      rule="neural"))
            else:
                out.append(TokenLemma(form=w, lemma=w.lower(), confidence=0.3, origin="fallback"))
        return out
