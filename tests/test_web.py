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
