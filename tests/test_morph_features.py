"""Morphology in the output: UPOS, UD FEATS, all readings, CoNLL-U (for dependency parsers)."""
import pytest
import yaml

from unilemma import ud
from unilemma.config import Config
from unilemma.contract import (Analysis, GrammarRef, LanguageTag, LemmatizeResult,
                               SegmentResult, TokenLemma)
from unilemma.conllu import parse_analyses, render
from unilemma.generate.neural import NeuralGenerator
from unilemma.integration.lingua_rules import RuleRepo
from unilemma.integration.ontologies import OntologyRepo
from unilemma.integration.prompts import PromptRepo
from unilemma.lemmatizer.rulebased import RuleBasedLemmatizer
from unilemma.llm import LLMClient

# lingua-rules pairs that have no UD equivalent and are deliberately kept raw only
_NO_UD = {("case", v) for v in ("oblique", "direct", "subject", "object", "possessive_determiner",
                                "possessive_pronoun", "reflexive")} | \
         {("verb_form", "base"), ("declension", "strong"), ("declension", "weak"),
          ("declension", "mixed")}


# ---- ud mapping -------------------------------------------------------------
def test_to_ud_maps_case_number_and_category():
    feats, unmapped = ud.to_ud("case=accusative|number=plural", "nouns")
    assert ud.feats_str(feats) == "Case=Acc|Number=Plur" and unmapped == []
    assert ud.upos("nouns") == "NOUN" and ud.upos("articles") == "DET"
    assert ud.to_ud("", "articles")[0] == {"PronType": "Art"}


def test_to_ud_accepts_exception_separator_and_keeps_unmapped():
    feats, unmapped = ud.to_ud("case=oblique;number=singular", "nouns")
    assert feats == {"Number": "Sing"} and unmapped == ["case=oblique"]


def test_russian_past_and_prepositional():
    assert ud.feats_str(ud.to_ud("number=plural|verb_form=past")[0]) == \
        "Number=Plur|Tense=Past|VerbForm=Fin"
    assert ud.to_ud("case=prepositional")[0] == {"Case": "Loc"}


def test_feats_sorted_case_insensitively():
    assert ud.feats_str({"VerbForm": "Fin", "Number[psor]": "Plur", "Case": "Gen"}) == \
        "Case=Gen|Number[psor]=Plur|VerbForm=Fin"


def test_every_lingua_rules_value_is_mapped_or_known_unmapped():
    rules = Config().rules_dir
    if not rules.is_dir():
        pytest.skip("lingua-rules checkout not found")
    missing = set()
    for fy in rules.glob("*/features.yaml"):
        dims = (yaml.safe_load(fy.read_text(encoding="utf-8")) or {}).get("dimensions") or {}
        for k, spec in dims.items():
            if k == "noun_class":             # class numbering is not universal (kept raw)
                continue
            for v in (spec or {}).get("values") or []:
                if (k, str(v)) not in _NO_UD and ud.VALUE_MAP.get(k, {}).get(str(v)) is None:
                    missing.add((k, str(v)))
    assert not missing, f"lingua-rules values without a UD mapping: {sorted(missing)}"


def test_validators_reject_garbage():
    assert ud.valid_upos("noun") == "NOUN" and ud.valid_upos("Substantive") is None
    assert ud.valid_feats("Case=Acc|bad pair|Number=Plur;x=y") == "Case=Acc|Number=Plur"
    assert ud.valid_feats("_") is None and ud.valid_feats(None) is None


def test_common_keeps_only_agreed_features():
    assert ud.common([{"Case": "Acc", "Number": "Plur"}, {"Case": "Nom", "Number": "Plur"}]) == \
        {"Number": "Plur"}


# ---- Tier A (real lingua-rules, Russian) -----------------------------------
@pytest.fixture(scope="module")
def ru():
    repo = RuleRepo(Config())
    if "ru" not in repo.languages():
        pytest.skip("lingua-rules Russian checkout not found")
    return RuleBasedLemmatizer(repo, "ru")


def test_unambiguous_form_gets_full_ud_features(ru):
    t = ru.analyze("мальчики")
    assert (t.lemma, t.pos, t.feats) == ("мальчик", "NOUN", "Case=Nom|Number=Plur")
    assert t.features == "case=nominative|number=plural"


def test_ambiguous_form_keeps_every_reading(ru):
    t = ru.analyze("книги")
    assert t.lemma == "книга" and t.pos == "NOUN"
    assert t.feats is None                     # gen.sg / nom.pl / acc.pl: nothing certain
    feats = {a.feats for a in t.analyses}
    assert {"Case=Gen|Number=Sing", "Case=Nom|Number=Plur", "Case=Acc|Number=Plur"} <= feats
    assert all(a.upos == "NOUN" and a.lemma == "книга" for a in t.analyses)


def test_shared_features_survive_ambiguity(ru):
    t = ru.analyze("интересные")               # nom.pl / acc.pl (inanimate)
    assert t.pos == "ADJ" and t.feats == "Number=Plur"
    assert len(t.analyses) >= 2


def test_verb_gets_upos_and_finite_past(ru):
    t = ru.analyze("читали")
    assert (t.lemma, t.pos) == ("читать", "VERB")
    assert t.feats == "Number=Plur|Tense=Past|VerbForm=Fin"


def test_base_form_reading_gets_category_from_lexicon(ru):
    t = ru.analyze("стол")
    assert t.lemma == "стол" and t.pos == "NOUN"


def test_lemma_choice_unchanged_by_morphology(ru):
    # the chosen lemma comes from the same ranking as before; readings only add information
    for w, lemma in [("книги", "книга"), ("мальчики", "мальчик"), ("читали", "читать")]:
        assert ru.analyze(w).lemma == lemma


# ---- CoNLL-U ----------------------------------------------------------------
def _result():
    toks = [TokenLemma(form="книги", lemma="книга", pos="NOUN", origin="curated",
                       analyses=[Analysis("книга", "NOUN", "Case=Acc|Number=Plur"),
                                 Analysis("книга", "NOUN", "Case=Gen|Number=Sing")]),
            TokenLemma(form="мальчики", lemma="мальчик", pos="NOUN", feats="Case=Nom|Number=Plur",
                       features="case=nominative|number=plural", origin="curated"),
            TokenLemma(form="xyz", lemma="xyz", origin="fallback")]
    seg = SegmentResult(span=[0, 20], language=LanguageTag(None, "rus", "known", 1.0, "hint"),
                        tier="A", grammar=GrammarRef("ru@curated", "curated"), tokens=toks,
                        text="мальчики книги xyz")
    return LemmatizeResult(segments=[seg])


def test_conllu_has_ten_columns_and_comments():
    out = render(_result())
    lines = out.strip().split("\n")
    assert lines[0] == "# sent_id = 1" and lines[1] == "# text = мальчики книги xyz"
    rows = [ln.split("\t") for ln in lines if not ln.startswith("#")]
    assert all(len(r) == 10 for r in rows)
    assert rows[0][:6] == ["1", "книги", "книга", "NOUN", "_", "_"]
    assert rows[1][5] == "Case=Nom|Number=Plur"
    assert rows[2][3] == "_" and rows[2][9] == "Origin=fallback"
    assert all(" " not in r[9] for r in rows)


def test_conllu_analyses_round_trip():
    row = render(_result()).split("\n")[3].split("\t")
    got = parse_analyses(row[9])
    assert got == [{"lemma": "книга", "upos": "NOUN", "feats": "Case=Acc|Number=Plur"},
                   {"lemma": "книга", "upos": "NOUN", "feats": "Case=Gen|Number=Sing"}]


# ---- neural tier (offline, fake backend) ----------------------------------------
def _gen(cfg):
    return NeuralGenerator(RuleRepo(cfg), PromptRepo(cfg), OntologyRepo(cfg), LLMClient(cfg), cfg)


def test_neural_morph_answer_is_validated(monkeypatch):
    cfg = Config(); cfg.llm_url = "http://fake"; cfg.llm_morph = True
    g = _gen(cfg)
    monkeypatch.setattr(g.llm, "complete_json", lambda s, u, **k: {
        "watoto": {"lemma": "mtoto", "upos": "noun", "feats": "Number=Plur|NounClass=Bantu2"},
        "wanacheza": {"lemma": "cheza", "upos": "Verbish", "feats": "tense: present"}})
    toks = g.lemmatize(["watoto", "wanacheza"], iso="swa", name=None)
    assert (toks[0].lemma, toks[0].pos, toks[0].feats) == ("mtoto", "NOUN", "NounClass=Bantu2|Number=Plur")
    assert (toks[1].lemma, toks[1].pos, toks[1].feats) == ("cheza", None, None)


def test_neural_lemma_only_answer_still_works(monkeypatch):
    cfg = Config(); cfg.llm_url = "http://fake"
    g = _gen(cfg)
    monkeypatch.setattr(g.llm, "complete_json", lambda s, u, **k: {"watoto": "mtoto"})
    t = g.lemmatize(["watoto"], iso="swa", name=None)[0]
    assert (t.lemma, t.pos, t.feats, t.analyses) == ("mtoto", None, None, [])


def test_morph_prompt_only_when_enabled():
    cfg = Config(); cfg.llm_url = "http://fake"
    s_off, u_off = _gen(cfg)._assemble(["x"], "swa", None, None)
    cfg.llm_morph = True
    s_on, u_on = _gen(cfg)._assemble(["x"], "swa", None, None)
    assert "upos" not in s_off + u_off and "upos" in s_on and "feats" in u_on


def test_guessed_word_gets_features_from_its_edit_script(ru):
    t = ru.analyze("обсуждали")                # not in the lexicon: suffix guesser
    assert t.origin == "guessed" and t.lemma == "обсуждать"
    assert t.pos == "VERB" and t.feats == "Number=Plur|Tense=Past|VerbForm=Fin"


def test_guessed_ambiguous_word_lists_readings(ru):
    t = ru.analyze("законы")
    assert t.origin == "guessed" and t.lemma == "закон" and t.feats == "Number=Plur"
    assert {"Case=Nom|Number=Plur", "Case=Acc|Number=Plur"} <= {a.feats for a in t.analyses}


def test_unknown_word_is_never_guessed_as_closed_class(ru, monkeypatch):
    from unilemma.lemmatizer.rulebased import _Analysis
    monkeypatch.setattr(ru, "_guess", lambda w: _Analysis("фыва", "pronouns", "", "guessed", 0.6))
    t = ru.analyze("фывами")
    assert t.lemma == "фыва" and t.origin == "guessed"
    assert t.pos is None and t.feats is None and t.analyses == []
