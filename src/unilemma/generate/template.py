"""Interpretable generation — adapt a template lemmatizer (design Tier B/C,
"адаптация шаблонного лемматизатора").

A language with no rules of its own borrows the grammar of a donor language that has
them (typically a relative, same script). We clone the donor's lingua-rules directory
into the generated-grammar tree under the target code, rewrite lang.yaml for the target,
and optionally substitute affixes supplied as overrides. The result is an ordinary
lingua-rules grammar with status=provisional, lemmatized by the same Tier-A engine — so
the whole thing stays inspectable and editable by a linguist.
"""
from __future__ import annotations

import shutil
from pathlib import Path

import yaml

from ..contract import GrammarRef
from ..integration.lingua_rules import RuleRepo


class TemplateAdapter:
    def __init__(self, repo: RuleRepo, cfg) -> None:
        self.repo = repo
        self.cfg = cfg
        self.out_root: Path = Path(cfg.generated_path)

    def adapt(self, *, target_code: str, target_iso: str | None, donor_code: str,
              target_name: str | None = None, affix_overrides: dict[str, str] | None = None,
              dir_name: str | None = None) -> GrammarRef:
        """Clone the donor grammar into <generated>/<dir_name or target_code>."""
        donor = self.repo.languages().get(donor_code)
        if not donor:
            raise ValueError(f"donor language {donor_code!r} not found in lingua-rules")
        dest = self.out_root / (dir_name or target_code)
        ref = GrammarRef(id=f"{target_code}@template:{donor_code}", status="provisional",
                         sources=[f"lingua-rules:{donor_code}", "template-adaptation"])
        # idempotent: the same adaptation already on disk is reused untouched, so its index
        # cache (keyed by file mtimes) stays valid instead of a cold rebuild on every request
        meta_file = dest / "lang.yaml"
        if dest.is_dir() and not affix_overrides and meta_file.is_file():
            try:
                meta = yaml.safe_load(meta_file.read_text(encoding="utf-8")) or {}
            except (OSError, yaml.YAMLError):
                meta = {}
            if meta.get("donor") == donor_code and meta.get("iso639_3") == target_iso \
                    and meta.get("name") == (target_name or target_code):
                return ref
        if dest.exists():
            shutil.rmtree(dest)
        shutil.copytree(donor.dir, dest)

        # rewrite identity
        (dest / "lang.yaml").write_text(yaml.safe_dump({
            "name": target_name or target_code,
            "iso639_3": target_iso,
            "categories": list(donor.categories),
            "donor": donor_code,                 # provenance: which grammar this was cloned from
        }, allow_unicode=True, sort_keys=False), encoding="utf-8")

        # optional affix substitution in the regular-rule data (literal, transparent)
        if affix_overrides:
            for p in dest.rglob("*.tsv"):
                text = p.read_text(encoding="utf-8")
                for old, new in affix_overrides.items():
                    text = text.replace(old, new)
                p.write_text(text, encoding="utf-8")

        return ref

    def is_unchanged_copy(self, folder: str, donor_code: str) -> bool:
        """True while <generated>/<folder> is still byte-identical to the donor grammar
        (lang.yaml aside): its lemmatizer is then exactly the donor's and can be reused.
        False once anyone edits it (or affixes were overridden)."""
        donor = self.repo.languages().get(donor_code)
        dest = self.out_root / folder
        if not donor or not dest.is_dir():
            return False

        def files(root: Path) -> dict[str, Path]:
            return {str(p.relative_to(root)): p for p in root.rglob("*")
                    if p.is_file() and p.name != "lang.yaml"}
        a, b = files(donor.dir), files(dest)
        if a.keys() != b.keys():
            return False
        return all(a[k].stat().st_size == b[k].stat().st_size and a[k].read_bytes() == b[k].read_bytes()
                   for k in a)

    def repo_for_generated(self) -> RuleRepo:
        """A RuleRepo bound to the generated-grammar tree (same engine, different rules_dir)."""
        return RuleRepo(self.cfg, rules_dir=self.out_root)
