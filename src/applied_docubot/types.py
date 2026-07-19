"""Shared data structures for Applied DocuBot."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List


@dataclass(frozen=True)
class Document:
    """A source document loaded from the local docs folder."""

    doc_id: str
    path: str
    title: str
    text: str


@dataclass(frozen=True)
class Chunk:
    """A smaller searchable piece of a document."""

    chunk_id: str
    doc_id: str
    source_path: str
    heading: str
    text: str


@dataclass
class RetrievedChunk:
    """A retrieved chunk with a relevance score and matched query terms."""

    chunk: Chunk
    score: float
    matched_terms: List[str] = field(default_factory=list)


@dataclass
class BotAnswer:
    """Final response returned by the applied AI system."""

    question: str
    mode: str
    answer: str
    confidence: float
    retrieved: List[RetrievedChunk]
    guardrail_triggered: bool
    plan: List[str]

    def to_markdown(self) -> str:
        """Format the answer for readable CLI or README output."""
        lines = [
            f"Question: {self.question}",
            f"Mode: {self.mode}",
            f"Confidence: {self.confidence:.2f}",
            f"Guardrail triggered: {self.guardrail_triggered}",
            "",
            self.answer,
        ]
        if self.retrieved:
            lines.append("")
            lines.append("Evidence:")
            for idx, result in enumerate(self.retrieved, start=1):
                chunk = result.chunk
                lines.append(
                    f"[{idx}] {chunk.source_path} > {chunk.heading} "
                    f"(score={result.score:.2f}, matches={', '.join(result.matched_terms) or 'none'})"
                )
        return "\n".join(lines)
