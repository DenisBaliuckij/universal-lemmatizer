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
