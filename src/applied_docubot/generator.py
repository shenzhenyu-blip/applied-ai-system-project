"""Grounded answer generation for DocuBot."""

from __future__ import annotations

import os
import re
from typing import List, Optional

from .types import RetrievedChunk


def extractive_answer(question: str, results: List[RetrievedChunk]) -> str:
    """Generate a concise answer using only retrieved snippets."""
    if not results:
        return "I do not know based on the provided project documentation."

    best = results[0]
    sentences = _split_sentences(best.chunk.text)
    question_terms = set(_important_terms(question))

    ranked_sentences = []
    for sentence in sentences:
        terms = set(_important_terms(sentence))
        overlap = len(question_terms.intersection(terms))
        # prefer lines with exact endpoint/path/code-looking details
        detail_bonus = 1 if any(marker in sentence for marker in ["/", "`", "TOKEN", "DATABASE_URL", "JWT"]) else 0
        ranked_sentences.append((overlap + detail_bonus, sentence))

    ranked_sentences.sort(key=lambda item: item[0], reverse=True)
    selected = [sentence for score, sentence in ranked_sentences if score > 0][:2]
    if not selected:
        selected = sentences[:2]

    evidence_label = f"Source: {best.chunk.source_path} > {best.chunk.heading}."
    answer = " ".join(selected).strip()
    return f"{answer}\n\n{evidence_label}"


class GeminiRAGGenerator:
    """Optional Gemini generator that is constrained to retrieved context."""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        self._model = None
        if self.api_key:
            try:
                import google.generativeai as genai  # type: ignore

                genai.configure(api_key=self.api_key)
                self._model = genai.GenerativeModel("gemini-1.5-flash")
            except Exception:
                self._model = None

    @property
    def enabled(self) -> bool:
        """Return whether a real LLM is configured and importable."""
        return self._model is not None

    def generate(self, question: str, results: List[RetrievedChunk]) -> str:
        """Ask Gemini to answer only from retrieved snippets, with local fallback."""
        if not self.enabled:
            return extractive_answer(question, results)

        context = "\n\n".join(
            f"[{idx}] {result.chunk.source_path} > {result.chunk.heading}\n{result.chunk.text}"
            for idx, result in enumerate(results, start=1)
        )
        prompt = f"""
You are DocuBot, a documentation assistant.
Answer the question using ONLY the provided snippets.
If the answer is not clearly supported, say: I do not know based on the provided project documentation.
Cite the source path and heading in plain text.

Question: {question}

Snippets:
{context}
""".strip()
        try:
            response = self._model.generate_content(prompt)
            return (response.text or "").strip() or extractive_answer(question, results)
        except Exception:
            return extractive_answer(question, results)


def _split_sentences(text: str) -> List[str]:
    cleaned = re.sub(r"\s+", " ", text).strip()
    if not cleaned:
        return []
    parts = re.split(r"(?<=[.!?])\s+", cleaned)
    return [part.strip(" -") for part in parts if part.strip()]


def _important_terms(text: str) -> List[str]:
    return [tok.lower() for tok in re.findall(r"[a-zA-Z0-9_/.:-]+", text) if len(tok) > 2]
