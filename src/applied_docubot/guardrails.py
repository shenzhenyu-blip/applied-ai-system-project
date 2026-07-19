"""Guardrails for safe grounded answering."""

from __future__ import annotations

from typing import List, Tuple

from .types import RetrievedChunk

DEFAULT_REFUSAL = (
    "I do not know based on the provided project documentation. "
    "I found no strong supporting snippet, so I should not guess."
)


def validate_question(question: str) -> Tuple[bool, str]:
    """Check whether the user question is answerable input."""
    if not question or not question.strip():
        return False, "Please ask a non-empty question about the project documentation."
    if len(question.strip()) < 4:
        return False, "Please ask a more specific question about the documentation."
    return True, ""


def should_refuse(results: List[RetrievedChunk], confidence: float, threshold: float = 0.18) -> bool:
    """Decide whether there is enough retrieved evidence to answer."""
    if not results:
        return True
    if confidence < threshold:
        return True
    if results[0].score < 0.1 or len(results[0].matched_terms) == 0:
        return True
    return False
