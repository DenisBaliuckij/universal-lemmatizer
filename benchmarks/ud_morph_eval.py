"""Evaluate Tier A morphology (UPOS, UD FEATS, readings) on real UD treebank text.

For every lingua-rules language with a UD treebank (one treebank each, test split preferred,
same selection as the lemma evaluation), each token whose gold UPOS maps to a category the
language's lemmatizer covers is analysed with THAT lemmatizer selected explicitly, and
compared with the gold annotation:

  lemma_acc     lemma correct (case-insensitive) — must equal the lemma-only evaluation
  upos_acc      predicted UPOS == gold (PROPN counts as NOUN, AUX as VERB: lingua-rules has
                no separate categories for them)
  upos_cov      share of tokens that got any UPOS
  feat_prec     of the FEATS pairs we output (the certain part), share equal to gold — only
                pairs whose feature the treebank annotates for that token are counted
  feat_cov      share of tokens with at least one FEATS pair
  read_hit      among tokens with >=1 reading carrying features: some reading agrees with
                gold on every feature gold annotates (= a parser could pick the right one)
  ambig         mean number of readings per analysed token

usage: ud_morph_eval.py OUT.tsv UD_CACHE_DIR [MAX_TOKENS_PER_LANG]
needs tools/harvest_seeds_from_ud.py on sys.path (for the treebank list / fetching)
"""
import sys
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
from harvest_seeds_from_ud import FLAGS, fetch_conllu, http_get, list_ud_repos, parse_flags  # noqa: E402

from unilemma import ud  # noqa: E402
from unilemma.config import Config  # noqa: E402
from unilemma.pipeline import UniversalLemmatizer  # noqa: E402

UPOS2CAT = {"NOUN": "nouns", "PROPN": "nouns", "VERB": "verbs", "AUX": "verbs",
            "ADJ": "adjectives", "PRON": "pronouns", "DET": "articles"}
COARSE = {"PROPN": "NOUN", "AUX": "VERB"}
ISO1 = {"en": "eng", "de": "deu", "fr": "fra", "ru": "rus", "fi": "fin", "it": "ita", "es": "spa",
        "pl": "pol", "pt": "por", "tr": "tur", "sw": "swa", "id": "ind", "ku": "kmr"}


def agrees(pred: dict, gold: dict) -> tuple[int, int]:
    """(matching pairs, comparable pairs): a pair is comparable when gold annotates the feature."""
    comp = [k for k in pred if k in gold]
    return sum(pred[k] == gold[k] for k in comp), len(comp)


def main() -> None:
    out_path, cache = sys.argv[1], Path(sys.argv[2])
    maxtok = int(sys.argv[3]) if len(sys.argv) > 3 else 3000
    only = set(sys.argv[4].split(",")) if len(sys.argv) > 4 else None
    ul = UniversalLemmatizer(Config(), lid="interpretable")
    iso2code: dict[str, str] = {}
    for li in ul.available_lemmatizers():
        for iso in {li.iso639_3, ISO1.get(li.code)}:
            if iso and "_" not in li.code:
                iso2code.setdefault(iso, li.code)
    flags = parse_flags(http_get(FLAGS).decode("utf-8"))
    name2 = {n.replace(" ", "_"): v for n, v in flags.items()}
    seen, picked = set(), []
    for repo in list_ud_repos():
        lang, _, tb = repo[3:].partition("-")
        if lang not in name2:
            continue
        lcode, iso3 = name2[lang]
        code = iso2code.get(iso3)
        if code and code not in seen and (only is None or code in only):
            seen.add(code); picked.append((code, iso3, repo, lcode, tb.lower()))
    print(f"languages: {len(picked)}", flush=True)

    cols = ["code", "iso", "treebank", "tokens", "lemma_acc", "upos_acc", "upos_cov", "feat_pairs",
            "feat_prec", "feat_cov", "read_tokens", "read_hit", "ambig", "wrong_feat_sample"]
    out = open(out_path, "w", encoding="utf-8")
    out.write("\t".join(cols) + "\n")
    tot = Counter()
    for code, iso3, repo, lcode, tb in picked:
        t0 = time.time()
        text = fetch_conllu(repo, lcode, tb, cache)
        if not text:
            continue
        cats = set(ul.repo.languages()[code].categories)
        lem = ul._tier_a_for(code)
        c = Counter(); wrong: Counter = Counter()
        for line in text.splitlines():
            if c["n"] >= maxtok:
                break
            if not line or line[0] == "#":
                continue
            f = line.split("\t")
            if len(f) < 6 or "-" in f[0] or "." in f[0]:
                continue
            form, gold_lemma, gold_upos, gold_feats = f[1], f[2], f[3], ud.feats_dict(f[5])
            if UPOS2CAT.get(gold_upos) not in cats or gold_lemma in ("_", "") or not form.strip():
                continue
            t = lem.analyze(form)
            c["n"] += 1
            c["lemma"] += t.lemma.casefold() == gold_lemma.casefold()
            if t.pos:
                c["upos_cov"] += 1
                c["upos"] += t.pos == COARSE.get(gold_upos, gold_upos)
            pred = ud.feats_dict(t.feats)
            if pred:
                c["feat_cov"] += 1
                ok, comp = agrees(pred, gold_feats)
                c["fp_ok"] += ok; c["fp_n"] += comp
                for k in pred:
                    if k in gold_feats and pred[k] != gold_feats[k]:
                        wrong[f"{k}={pred[k]}≠{gold_feats[k]}"] += 1
            readings = [ud.feats_dict(a.feats) for a in t.analyses if a.feats]
            if readings:
                c["rd_n"] += 1
                c["rd_hit"] += any(agrees(r, gold_feats)[0] == agrees(r, gold_feats)[1] for r in readings)
            c["ambig"] += max(1, len(t.analyses))
        n = c["n"]
        if not n:
            continue
        tot.update(c)
        r = lambda a, b: f"{a / b:.3f}" if b else ""  # noqa: E731
        row = [code, iso3, repo, str(n), r(c["lemma"], n), r(c["upos"], c["upos_cov"]),
               r(c["upos_cov"], n), str(c["fp_n"]), r(c["fp_ok"], c["fp_n"]), r(c["feat_cov"], n),
               str(c["rd_n"]), r(c["rd_hit"], c["rd_n"]), f"{c['ambig'] / n:.2f}",
               " ".join(f"{k}×{v}" for k, v in wrong.most_common(3))]
        out.write("\t".join(row) + "\n"); out.flush()
        print(f"{code:8} {repo:34} n={n:5} lemma={row[4]} upos={row[5]}(cov {row[6]}) "
              f"feat_prec={row[8]}(cov {row[9]}) read_hit={row[11]} {time.time() - t0:.0f}s", flush=True)
    r = lambda a, b: f"{a / b:.3f}" if b else "-"  # noqa: E731
    print(f"ALL tokens={tot['n']} lemma={r(tot['lemma'], tot['n'])} upos={r(tot['upos'], tot['upos_cov'])} "
          f"upos_cov={r(tot['upos_cov'], tot['n'])} feat_prec={r(tot['fp_ok'], tot['fp_n'])} "
          f"feat_cov={r(tot['feat_cov'], tot['n'])} read_hit={r(tot['rd_hit'], tot['rd_n'])}", flush=True)


if __name__ == "__main__":
    main()
