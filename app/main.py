import json
from pathlib import Path
from fastapi import FastAPI, Query
from fastapi.staticfiles import StaticFiles
from app.search import SearchIndex

ROOT = Path(__file__).resolve().parents[1]
index = SearchIndex(json.loads((ROOT / "data/videos.json").read_text()))
app = FastAPI(title="CineSearch", version="1.0.0")


@app.get("/api/health")
def health():
    return {"status": "ok", "indexed_videos": len(index.videos)}


@app.get("/api/genres")
def genres():
    return {"genres": index.genres}


@app.get("/api/search")
def search(q: str = Query("", max_length=200), genre: str | None = Query(None, max_length=50),
           limit: int = Query(12, ge=1, le=50), offset: int = Query(0, ge=0)):
    return index.search(q, genre, limit, offset)


@app.get("/api/autocomplete")
def autocomplete(q: str = Query("", max_length=100), limit: int = Query(6, ge=1, le=20)):
    return {"suggestions": index.suggest(q, limit)}


app.mount("/", StaticFiles(directory=ROOT / "app/static", html=True), name="ui")
