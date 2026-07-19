"""Simple retrieval engine for local documentation."""

from __future__ import annotations

import math
import re
from collections import Counter, defaultdict
from typing import Dict, Iterable, List, Set

from .types import Chunk, RetrievedChunk

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "can", "do", "does", "for", "from",
    "how", "i", "in", "is", "it", "of", "on", "or", "the", "to", "what", "when", "where",
    "which", "with", "your", "s"
}

TOKEN_RE = re.compile(r"[a-zA-Z0-9_/-]+")


def tokenize(text: str) -> List[str]:
    """Normalize text into lowercase searchable tokens.

    The tokenizer keeps API paths like /api/users while also adding simple
    singular variants so queries for "endpoint" match headings like "Endpoints".
    """
    normalized: List[str] = []
    for raw in TOKEN_RE.findall(text):
        token = raw.lower().strip("`*_.,;:!?()[]{}<>\"\'")
        if not token or token in STOPWORDS:
            continue
        normalized.append(token)
        if token.endswith("s") and len(token) > 3 and "/" not in token:
            singular = token[:-1]
            if singular not in STOPWORDS:
                normalized.append(singular)
    return normalized


class LocalRetriever:
    """A transparent TF-IDF style retriever for project documentation chunks."""

    def __init__(self, chunks: Iterable[Chunk]):
        self.chunks: List[Chunk] = list(chunks)
        if not self.chunks:
            raise ValueError("LocalRetriever requires at least one chunk.")
        self.chunk_tokens: Dict[str, Counter[str]] = {}
        self.idf: Dict[str, float] = {}
        self._build_index()

    def _build_index(self) -> None:
        """Build token counts and inverse document frequency values."""
        document_frequency: Dict[str, int] = defaultdict(int)
        for chunk in self.chunks:
            tokens = tokenize(f"{chunk.heading} {chunk.text}")
            counts = Counter(tokens)
            self.chunk_tokens[chunk.chunk_id] = counts
            for token in counts:
                document_frequency[token] += 1

        total_chunks = len(self.chunks)
        self.idf = {
            token: math.log((1 + total_chunks) / (1 + freq)) + 1.0
            for token, freq in document_frequency.items()
        }

    def score_chunk(self, query: str, chunk: Chunk) -> RetrievedChunk:
        """Score one chunk against a query using token overlap and TF-IDF weight."""
        query_terms = tokenize(query)
        if not query_terms:
            return RetrievedChunk(chunk=chunk, score=0.0, matched_terms=[])

        query_counts = Counter(query_terms)
        chunk_counts = self.chunk_tokens.get(chunk.chunk_id, Counter())
        matched_terms = sorted(set(query_counts).intersection(chunk_counts))

        if not matched_terms:
            return RetrievedChunk(chunk=chunk, score=0.0, matched_terms=[])

        raw_score = 0.0
        for term in matched_terms:
            # query count supports repeated important query words while sqrt dampens very common text.
            raw_score += query_counts[term] * math.sqrt(chunk_counts[term]) * self.idf.get(term, 1.0)

        coverage_bonus = len(matched_terms) / max(1, len(set(query_terms)))
        heading_bonus = 0.35 if any(term in tokenize(chunk.heading) for term in matched_terms) else 0.0
        length_penalty = min(0.25, len(tokenize(chunk.text)) / 2000)
        score = raw_score + coverage_bonus + heading_bonus - length_penalty

        return RetrievedChunk(chunk=chunk, score=round(max(score, 0.0), 4), matched_terms=matched_terms)

    def retrieve(self, query: str, top_k: int = 3, min_score: float = 0.1) -> List[RetrievedChunk]:
        """Return the highest scoring chunks for a query."""
        scored = [self.score_chunk(query, chunk) for chunk in self.chunks]
        ranked = sorted(scored, key=lambda result: result.score, reverse=True)
        return [result for result in ranked if result.score >= min_score][:top_k]

    @staticmethod
    def confidence(results: List[RetrievedChunk]) -> float:
        """Estimate confidence from top retrieval score and match diversity."""
        if not results:
            return 0.0
        top = results[0]
        score_component = min(top.score / 7.0, 1.0)
        match_component = min(len(top.matched_terms) / 4.0, 1.0)
        second_gap = 0.1
        if len(results) > 1 and top.score > 0:
            second_gap = max(0.0, min((top.score - results[1].score) / top.score, 1.0)) * 0.2
        return round(min(score_component * 0.70 + match_component * 0.25 + second_gap, 1.0), 2)
