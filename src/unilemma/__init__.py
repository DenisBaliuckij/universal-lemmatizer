"""Universal lemmatizer.

Pipeline (see the mother-of-lemmatizers design): text -> language detection ->
apply an existing lemmatizer, or generate one if absent -> lemmas. Detection and
generation each come in an interpretable and a neural variant. Grammar rules,
ontologies and prompts are pulled in dynamically from the lingua-rules, ontologies
and linguist-prompts repositories at runtime.
"""
__version__ = "0.1.0"
