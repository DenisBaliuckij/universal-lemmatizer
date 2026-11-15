"""Tier A against the real lingua-rules engine (requires the lingua-rules checkout)."""
import pytest

from unilemma.config import Config
from unilemma.integration.lingua_rules import RuleRepo
from unilemma.lemmatizer.rulebased import RuleBasedLemmatizer


@pytest.fixture(scope="module")
def en_lemmatizer():
    repo = RuleRepo(Config())
    if "en" not in repo.languages():
        pytest.skip("lingua-rules English checkout not found")
    return RuleBasedLemmatizer(repo, "en")


@pytest.mark.parametrize("surface,lemma", [
    ("children", "child"),   # irregular (exceptions.tsv)
    ("mice", "mouse"),       # irregular
    ("knives", "knife"),     # lexicon class, generated into the reverse index
    ("cats", "cat"),         # regular OOV -> guesser
    ("boxes", "box"),        # sibilant plural
    ("walking", "walk"),     # verb participle -> guesser
    ("studies", "study"),    # consonant+y -> ies
    ("cat", "cat"),          # already a base form
])
def test_english_lemmas(en_lemmatizer, surface, lemma):
    assert en_lemmatizer.analyze(surface).lemma == lemma


def test_irregular_is_curated_regular_is_guessed(en_lemmatizer):
    assert en_lemmatizer.analyze("children").origin == "curated"
    assert en_lemmatizer.analyze("cats").origin == "guessed"


def test_unknown_word_falls_back_to_itself(en_lemmatizer):
    tok = en_lemmatizer.analyze("qwxz")
    assert tok.lemma == "qwxz" and tok.origin == "fallback"
