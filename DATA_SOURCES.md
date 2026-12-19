# Data sources and attribution

The code in this repository was written for the project. Some bundled data files are
**derived from third-party open datasets** and stay under those datasets' licences.
Please cite the sources when you reuse them.

| Files | Derived from | Licence of the source |
|---|---|---|
| `src/unilemma/seeds/*.tsv` (form → lemma seed pairs), `benchmarks/gold/*.tsv` (held-out gold) | [UniMorph](https://unimorph.github.io/) | CC BY-SA 3.0 (per language; see each UniMorph repository) |
| same | [Universal Dependencies](https://universaldependencies.org/) treebanks | varies per treebank (mostly CC BY-SA 4.0; a few are CC BY-NC-SA). See each treebank's `LICENSE.txt` |
| same | [kaikki.org](https://kaikki.org/) / Wiktextract extraction of Wiktionary | CC BY-SA 4.0 / GFDL (Wiktionary) |
| a few hand-made seed files (swa, tgl, ind, zul, xho, zsm, ceb, hau, mlg, som, grn) | grammars and dictionaries checked on the web while authoring | short word lists for research use |

Not bundled, read at run time from their own repositories:
[lingua-rules](https://github.com/DenisBaliuckij/lingua-rules) (grammar rules and lexicons),
[ontologies](https://github.com/DenisBaliuckij/ontologies) and
[linguist-prompts](https://github.com/DenisBaliuckij/linguist-prompts).
The language list in `coverage/` comes from [Glottolog](https://glottolog.org) (CC BY 4.0).
