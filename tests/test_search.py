from fastapi.testclient import TestClient
from app.main import app, index
from app.search import SearchIndex, tokenize

client = TestClient(app)


def test_tokenizer():
    assert tokenize("SPACE, Sci-Fi!") == ["space", "sci", "fi"]


def test_bm25_term_frequency_and_order():
    engine = SearchIndex([
        {"id": "a", "title": "Mars", "genre": "Sci-Fi", "description": "Mars red"},
        {"id": "b", "title": "Earth", "genre": "Sci-Fi", "description": "Mars blue"},
        {"id": "c", "title": "Trees", "genre": "Drama", "description": "green woods"},
    ])
    assert [v["id"] for v in engine.search("mars", None, 10)["results"]] == ["a", "b"]


def test_search_case_and_duplicates():
    assert index.search("SPACE space", None, 50) == index.search("space", None, 50)
    assert index.search("space", None, 50)["total"] > 0


def test_filter_and_unknown():
    data = client.get("/api/search", params={"q": "wildlife", "genre": "documentary"}).json()
    assert data["total"] == 3
    assert all(v["genre"] == "Documentary" for v in data["results"])
    assert client.get("/api/search", params={"q": "zzzyyy"}).json()["total"] == 0


def test_browse_pagination():
    a = client.get("/api/search", params={"limit": 4}).json()
    b = client.get("/api/search", params={"limit": 4, "offset": 4}).json()
    assert a["total"] == 20
    assert not {r["id"] for r in a["results"]} & {r["id"] for r in b["results"]}


def test_autocomplete():
    assert client.get("/api/autocomplete", params={"q": "MID"}).json()["suggestions"] == ["Midnight Evidence", "Midnight Train"]
    assert client.get("/api/autocomplete").json() == {"suggestions": []}


def test_bad_inputs_and_health():
    assert client.get("/api/search", params={"limit": 0}).status_code == 422
    assert client.get("/api/search", params={"offset": -1}).status_code == 422
    assert client.get("/api/health").json()["indexed_videos"] == 20
    assert "Sci-Fi" in client.get("/api/genres").json()["genres"]


def test_browser_ui():
    assert "CineSearch" in client.get("/").text
    assert client.get("/app.js").status_code == 200
    assert client.get("/style.css").status_code == 200
