"""Applied AI orchestration layer for DocuBot."""

from __future__ import annotations

import os
from pathlib import Path
from typing import List

from .doc_loader import chunk_documents, load_documents
from .generator import GeminiRAGGenerator, extractive_answer
from .guardrails import DEFAULT_REFUSAL, should_refuse, validate_question
from .logger_config import setup_logger
from .retriever import LocalRetriever
from .types import BotAnswer, RetrievedChunk


class AppliedDocuBot:
    """End-to-end RAG documentation assistant with planning, guardrails, and logs."""

    def __init__(self, docs_dir: str | Path = "docs", confidence_threshold: float | None = None):
        self.docs_dir = Path(docs_dir)
        self.logger = setup_logger()
        documents = load_documents(self.docs_dir)
        chunks = chunk_documents(documents)
        self.retriever = LocalRetriever(chunks)
        self.generator = GeminiRAGGenerator()
        self.confidence_threshold = (
            confidence_threshold
            if confidence_threshold is not None
            else float(os.getenv("DOCUBOT_CONFIDENCE_THRESHOLD", "0.18"))
        )
        self.logger.info("Initialized AppliedDocuBot with %s docs and %s chunks", len(documents), len(chunks))

    def plan(self, question: str, mode: str) -> List[str]:
        """Create an explicit high-level workflow plan for traceability."""
        steps = ["validate question"]
        if mode in {"retrieval", "rag"}:
            steps.extend(["retrieve relevant documentation snippets", "score confidence", "apply guardrail"])
        if mode == "rag":
            steps.extend(["generate grounded answer", "attach evidence"])
        elif mode == "retrieval":
            steps.append("return ranked snippets only")
        else:
            steps.append("attempt naive corpus answer")
        return steps

    def answer(self, question: str, mode: str = "rag", top_k: int = 3) -> BotAnswer:
        """Answer a documentation question in retrieval, RAG, or naive mode."""
        mode = mode.lower().strip()
        if mode not in {"rag", "retrieval", "naive"}:
            raise ValueError("mode must be one of: rag, retrieval, naive")

        plan = self.plan(question, mode)
        valid, validation_message = validate_question(question)
        if not valid:
            self.logger.warning("Rejected invalid question: %r", question)
            return BotAnswer(question, mode, validation_message, 0.0, [], True, plan)

        if mode == "naive":
            return self._naive_answer(question, plan)

        results = self.retriever.retrieve(question, top_k=top_k)
        confidence = self.retriever.confidence(results)
        refuse = should_refuse(results, confidence, self.confidence_threshold)
        self.logger.info(
            "Question=%r mode=%s confidence=%.2f refused=%s top_results=%s",
            question,
            mode,
            confidence,
            refuse,
            [(r.chunk.chunk_id, r.score) for r in results],
        )

        if refuse:
            return BotAnswer(question, mode, DEFAULT_REFUSAL, confidence, results, True, plan)

        if mode == "retrieval":
            answer = self._format_retrieval_only(results)
        else:
            answer = self.generator.generate(question, results)
        return BotAnswer(question, mode, answer, confidence, results, False, plan)

    def _format_retrieval_only(self, results: List[RetrievedChunk]) -> str:
        lines = ["Top retrieved evidence snippets:"]
        for idx, result in enumerate(results, start=1):
            preview = result.chunk.text.replace("\n", " ")[:260]
            lines.append(
                f"{idx}. {result.chunk.source_path} > {result.chunk.heading} "
                f"(score={result.score:.2f})\n   {preview}"
            )
        return "\n".join(lines)

    def _naive_answer(self, question: str, plan: List[str]) -> BotAnswer:
        # A safe deterministic stand-in for naive generation. It intentionally does not use retrieval.
        # This demonstrates why the final project should prefer RAG for grounded evidence.
        message = (
            "Naive mode is intentionally not trusted in this final system. "
            "It does not retrieve evidence first, so use RAG mode for grounded answers."
        )
        self.logger.info("Naive mode requested for question=%r", question)
        return BotAnswer(question, "naive", message, 0.0, [], True, plan)


__all__ = ["AppliedDocuBot", "extractive_answer"]
