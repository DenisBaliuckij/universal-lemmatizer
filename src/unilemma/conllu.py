"""CoNLL-U output — lemmatizer results in the format dependency parsers read.

Ten tab-separated columns per token: ID FORM LEMMA UPOS XPOS FEATS HEAD DEPREL DEPS MISC.
The lemmatizer fills LEMMA, UPOS and FEATS (UD v2); HEAD/DEPREL/DEPS stay "_" for a parser
to fill. FEATS holds only what every reading of the chosen lemma agrees on; the full set of
readings (needed to disambiguate in context) goes to MISC:

    MISC = Origin=curated|LR=case:accusative,number:plural|Analyses=книга/NOUN/Case:Acc,Number:Plur;...

``LR`` is the lingua-rules feature string (lossless, incl. pairs with no UD equivalent).
In ``Analyses`` readings are ';'-separated, each ``lemma/UPOS/Feat:Val,Feat:Val`` ("_" for
an empty field). ':' and ',' stand in for '=' and '|', which MISC reserves.
"""
from __future__ import annotations

from .contract import LemmatizeResult, TokenLemma

COLUMNS = ("ID", "FORM", "LEMMA", "UPOS", "XPOS", "FEATS", "HEAD", "DEPREL", "DEPS", "MISC")


def _clean(s: str | None) -> str:
    """No tabs/newlines/spaces inside a CoNLL-U field (spaces only allowed in FORM/LEMMA)."""
    return (s or "").replace("\t", " ").replace("\n", " ").strip()


def _enc(s: str | None) -> str:
    if not s:
        return "_"
    return _clean(s).replace(" ", "_").replace("=", ":").replace("|", ",")


def misc(t: TokenLemma, with_analyses: bool = True) -> str:
    parts = [f"Origin={t.origin}"]
    if t.features:
        parts.append(f"LR={_enc(t.features)}")
    if with_analyses and len(t.analyses) > 1:
        rd = ";".join(f"{_enc(a.lemma)}/{a.upos or '_'}/{_enc(a.feats)}" for a in t.analyses)
        parts.append(f"Analyses={rd}")
    return "|".join(parts)


def token_line(i: int, t: TokenLemma, with_analyses: bool = True) -> str:
    return "\t".join([str(i), _clean(t.form) or "_", _clean(t.lemma) or "_", t.pos or "_", "_",
                      t.feats or "_", "_", "_", "_", misc(t, with_analyses)])


def render(res: LemmatizeResult, *, with_analyses: bool = True) -> str:
    blocks = []
    for n, s in enumerate(res.segments, 1):
        L = s.language
        lines = [f"# sent_id = {n}"]
        if s.text:
            lines.append(f"# text = {_clean(s.text)}")
        lines.append(f"# lang = {L.iso639_3 or '?'}  tier = {s.tier}  method = {L.method}")
        lines += [token_line(i, t, with_analyses) for i, t in enumerate(s.tokens, 1)]
        blocks.append("\n".join(lines))
    return "\n\n".join(blocks) + ("\n" if blocks else "")


def parse_analyses(misc_field: str) -> list[dict]:
    """Inverse of the MISC 'Analyses' encoding, for downstream tools."""
    for part in (misc_field or "").split("|"):
        if part.startswith("Analyses="):
            out = []
            for rd in part[len("Analyses="):].split(";"):
                lemma, up, ft = (rd.split("/", 2) + ["_", "_"])[:3]
                feats = None if ft == "_" else ft.replace(":", "=").replace(",", "|")
                out.append({"lemma": lemma, "upos": None if up == "_" else up, "feats": feats})
            return out
    return []
