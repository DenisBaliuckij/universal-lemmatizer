"""Universal Dependencies (UD v2) view of lingua-rules morphology.

lingua-rules names its categories and feature dimensions in plain words
(``nouns``; ``case=accusative|number=plural``). Parsers and treebanks speak UD
(``NOUN``; ``Case=Acc|Number=Plur``). This module converts between the two so that
lemmatizer output can be fed to a dependency parser as pre-tagged CoNLL-U.

The tables cover every category and every dimension value found across all lingua-rules
languages (19 dimensions, 5 categories as of lingua-rules aed5313). A pair with no UD
equivalent (e.g. ``case=oblique``, ``noun_class=class_3`` — class numbering is not Bantu in
every language that uses it) is *not* forced into FEATS; it is returned as "unmapped" and
kept, losslessly, in the raw lingua-rules string.
"""
from __future__ import annotations

import re

# lingua-rules category -> UPOS (plus features the category itself implies)
CATEGORY_UPOS: dict[str, tuple[str, dict[str, str]]] = {
    "nouns": ("NOUN", {}),
    "verbs": ("VERB", {}),
    "adjectives": ("ADJ", {}),
    "pronouns": ("PRON", {}),
    "articles": ("DET", {"PronType": "Art"}),
}

# (dimension, value) -> UD features it maps to (one lingua-rules pair may set several)
_N = {"singular": "Sing", "plural": "Plur", "dual": "Dual"}
_P = {"first": "1", "second": "2", "third": "3"}
VALUE_MAP: dict[str, dict[str, dict[str, str]]] = {
    "number": {v: {"Number": u} for v, u in _N.items()},
    "person": {v: {"Person": u} for v, u in _P.items()},
    "possessor_number": {v: {"Number[psor]": u} for v, u in _N.items() if v != "dual"},
    "possessor_person": {v: {"Person[psor]": u} for v, u in _P.items()},
    "tense": {
        "present": {"Tense": "Pres"}, "past": {"Tense": "Past"}, "future": {"Tense": "Fut"},
        "preterite": {"Tense": "Past"}, "imperfect": {"Tense": "Imp"},
        "pluperfect": {"Tense": "Pqp"}, "perfect": {"Aspect": "Perf"},
        "aorist": {"Tense": "Past", "Aspect": "Perf"},
        "future_perfect": {"Tense": "Fut", "Aspect": "Perf"},
        "conditional_tense": {"Mood": "Cnd"},
    },
    "mood": {
        "indicative": {"Mood": "Ind"}, "imperative": {"Mood": "Imp"},
        "subjunctive": {"Mood": "Sub"}, "conditional": {"Mood": "Cnd"},
        "optative": {"Mood": "Opt"}, "potential": {"Mood": "Pot"},
    },
    "case": {
        "nominative": "Nom", "genitive": "Gen", "accusative": "Acc", "dative": "Dat",
        "locative": "Loc", "ablative": "Abl", "instrumental": "Ins", "ergative": "Erg",
        "vocative": "Voc", "comitative": "Com", "allative": "All", "absolutive": "Abs",
        "elative": "Ela", "translative": "Tra", "partitive": "Par", "essive": "Ess",
        "illative": "Ill", "adessive": "Ade", "abessive": "Abe", "inessive": "Ine",
        "prepositional": "Loc",          # UD Russian/Slavic: the prepositional case is Loc
    },
    "aspect": {"perfective": {"Aspect": "Perf"}, "imperfective": {"Aspect": "Imp"},
               "progressive": {"Aspect": "Prog"}, "habitual": {"Aspect": "Hab"}},
    "gender": {"masculine": {"Gender": "Masc"}, "feminine": {"Gender": "Fem"},
               "neuter": {"Gender": "Neut"}, "common": {"Gender": "Com"}},
    "verb_form": {
        "infinitive": {"VerbForm": "Inf"}, "participle": {"VerbForm": "Part"},
        "past_participle": {"VerbForm": "Part", "Tense": "Past"},
        "present_participle": {"VerbForm": "Part", "Tense": "Pres"},
        "converb": {"VerbForm": "Conv"}, "verbal_noun": {"VerbForm": "Vnoun"},
        "gerund": {"VerbForm": "Ger"},
        # a few languages put finite slots on verb_form (Russian past, etc.)
        "past": {"VerbForm": "Fin", "Tense": "Past"},
        "present": {"VerbForm": "Fin", "Tense": "Pres"},
        "future": {"VerbForm": "Fin", "Tense": "Fut"},
        "imperative": {"VerbForm": "Fin", "Mood": "Imp"},
        "present_3sg": {"VerbForm": "Fin", "Tense": "Pres", "Person": "3", "Number": "Sing"},
    },
    "polarity": {"negative": {"Polarity": "Neg"}, "affirmative": {"Polarity": "Pos"}},
    "voice": {"active": {"Voice": "Act"}, "passive": {"Voice": "Pass"},
              "middle": {"Voice": "Mid"}, "reflexive": {"Reflex": "Yes"}},
    "definiteness": {"definite": {"Definite": "Def"}, "indefinite": {"Definite": "Ind"},
                     "construct": {"Definite": "Cons"}},
    "animacy": {"animate": {"Animacy": "Anim"}, "inanimate": {"Animacy": "Inan"}},
    "evidentiality": {"direct": {"Evident": "Fh"}, "indirect": {"Evident": "Nfh"}},
    "formality": {"formal": {"Polite": "Form"}, "informal": {"Polite": "Infm"}},
    "degree": {"comparative": {"Degree": "Cmp"}, "positive": {"Degree": "Pos"},
               "superlative": {"Degree": "Sup"}, "elative_degree": {"Degree": "Abs"}},
}
VALUE_MAP["case"] = {v: {"Case": u} for v, u in VALUE_MAP["case"].items()}  # type: ignore[union-attr]

UPOS = frozenset("ADJ ADP ADV AUX CCONJ DET INTJ NOUN NUM PART PRON PROPN PUNCT SCONJ SYM VERB X".split())
_UD_PAIR = re.compile(r"^[A-Z][A-Za-z0-9]*(\[[a-z0-9]+\])?=[A-Z0-9][A-Za-z0-9]*(,[A-Z0-9][A-Za-z0-9]*)*$")


def parse_raw(raw: str | None) -> list[tuple[str, str]]:
    """'case=accusative|number=plural' (or ';'-separated, as in exceptions.tsv) -> pairs."""
    if not raw:
        return []
    out = []
    for part in re.split(r"[|;]", raw):
        if "=" in part:
            k, v = part.split("=", 1)
            if k.strip() and v.strip():
                out.append((k.strip(), v.strip()))
    return out


def normalize_raw(raw: str | None) -> str:
    """Canonical raw string: '|'-separated, sorted by dimension (exceptions use ';')."""
    return "|".join(f"{k}={v}" for k, v in sorted(parse_raw(raw)))


def to_ud(raw: str | None, category: str | None = None) -> tuple[dict[str, str], list[str]]:
    """Raw lingua-rules features (+ category) -> (UD feature dict, unmapped raw pairs)."""
    feats: dict[str, str] = {}
    unmapped: list[str] = []
    if category in CATEGORY_UPOS:
        feats.update(CATEGORY_UPOS[category][1])
    for k, v in parse_raw(raw):
        ud = VALUE_MAP.get(k, {}).get(v)
        if ud is None:
            unmapped.append(f"{k}={v}")
            continue
        for uk, uv in ud.items():
            feats.setdefault(uk, uv)        # first writer wins (e.g. tense vs verb_form)
    return feats, unmapped


def upos(category: str | None) -> str | None:
    return CATEGORY_UPOS[category][0] if category in CATEGORY_UPOS else None


def feats_str(feats: dict[str, str]) -> str | None:
    """UD FEATS column: 'Name=Value' pairs sorted case-insensitively by name, '|'-joined."""
    if not feats:
        return None
    return "|".join(f"{k}={feats[k]}" for k in sorted(feats, key=str.lower))


def feats_dict(s: str | None) -> dict[str, str]:
    if not s or s == "_":
        return {}
    return dict(p.split("=", 1) for p in s.split("|") if "=" in p)


def valid_feats(s: str | None) -> str | None:
    """Keep only well-formed UD 'Name=Value' pairs (for untrusted, e.g. LLM, output)."""
    if not s or not isinstance(s, str):
        return None
    good = {}
    for p in s.replace(";", "|").split("|"):
        p = p.strip()
        if _UD_PAIR.match(p):
            k, v = p.split("=", 1)
            good.setdefault(k, v)
    return feats_str(good)


def valid_upos(s: object) -> str | None:
    return s.upper() if isinstance(s, str) and s.upper() in UPOS else None


def common(dicts: list[dict[str, str]]) -> dict[str, str]:
    """Features every reading agrees on — the part of the analysis that is certain."""
    if not dicts:
        return {}
    out = dict(dicts[0])
    for d in dicts[1:]:
        out = {k: v for k, v in out.items() if d.get(k) == v}
    return out
