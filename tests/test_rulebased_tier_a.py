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


# --- multi-dimension paradigms + learned edit scripts (Russian) ----------------------

@pytest.fixture(scope="module")
def ru_lemmatizer():
    repo = RuleRepo(Config())
    if "ru" not in repo.languages():
        pytest.skip("lingua-rules Russian checkout not found")
    return RuleBasedLemmatizer(repo, "ru")


def test_slots_cover_three_dimension_paradigms():
    # Russian adjectives inflect for case x gender x number at once; the engine yields a
    # form only for that exact feature set, so slot discovery must find 3-dim slots.
    repo = RuleRepo(Config())
    if "ru" not in repo.languages():
        pytest.skip("lingua-rules Russian checkout not found")
    slots = repo.paradigm_slots("ru", "adjectives")
    as_sets = {frozenset(sl.split("|")) for sl in slots}
    assert frozenset({"case=genitive", "gender=masculine", "number=singular"}) in as_sets


def test_known_lemma_multidim_form_is_indexed(ru_lemmatizer):
    tok = ru_lemmatizer.analyze("нового")
    assert tok.lemma == "новый" and tok.origin == "curated"


def test_unseen_lemma_uses_learned_edit_script(ru_lemmatizer):
    # 'зелёный' is not in the lexicon; -ого -> -ый is learned from the language's own paradigms
    tok = ru_lemmatizer.analyze("зелёного")
    assert tok.lemma == "зелёный" and tok.origin == "guessed"


def test_index_generates_each_lemma_only_in_its_own_categories():
    """Found by the standalone export (2026-12-20): every lemma was pushed through every
    category's paradigm, so English nouns got verb/adjective forms ('angryed', 'admiter')."""
    from unilemma.config import Config
    from unilemma.integration.lingua_rules import RuleRepo
    from unilemma.lemmatizer.rulebased import RuleBasedLemmatizer
    repo = RuleRepo(Config())
    if "en" not in repo.languages():
        import pytest
        pytest.skip("lingua-rules checkout not found")
    idx = RuleBasedLemmatizer(repo, "en")._index
    cats_of = repo.lemma_categories("en")
    for form, analyses in idx.items():
        for a in analyses:
            if a.category:
                assert a.category in cats_of.get(a.lemma, (a.category,)), (form, a)
