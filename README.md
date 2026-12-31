# CineSearch | Video Search Engine

A self-contained video discovery application demonstrating information retrieval, lexical ranking and API design. Search a fictional catalog by title, genre and plot description, filter results by genre, and receive autocomplete suggestions.

![Python](https://img.shields.io/badge/Python-3.12-blue) ![FastAPI](https://img.shields.io/badge/FastAPI-REST-009688) [![CI](https://github.com/gaikwadsanjeevv/cinesearch-video-search-engine/actions/workflows/ci.yml/badge.svg)](https://github.com/gaikwadsanjeevv/cinesearch-video-search-engine/actions/workflows/ci.yml)

## Quick start

```bash
git clone https://github.com/gaikwadsanjeevv/cinesearch-video-search-engine.git
cd cinesearch-video-search-engine
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m uvicorn app.main:app --reload
```

Open **http://127.0.0.1:8000** for the UI or **http://127.0.0.1:8000/docs** for interactive API documentation. Try `space`, `wildlife`, or `midnight`. No API key required.

## Features

- BM25 ranking over an inverted index, with title weighting and deterministic tie-breaking
- Prefix-based title autocomplete, genre filtering and paginated search
- Responsive browser UI with no frontend build step
- Input validation, health endpoint, unit/API tests, Docker and GitHub Actions

## Architecture

```mermaid
flowchart LR
  UI[Browser UI] --> API[FastAPI]
  API --> IDX[In-memory inverted index]
  JSON[Fictional video catalog] --> IDX
  IDX --> Rank[BM25 ranking and filters]
  Rank --> API
```

See [architecture and trade-offs](docs/architecture.md).

| Endpoint | Purpose |
|---|---|
| GET /api/search?q=space&genre=Sci-Fi&limit=12&offset=0 | Ranked, paginated results |
| GET /api/autocomplete?q=mid | Title suggestions |
| GET /api/genres | Available genres |
| GET /api/health | Index availability |

## Testing and Docker

```bash
python -m pytest -q
docker build -t cinesearch .
docker run --rm -p 8000:8000 cinesearch
```

## Repository layout

- `app/search.py` — tokenizer, inverted index, BM25 and autocomplete
- `app/main.py` — REST API and static UI
- `app/static/` — HTML, CSS and JavaScript
- `data/videos.json` — 20 original fictional records
- `tests/` — algorithm and API regression tests
- `docs/` — architecture, design decisions and limitations

## Scope and limitations

This is a local portfolio MVP, not a streaming platform or production search cluster. Data is fictional; scores are relative to this catalog, not probabilities. No semantic search, typo correction, authentication or distributed index is implemented. A larger deployment would use OpenSearch/Elasticsearch, access controls and relevance evaluation using labeled queries.

Part of the video discovery portfolio alongside [CineMatch](https://github.com/gaikwadsanjeevv/cinematch-recommendation-engine) and [TrendStream](https://github.com/gaikwadsanjeevv/trendstream-realtime-analytics).
