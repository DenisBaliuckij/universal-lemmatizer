"""Command line for the universal lemmatizer.

Examples::

    unilemma "The children play with boxes."
    unilemma --file article.txt --format tsv --out lemmas.tsv
    cat corpus.txt | unilemma --format lemmas --hint rus
    unilemma "Los gatos duermen." --format json --lid neural

Formats:  text (default, human-readable)  ·  tsv (form<TAB>lemma per line) ·
          lemmas (whitespace-joined lemmas) · conll/conllu (CoNLL-U: UPOS, UD FEATS,
          all readings in MISC; HEAD/DEPREL left for a parser) · json (full contract).
"""
from __future__ import annotations

import argparse
import json
import sys

from .config import Config
from .pipeline import UniversalLemmatizer


def _read_input(args, ap) -> str:
    if args.text is not None:
        return args.text
    if args.file:
        try:
            return open(args.file, encoding="utf-8", errors="replace").read()
        except OSError as e:  # noqa: BLE001
            ap.error(f"cannot read --file {args.file}: {e}")
    # stdin, only if it is not an interactive terminal
    if not sys.stdin.isatty():
        try:
            data = sys.stdin.read()
        except Exception:  # noqa: BLE001
            data = ""
        if data.strip():
            return data
    ap.error("no input text (pass TEXT, --file PATH, or pipe via stdin)")


def _render(res, fmt: str) -> str:
    if fmt == "json":
        return json.dumps(res.to_dict(), ensure_ascii=False, indent=2)
    if fmt == "lemmas":
        return " ".join(res.lemmas())
    if fmt == "tsv":
        return "\n".join(f"{t.form}\t{t.lemma}" for s in res.segments for t in s.tokens)
    if fmt in ("conll", "conllu"):
        from .conllu import render
        return render(res).rstrip("\n")
    # text (default)
    out = []
    for s in res.segments:
        L = s.language
        out.append(f"[{L.iso639_3 or '?'} · {L.status} · {L.method} · tier {s.tier}] "
                   f"{s.grammar.id if s.grammar else '—'}")
        for t in s.tokens:
            morph = " ".join(x for x in (t.pos, t.feats) if x)
            alts = f", {len(t.analyses)} readings" if len(t.analyses) > 1 else ""
            out.append(f"  {t.form:<18} -> {t.lemma:<18} ({t.origin}"
                       f"{', ' + morph if morph else ''}{alts})")
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="unilemma", description="Universal lemmatizer: "
                                 "detect the language, then apply or generate a lemmatizer.")
    ap.add_argument("text", nargs="?", help="text to lemmatize (or use --file / stdin)")
    ap.add_argument("-f", "--file", default=None, help="read input text from a file")
    ap.add_argument("-o", "--out", default=None, help="write output to a file (default: stdout)")
    ap.add_argument("--format", choices=["text", "tsv", "lemmas", "conll", "conllu", "json"],
                    default="text", help="output format (default: text)")
    ap.add_argument("--lid", choices=["auto", "glotlid", "interpretable", "neural"], default="auto",
                    help="language detection: auto (GlotLID -> LLM -> interpretable), glotlid "
                         "(needs ULEMMA_GLOTLID), interpretable or neural")
    ap.add_argument("--generate", choices=["template", "neural"], default="template",
                    help="how to build a lemmatizer for a rule-less language")
    ap.add_argument("--hint", default=None, help="force a language (code or ISO 639-3)")
    ap.add_argument("--json", action="store_true", help=argparse.SUPPRESS)  # back-compat alias
    args = ap.parse_args(argv)

    fmt = "json" if args.json else args.format
    text = _read_input(args, ap)
    if not text.strip():
        ap.error("input is empty")

    ul = UniversalLemmatizer(Config(), lid=args.lid, generation=args.generate)
    res = ul.lemmatize(text, hint_language=args.hint)
    rendered = _render(res, fmt)

    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(rendered + "\n")
    else:
        print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
