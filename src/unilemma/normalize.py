"""Normalisation, script detection and segmentation (design sections 2, 9).

Prototype scope: Unicode NFC + zero-width stripping, dominant Unicode script by
code-point ranges, sentence split on terminal punctuation, whitespace/word-char
tokenisation. Space-less scripts (Thai, Chinese, Japanese) are a documented TODO.
"""
from __future__ import annotations

import re
import unicodedata

_ZERO_WIDTH = dict.fromkeys(map(ord, "​‌‍﻿"), None)

# Minimal Unicode-script ranges, enough to gate candidate languages (design 3.1).
_SCRIPT_RANGES = [
    ("Latin", [(0x41, 0x5A), (0x61, 0x7A), (0xC0, 0x24F)]),
    ("Cyrillic", [(0x400, 0x4FF), (0x500, 0x52F)]),
    ("Greek", [(0x370, 0x3FF)]),
    ("Arabic", [(0x600, 0x6FF)]),
    ("Hebrew", [(0x590, 0x5FF)]),
    ("Devanagari", [(0x900, 0x97F)]),
    ("Han", [(0x4E00, 0x9FFF)]),
    ("Hangul", [(0xAC00, 0xD7A3)]),
    ("Hiragana", [(0x3040, 0x309F)]),
    ("Katakana", [(0x30A0, 0x30FF)]),
    ("Georgian", [(0x10A0, 0x10FF)]),
    ("Armenian", [(0x530, 0x58F)]),
]

_SENT_SPLIT = re.compile(r"(?<=[.!?。！？])\s+")
_WORD = re.compile(r"\w+", re.UNICODE)


def normalise(text: str) -> str:
    """NFC + strip zero-width characters. Romanisation is intentionally *not* done
    here — it is only ever a scoring aid, never applied to output (design 2)."""
    return unicodedata.normalize("NFC", text).translate(_ZERO_WIDTH)


def _script_of_char(cp: int) -> str | None:
    for name, ranges in _SCRIPT_RANGES:
        for lo, hi in ranges:
            if lo <= cp <= hi:
                return name
    # any other script (Tamil, Bengali, Telugu, Thai, Ethiopic, Syriac, ...): the first word
    # of the Unicode character name is its script; without this they were all "Unknown"
    import unicodedata
    try:
        return unicodedata.name(chr(cp)).split()[0].title()
    except ValueError:
        return None


def script_shares(text: str) -> dict[str, float]:
    """Share of the text's letters per Unicode script."""
    counts: dict[str, int] = {}
    for ch in text:
        if ch.isalpha():
            s = _script_of_char(ord(ch))
            if s:
                counts[s] = counts.get(s, 0) + 1
    total = sum(counts.values())
    return {k: v / total for k, v in counts.items()} if total else {}


def dominant_script(text: str) -> str:
    """The most frequent Unicode script among the text's letters (ISO 15924-ish)."""
    counts: dict[str, int] = {}
    for ch in text:
        if ch.isalpha():
            s = _script_of_char(ord(ch))
            if s:
                counts[s] = counts.get(s, 0) + 1
    return max(counts, key=counts.get) if counts else "Unknown"


def segment_sentences(text: str) -> list[tuple[int, int, str]]:
    """Return (start, end, sentence_text) spans over the normalised text."""
    spans, pos = [], 0
    for piece in _SENT_SPLIT.split(text):
        if not piece:
            continue
        start = text.find(piece, pos)
        if start < 0:
            start = pos
        end = start + len(piece)
        spans.append((start, end, piece))
        pos = end
    return spans or ([(0, len(text), text)] if text else [])


def tokenize(text: str) -> list[str]:
    """Word-character tokens, lower-cased for matching; punctuation dropped."""
    return [m.group(0).lower() for m in _WORD.finditer(text)]
