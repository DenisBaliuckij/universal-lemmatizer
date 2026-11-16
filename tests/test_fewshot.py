"""Few-shot exemplars for neural generation (offline — no LLM needed).

The generator shows the target language's OWN seed lexicon as exemplars (measured: same-language
seeds lift quality, cross-lingual ones regress it), and nothing when there is no seed.
"""
from unilemma.config import Config
from unilemma.generate.neural import NeuralGenerator
from unilemma.integration.lingua_rules import RuleRepo
from unilemma.integration.ontologies import OntologyRepo
from unilemma.integration.prompts import PromptRepo
from unilemma.integration.seeds import SeedRepo
from unilemma.llm import LLMClient


def _gen(cfg):
    return NeuralGenerator(RuleRepo(cfg), PromptRepo(cfg), OntologyRepo(cfg),
                           LLMClient(cfg), cfg)


def test_seed_repo_reads_bundled_swahili():
    pairs = dict(SeedRepo(Config()).pairs("swa"))
    assert pairs.get("watu") == "mtu"          # bundled seed present and parsed
    assert SeedRepo(Config()).pairs("zzz") == ()   # unknown language -> no seed


def test_macrolanguage_alias_reuses_macro_seed():
    repo = SeedRepo(Config())
    # 'est' (Estonian macro) is the seed file; 'ekk' (Standard Estonian, individual) must reuse it.
    est = repo.pairs("est")
    assert est, "Estonian macro seed missing"
    assert repo.pairs("ekk") == est            # individual code resolves to the macro seed
    assert repo.pairs("zzz") == ()             # still no bogus match


def test_macro_alias_file_not_listed_as_language():
    langs = SeedRepo(Config()).languages()
    assert "_macro_aliases" not in langs       # underscore files are infrastructure, not seeds


def test_assemble_uses_same_language_seed():
    gen = _gen(Config())
    _system, user = gen._assemble(["watoto", "walikuwa"], iso="swa",
                                  name="swahili", donor_code=None)
    assert "Examples" in user
    assert "watu" in user and "mtu" in user     # Swahili seed exemplars appear
    assert user.index("Examples") < user.index("watoto")   # before the query words


def test_no_seed_means_zero_shot():
    gen = _gen(Config())
    assert gen._exemplars("zzz") == []          # no seed -> no exemplars (never cross-lingual)
    _system, user = gen._assemble(["x"], iso="zzz", name="unknownish", donor_code=None)
    assert "Examples" not in user


def test_fewshot_count_capped_and_disable():
    cfg = Config()
    cfg.llm_fewshot = 3
    assert len(_gen(cfg)._exemplars("swa")) == 3
    cfg.llm_fewshot = 0
    assert _gen(cfg)._exemplars("swa") == []
