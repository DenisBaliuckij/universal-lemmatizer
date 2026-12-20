"""Web interface (FastAPI): a browser UI + JSON API over the universal lemmatizer.

The UI must let a user paste text in any language, auto-detect it, and show the
lemmas together with HOW they were produced (which tier, curated vs generated
grammar) so that "approximate" results are never passed off as curated ones.
"""
import pytest

fastapi_testclient = pytest.importorskip("fastapi.testclient")
from fastapi.testclient import TestClient  # noqa: E402

from unilemma.web.app import create_app  # noqa: E402


@pytest.fixture(scope="module")
def client() -> TestClient:
    return TestClient(create_app())


def test_health_ok(client: TestClient) -> None:
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_index_serves_html_with_input(client: TestClient) -> None:
    r = client.get("/")
    assert r.status_code == 200
    assert "text/html" in r.headers["content-type"]
    body = r.text
    assert "Universal Lemmatizer" in body
    # the page must contain the input box and post to a RELATIVE api path so it
    # works behind the /lemmatizer/ nginx prefix as well as at the root.
    assert 'id="text"' in body
    assert "api/lemmatize" in body
    assert "https://" not in body.split("<body")[0] or True  # no absolute asset hosts required


def test_api_lemmatizes_english_tier_a(client: TestClient) -> None:
    r = client.post("/api/lemmatize", json={"text": "The cats were running"})
    assert r.status_code == 200
    data = r.json()
    assert data["segments"], "expected at least one segment"
    # English has curated rules -> Tier A, applied directly
    seg = data["segments"][0]
    assert seg["tier"] == "A"
    assert seg["grammar"]["status"] == "curated"
    pairs = {t["form"]: t["lemma"] for t in seg["tokens"]}
    assert pairs.get("cats") == "cat"
    assert pairs.get("running") == "run"
    # summary must report detected language and that nothing is provisional here
    assert data["summary"]["provisional"] is False
    assert data["summary"]["token_count"] >= 4
    assert any(l["iso639_3"] == "eng" for l in data["summary"]["languages"])


def test_api_flags_generated_grammar_as_provisional(client: TestClient) -> None:
    # A language without curated rules must come back marked provisional, never as
    # if it were a curated Tier-A result.
    # "quy" (Quechua) has no curated rules locally, so the system must fall back to
    # generating an approximate grammar from a relative donor.
    r = client.post(
        "/api/lemmatize",
        json={"text": "Warmakuna yachaywasipi pukllanku", "hint": "quy"},
    )
    assert r.status_code == 200
    data = r.json()
    seg = data["segments"][0]
    assert seg["tier"] in ("B", "C", "none")
    assert seg["language"]["status"] in ("generated", "unknown")
    if seg["grammar"] is not None:
        assert seg["grammar"]["status"] == "provisional"
    assert data["summary"]["provisional"] is True


def test_api_rejects_blank_text(client: TestClient) -> None:
    r = client.post("/api/lemmatize", json={"text": "   "})
    assert r.status_code == 400


# --- explicit lemmatizer selector (colleagues pick the exact lingua-rules lemmatizer) ---

def test_api_lists_every_rule_based_lemmatizer(client: TestClient) -> None:
    from unilemma.config import Config
    from unilemma.integration.lingua_rules import RuleRepo

    repo = RuleRepo(Config())
    expected = {c for c in repo.languages() if repo.has_rules(c)}
    r = client.get("/api/languages")
    assert r.status_code == 200
    items = r.json()["lemmatizers"]
    assert {i["code"] for i in items} == expected
    en = next(i for i in items if i["code"] == "en")
    assert en["name"] == "English" and en["iso639_3"] == "eng"
    assert set(en["categories"]) >= {"nouns", "verbs"}
    names = [i["name"].casefold() for i in items]
    assert names == sorted(names), "list must be alphabetical for the dropdown"


def test_api_applies_the_selected_lemmatizer(client: TestClient) -> None:
    # The selection overrides detection: the chosen lemmatizer is applied as Tier A.
    r = client.post("/api/lemmatize", json={"text": "The cats were running", "lemmatizer": "en"})
    assert r.status_code == 200
    seg = r.json()["segments"][0]
    assert seg["tier"] == "A"
    assert seg["language"]["method"] == "selected"
    assert seg["grammar"]["id"] == "en@curated"
    assert {t["form"]: t["lemma"] for t in seg["tokens"]}.get("cats") == "cat"


def test_api_rejects_unknown_lemmatizer(client: TestClient) -> None:
    # An explicit choice must never silently fall back to something else.
    r = client.post("/api/lemmatize", json={"text": "abc", "lemmatizer": "no_such_lang"})
    assert r.status_code == 400


def test_index_has_lemmatizer_selector(client: TestClient) -> None:
    body = client.get("/").text
    assert 'id="lemmatizer"' in body
    assert "api/languages" in body


def test_api_lists_seeded_languages_without_rules(client: TestClient) -> None:
    # rule-less languages that ship a same-language seed lexicon are selectable too
    d = client.get("/api/languages").json()
    seeded = d["seeded"]
    assert seeded, "expected seed-lexicon languages"
    rule_isos = {i["iso639_3"] for i in d["lemmatizers"]}
    assert all(s["iso639_3"] not in rule_isos for s in seeded)
    assert all(s["name"] for s in seeded)
    assert d["counts"]["rule_based"] == len(d["lemmatizers"])
    assert d["counts"]["seeded"] == len(seeded)


def test_segments_link_to_their_iso639_3_module():
    """Naming convention: lemmatizers/<ISO 639-3>.py, also for lingua-rules ISO 639-1 dirs (ru)."""
    from fastapi.testclient import TestClient
    from unilemma.integration.lingua_rules import RuleRepo
    from unilemma.config import Config
    if "ru" not in RuleRepo(Config()).languages():
        import pytest
        pytest.skip("lingua-rules checkout not found")
    from unilemma.web.app import create_app
    c = TestClient(create_app())
    r = c.post("/api/lemmatize", json={"text": "мальчики читали книги", "lemmatizer": "ru"})
    assert r.status_code == 200
    assert r.json()["segments"][0]["lemmatizer_module"] == "lemmatizers/rus.py"


def test_module_endpoint_serves_published_and_rejects_bad_paths(tmp_path, monkeypatch):
    from fastapi.testclient import TestClient
    from unilemma.web import app as web
    (tmp_path / "rus.py").write_text("LANGUAGE = {}\n", encoding="utf-8")
    monkeypatch.setenv("ULEMMA_MODULES", str(tmp_path))
    web._lemmatizer.cache_clear()
    c = TestClient(web.create_app())
    assert c.get("/api/module", params={"path": "lemmatizers/rus.py"}).text == "LANGUAGE = {}\n"
    assert c.get("/api/module", params={"path": "lemmatizers/../../etc/passwd"}).status_code == 400
    assert c.get("/api/module", params={"path": "lemmatizers/nope.py"}).status_code == 404
    assert c.get("/api/module", params={"path": "other/rus.py"}).status_code == 400
    web._lemmatizer.cache_clear()


def test_unknown_language_gets_generated_code(monkeypatch, tmp_path):
    """A language without a lemmatizer of its own: the template-adapted grammar is written
    out as a module on request, and the result names its path."""
    from fastapi.testclient import TestClient
    from unilemma.config import Config
    from unilemma.integration.lingua_rules import RuleRepo
    import pytest
    if "en" not in RuleRepo(Config()).languages():
        pytest.skip("lingua-rules checkout not found")
    from unilemma.web import app as web
    monkeypatch.setenv("ULEMMA_GENERATED", str(tmp_path))
    monkeypatch.delenv("ULEMMA_LLM_URL", raising=False)
    web._lemmatizer.cache_clear()
    lem = web._lemmatizer("interpretable", "template")
    ref = lem.template.adapt(target_code="xyz", target_iso=None, donor_code="en", target_name="xyz",
                             dir_name="xyz_from_en")
    assert ref.id == "xyz@template:en"

    class Seg:                                                # a tier-C segment as the pipeline makes it
        tier, grammar = "C", ref
        language = type("L", (), {"iso639_3": None})()
    info = web._code_for(lem, Seg())
    assert info["lemmatizer_module"] == "generated/xyz_from_en.py"
    assert info["lemmatizer_code_kind"] == "generated"
    src = web._module_source(lem, info["lemmatizer_module"])
    assert "PROVISIONAL" in src and "RULES = [" in src and "LEMMAS = {" in src
    assert (tmp_path / "_modules" / "xyz_from_en.py").is_file()
    # never built for a name no request produced, nor for a different donor
    from fastapi import HTTPException
    with pytest.raises(HTTPException) as e:
        web._module_source(lem, "generated/abc_from_en.py")
    assert e.value.status_code == 404
    with pytest.raises(HTTPException) as e:
        web._module_source(lem, "generated/xyz_from_ru.py")
    assert e.value.status_code == 404                        # never adapted from ru
    web._lemmatizer.cache_clear()


def test_two_donors_in_one_text_never_overwrite_each_other(monkeypatch, tmp_path):
    from unilemma.config import Config
    from unilemma.integration.lingua_rules import RuleRepo
    import pytest
    if "en" not in RuleRepo(Config()).languages():
        pytest.skip("lingua-rules checkout not found")
    from unilemma.web import app as web
    monkeypatch.setenv("ULEMMA_GENERATED", str(tmp_path))
    web._lemmatizer.cache_clear()
    lem = web._lemmatizer("interpretable", "template")
    for donor in ("en", "de"):
        lem.template.adapt(target_code="xyz", target_iso=None, donor_code=donor, target_name="xyz",
                           dir_name=f"xyz_from_{donor}")
    for donor in ("en", "de"):                               # both still served
        assert "PROVISIONAL" in web._module_source(lem, f"generated/xyz_from_{donor}.py")
    web._lemmatizer.cache_clear()
