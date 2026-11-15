"""Command line: `unilemma "text" [--lid auto|interpretable|neural] [--generate template|neural]
[--hint CODE] [--json]`."""
from __future__ import annotations

import argparse
import json
import sys

from .config import Config
from .pipeline import UniversalLemmatizer


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="unilemma", description="Universal lemmatizer")
    ap.add_argument("text", nargs="?", help="text to lemmatize (or read from stdin)")
    ap.add_argument("--lid", choices=["auto", "interpretable", "neural"], default="auto")
    ap.add_argument("--generate", choices=["template", "neural"], default="template")
    ap.add_argument("--hint", default=None, help="force a language (code or ISO 639-3)")
    ap.add_argument("--json", action="store_true", help="print the full JSON contract")
    args = ap.parse_args(argv)

    text = args.text if args.text is not None else sys.stdin.read()
    if not text.strip():
        ap.error("no input text")

    ul = UniversalLemmatizer(Config(), lid=args.lid, generation=args.generate)
    res = ul.lemmatize(text, hint_language=args.hint)

    if args.json:
        print(json.dumps(res.to_dict(), ensure_ascii=False, indent=2))
    else:
        for seg in res.segments:
            L = seg.language
            print(f"[{L.iso639_3 or '?'} · {L.status} · {L.method} "
                  f"· tier {seg.tier}] {seg.grammar.id if seg.grammar else '—'}")
            for t in seg.tokens:
                print(f"  {t.form:<18} -> {t.lemma:<18} ({t.origin}"
                      f"{', ' + t.features if t.features else ''})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
