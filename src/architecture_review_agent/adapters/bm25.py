"""Deterministic BM25 over a small, versioned corpus."""

import re
from collections import Counter
from collections.abc import Collection, Sequence
from math import log1p
from unicodedata import normalize

from architecture_review_agent.domain.standards import PolicyChunk, RankedChunk


def tokens(text: str) -> list[str]:
    return re.findall(r"[^\W_]+", normalize("NFKC", text).casefold())


class BM25:
    def __init__(self, chunks: Sequence[PolicyChunk]) -> None:
        self._terms = {chunk.chunk_id: Counter(tokens(chunk.text)) for chunk in chunks}
        self._lengths = {key: terms.total() for key, terms in self._terms.items()}
        self._average = sum(self._lengths.values()) / max(1, len(chunks))
        frequencies = Counter(term for terms in self._terms.values() for term in terms)
        self._idf = {
            term: log1p((len(chunks) - df + 0.5) / (df + 0.5)) for term, df in frequencies.items()
        }
        self._keys = {
            chunk.chunk_id: (chunk.standard.standard_id, chunk.standard.version) for chunk in chunks
        }

    def search(self, query: str, eligible: Collection[str], limit: int) -> tuple[RankedChunk, ...]:
        query_terms = sorted(set(tokens(query)) & self._idf.keys())
        scores: dict[str, float] = {}
        for key in eligible:
            norm = 1.2 * (0.25 + 0.75 * self._lengths[key] / self._average)
            terms = self._terms[key]
            score = sum(
                self._idf[term] * 2.2 * terms[term] / (terms[term] + norm)
                for term in query_terms
                if term in terms
            )
            if score > 0:
                scores[key] = score
        ordered = sorted(scores, key=lambda key: (-scores[key], self._keys[key], key))
        return tuple(RankedChunk(chunk_id=key, score=scores[key]) for key in ordered[:limit])
