"""Immutable in-memory inverted index and BM25 ranking."""
import math
import re
from collections import Counter, defaultdict


def tokenize(text: str) -> list[str]:
    return re.findall(r"[^\W_]+", text.casefold(), flags=re.UNICODE)


class SearchIndex:
    def __init__(self, videos: list[dict], k1: float = 1.5, b: float = 0.75):
        self.videos = {v["id"]: v for v in videos}
        if len(self.videos) != len(videos):
            raise ValueError("Duplicate video IDs")
        self.k1, self.b = k1, b
        self.postings: dict[str, dict[str, int]] = defaultdict(dict)
        self.lengths = {}
        for vid, video in self.videos.items():
            # Index title twice for a simple title relevance boost.
            tokens = tokenize(f'{video["title"]} {video["title"]} {video["genre"]} {video["description"]}')
            self.lengths[vid] = len(tokens)
            for term, count in Counter(tokens).items():
                self.postings[term][vid] = count
        self.avgdl = sum(self.lengths.values()) / max(len(videos), 1)
        self.genres = sorted({v["genre"] for v in videos})

    def search(self, query: str, genre: str | None, limit: int, offset: int = 0) -> dict:
        terms = set(tokenize(query))
        eligible = {vid for vid, v in self.videos.items() if not genre or v["genre"].casefold() == genre.casefold()}
        scores = defaultdict(float)
        if not query.strip():
            scores.update(dict.fromkeys(eligible, 0.0))
        for term in sorted(terms):
            postings = self.postings.get(term, {})
            n = len(postings)
            idf = math.log(1 + (len(self.videos) - n + 0.5) / (n + 0.5))
            for vid, tf in postings.items():
                if vid in eligible:
                    norm = self.k1 * (1 - self.b + self.b * self.lengths[vid] / self.avgdl)
                    scores[vid] += idf * tf * (self.k1 + 1) / (tf + norm)
        ranked = sorted(scores, key=lambda vid: (-scores[vid], self.videos[vid]["title"].casefold(), vid))
        return {"total": len(ranked), "offset": offset, "results": [
            {**self.videos[vid], "score": round(scores[vid], 6)} for vid in ranked[offset:offset + limit]
        ]}

    def suggest(self, prefix: str, limit: int) -> list[str]:
        prefix = prefix.strip().casefold()
        if not prefix:
            return []
        titles = [v["title"] for v in self.videos.values() if any(
            part.startswith(prefix) for part in [v["title"].casefold(), *v["title"].casefold().split()]
        )]
        return sorted(set(titles), key=lambda title: (not title.casefold().startswith(prefix), title.casefold()))[:limit]
