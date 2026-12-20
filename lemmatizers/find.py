"""Find the lemmatizer module of a language in this folder.

Convention: <ISO 639-3>.py (rus.py, deu.py, tam.py); dialects / historical stages
<ISO 639-3>_<variant>.py (fra_acadian.py). This script also accepts ISO 639-1 codes (ru),
lingua-rules codes, macrolanguage codes (swa -> swh, ara -> arb ...) and language names.

    python find.py ru            -> rus.py  Russian ...
    python find.py Swahili
    python find.py swa
In Python:
    import find
    lem = find.load("ru")        # the module; lem.lemmatize("...")
"""
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

# ISO 639-3 macrolanguage -> member languages (most used first); subset of the SIL table
MACRO = {"ara": ["arb", "arz", "apc", "ary", "acm", "ajp", "aeb"], "aym": ["ayr"], "aze": ["azj", "azb"], "bal": ["bgp", "bcc", "bgn"], "bik": ["bcl"], "chm": ["mhr", "mrj"], "den": ["scs", "xsl"], "doi": ["dgo"], "est": ["ekk", "vro"], "fas": ["pes", "prs"], "ful": ["fuv", "fuc", "ffm"], "gba": ["gbp"], "gon": ["gno", "esg"], "grn": ["gug", "gui", "gun"], "hbs": ["hrv", "srp", "bos", "cnr"], "hmn": ["hnj", "mww"], "iku": ["ike", "ikt"], "ipk": ["esi", "esk"], "jrb": ["ajt"], "kau": ["knc", "kby"], "kln": ["niq", "pko"], "kok": ["gom", "knn"], "kon": ["kng", "kwy", "ldi"], "kpe": ["xpe", "gkp"], "kur": ["kmr", "ckb", "sdh"], "lah": ["pnb", "skr"], "lav": ["lvs", "ltg"], "luy": ["bxk", "lko"], "man": ["emk", "mnk"], "mlg": ["plt", "bhr", "tdx"], "mon": ["khk", "mvf"], "msa": ["zsm", "ind", "min"], "nep": ["npi"], "nor": ["nob", "nno"], "ori": ["ory"], "orm": ["gaz", "hae", "orc"], "pus": ["pbu", "pst", "pbt"], "que": ["quz", "quy", "qub", "qxu"], "raj": ["mwr", "bgq", "dhd"], "sqi": ["als", "aln", "aae"], "srd": ["src", "sro", "sdc", "sdn"], "swa": ["swh", "swc"], "syr": ["aii", "cld"], "tmh": ["taq", "thv", "ttq"], "uzb": ["uzn", "uzs"], "yid": ["ydd", "yih"], "zap": ["zai", "zab"], "zho": ["cmn", "yue", "wuu", "nan", "hak"], "zza": ["diq", "kiu"]}


def _index():
    return json.loads((HERE / "_index.json").read_text(encoding="utf-8"))


def find(query):
    """All index rows matching `query` (best matches first)."""
    q = query.strip().lower().removesuffix(".py")
    rows = _index()
    exact = [r for r in rows if q in (r["file"][:-3].lower(), r["code"].lower(), (r.get("iso") or "").lower())]
    if exact:
        return exact
    for member in MACRO.get(q, ()):
        hit = [r for r in rows if r.get("iso") == member]
        if hit:
            return hit
    named = [r for r in rows if str(r["name"]).lower() == q]
    return named or [r for r in rows if q in str(r["name"]).lower()]


def load(query):
    """Import and return the best-matching lemmatizer module (LookupError if none)."""
    hits = find(query)
    if not hits:
        raise LookupError(f"no lemmatizer for {query!r}")
    path = HERE / hits[0]["file"]
    spec = importlib.util.spec_from_file_location(path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    hits = find(" ".join(sys.argv[1:]))
    if not hits:
        sys.exit(f"no lemmatizer for {' '.join(sys.argv[1:])!r} (not supported yet)")
    for r in hits[:20]:
        print(f"{r['file']}\t{r['name']}\tISO 639-3 {r.get('iso') or '-'}\t{r['kind']}\t"
              f"{r['forms']} forms, {r['rules']} rules")
