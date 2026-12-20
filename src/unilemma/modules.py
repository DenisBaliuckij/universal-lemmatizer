"""Naming convention of the standalone per-language modules in lemmatizers/.

    lemmatizers/<ISO 639-3>.py              one module per language        (rus.py, deu.py, tam.py)
    lemmatizers/<ISO 639-3>_<variant>.py    dialect / historical stage     (fra_acadian.py, ita_hist.py)

lingua-rules names a few big languages by ISO 639-1 directories (ru, de, en ...); the module
is still named by ISO 639-3. Macrolanguage codes (swa, ara, fas, zho ...) are not module
names: look them up with lemmatizers/find.py, which maps them to their member language.
"""
from __future__ import annotations


def module_name(code: str, iso639_3: str | None, base_iso639_3: str | None = None) -> str:
    """File stem for a lingua-rules language `code` (or a seed language, code == iso)."""
    if "_" in code:                                   # dialect / historical stage of a base language
        base, variant = code.split("_", 1)
        return f"{base_iso639_3 or base}_{variant}"
    return iso639_3 or code


def module_name_for(repo, code: str) -> str:
    langs = repo.languages()
    li = langs.get(code)
    base = langs.get(code.split("_", 1)[0]) if "_" in code else None
    return module_name(code, li.iso639_3 if li else None, base.iso639_3 if base else None)


def generated_name(target: str | None, donor: str) -> str:
    """Folder / module stem of a grammar adapted on the fly for a language with no lemmatizer
    of its own: "<target>_from_<donor>" (one per donor, so they never overwrite each other)."""
    import re
    clean = lambda x: re.sub(r"[^a-z0-9_]", "_", (x or "gen").lower())[:30]  # noqa: E731
    return f"{clean(target)}_from_{clean(donor)}"
