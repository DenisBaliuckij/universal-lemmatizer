"""Self-test harness for seed-driven neural generation.

For every benchmarks/gold/<iso>.tsv (held-out, disjoint from the seed), lemmatize its forms
through the neural generator twice — zero-shot and with the language's seed lexicon — and
report accuracy. Results are appended per language as they complete, so a reboot or kill
leaves partial results intact. Gentle on a loaded host: a short sleep between GPU calls.

Run on the GPU host (GPU reachable), in a container:
    ULEMMA_LLM_URL=http://127.0.0.1:11434/v1 ULEMMA_LLM_MODEL=qwen3:4b-instruct-2507-q4_K_M \
    PYTHONPATH=src python benchmarks/eval_seeds.py
"""
from __future__ import annotations

import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

GOLD_DIR = Path(__file__).parent / "gold"
RESULTS = Path(__file__).parent / "results.tsv"
SLEEP_BETWEEN_CALLS = float(os.getenv("BENCH_SLEEP", "2.0"))   # be a good citizen on a busy GPU


def read_pairs(p: Path) -> list[tuple[str, str]]:
    out = []
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split("\t")
        if len(parts) >= 2 and parts[0].strip() and parts[1].strip():
            out.append((parts[0].strip(), parts[1].strip()))
    return out


def make_gen(fewshot: int):
    os.environ["ULEMMA_LLM_FEWSHOT"] = str(fewshot)
    from unilemma.config import Config
    from unilemma.generate.neural import NeuralGenerator
    from unilemma.integration.lingua_rules import RuleRepo
    from unilemma.integration.ontologies import OntologyRepo
    from unilemma.integration.prompts import PromptRepo
    from unilemma.llm import LLMClient
    cfg = Config()
    assert cfg.llm_fewshot == fewshot
    return NeuralGenerator(RuleRepo(cfg), PromptRepo(cfg), OntologyRepo(cfg), LLMClient(cfg), cfg)


def accuracy(gen, iso, name, gold):
    forms = [f for f, _ in gold]
    toks = gen.lemmatize(forms, iso=iso, name=name, donor_code=None) or []
    got = {t.form: t.lemma for t in toks}
    time.sleep(SLEEP_BETWEEN_CALLS)
    cor = sum(got.get(f) == lm for f, lm in gold)
    return cor, len(gold), got


# ISO 639-3 -> a human name for the prompt
NAMES = {"swa": "swahili", "tgl": "tagalog", "ind": "indonesian", "zul": "zulu",
         "xho": "xhosa", "yor": "yoruba", "hau": "hausa", "amh": "amharic",
         "som": "somali", "vie": "vietnamese", "msa": "malay", "zsm": "malay",
         "ceb": "cebuano", "mlg": "malagasy", "quz": "quechua", "grn": "guarani"}

# Merge harvested names (benchmarks/gold/_names.json, iso -> Glottolog name). The hand-curated
# entries above win on conflict; harvested names fill in everything else (UniMorph languages).
_NAMES_FILE = GOLD_DIR / "_names.json"
if _NAMES_FILE.is_file():
    import json
    try:
        for _iso, _nm in json.loads(_NAMES_FILE.read_text(encoding="utf-8")).items():
            NAMES.setdefault(_iso, str(_nm).lower())
    except Exception:
        pass


def main():
    golds = sorted(GOLD_DIR.glob("*.tsv"))
    if not golds:
        print("no gold files in", GOLD_DIR); return 1
    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    header = not RESULTS.exists()
    with RESULTS.open("a", encoding="utf-8") as log:
        if header:
            log.write("timestamp\tiso\tzero_shot\tseeded\tn\tdelta\n")
        tz = ts = tn = 0
        for gp in golds:
            iso = gp.stem
            name = NAMES.get(iso, iso)
            gold = read_pairs(gp)
            if not gold:
                continue
            gz = make_gen(0)
            cz, n, gotz = accuracy(gz, iso, name, gold)
            gs = make_gen(int(os.getenv("ULEMMA_LLM_FEWSHOT_ON", "8")))
            cs, _, gots = accuracy(gs, iso, name, gold)
            tz += cz; ts += cs; tn += n
            delta = cs - cz
            log.write(f"{stamp}\t{iso}\t{cz}/{n}\t{cs}/{n}\t{n}\t{delta:+d}\n")
            log.flush()
            print(f"[{iso}] zero-shot {cz}/{n} ({100*cz/n:.0f}%)  seeded {cs}/{n} ({100*cs/n:.0f}%)  delta {delta:+d}")
            for f, lm in gold:
                mark = "OK" if gots.get(f) == lm else "x"
                flip = "" if (gotz.get(f) == lm) == (gots.get(f) == lm) else "  <-changed"
                print(f"    {f:14}0-> {str(gotz.get(f)):14} seed-> {str(gots.get(f)):14} gold={lm:14}{mark}{flip}")
            sys.stdout.flush()
        if tn:
            print(f"\n=== TOTAL  zero-shot {tz}/{tn} ({100*tz/tn:.0f}%)  seeded {ts}/{tn} ({100*ts/tn:.0f}%)  "
                  f"delta {ts-tz:+d} over {len(golds)} languages ===")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
