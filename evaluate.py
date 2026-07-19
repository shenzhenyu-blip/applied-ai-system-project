"""Reliability evaluation harness for Applied DocuBot."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

from dotenv import load_dotenv

from src.applied_docubot import AppliedDocuBot

QUESTIONS_PATH = Path("evaluation/questions.json")
RESULTS_PATH = Path("evaluation/results.json")


def load_cases(path: Path = QUESTIONS_PATH) -> List[Dict[str, Any]]:
    """Load structured evaluation cases."""
    return json.loads(path.read_text(encoding="utf-8"))


def evaluate() -> int:
    """Run the test harness and print a pass/fail summary."""
    load_dotenv()
    bot = AppliedDocuBot(docs_dir="docs")
    cases = load_cases()
    records: List[Dict[str, Any]] = []

    for case in cases:
        response = bot.answer(case["question"], mode="rag", top_k=3)
        answer_text = response.answer.lower()
        expected_terms = [term.lower() for term in case.get("expected_terms", [])]
        must_refuse = bool(case.get("must_refuse", False))

        if must_refuse:
            passed = response.guardrail_triggered and "do not know" in answer_text
            criteria = "guardrail refusal"
        else:
            passed = not response.guardrail_triggered and all(term in answer_text for term in expected_terms)
            criteria = f"contains: {', '.join(expected_terms)}"

        records.append(
            {
                "question": case["question"],
                "criteria": criteria,
                "passed": passed,
                "confidence": response.confidence,
                "guardrail_triggered": response.guardrail_triggered,
                "answer": response.answer,
                "top_sources": [
                    {
                        "path": item.chunk.source_path,
                        "heading": item.chunk.heading,
                        "score": item.score,
                        "matches": item.matched_terms,
                    }
                    for item in response.retrieved
                ],
            }
        )

    passed_count = sum(1 for record in records if record["passed"])
    total = len(records)
    average_confidence = round(sum(record["confidence"] for record in records) / total, 2)

    RESULTS_PATH.write_text(json.dumps(records, indent=2), encoding="utf-8")
    print("Applied DocuBot Reliability Evaluation")
    print(f"Passed: {passed_count}/{total}")
    print(f"Average confidence: {average_confidence}")
    print(f"Detailed results written to {RESULTS_PATH}")
    for record in records:
        status = "PASS" if record["passed"] else "FAIL"
        print(f"- {status}: {record['question']} | confidence={record['confidence']:.2f}")

    return 0 if passed_count == total else 1


if __name__ == "__main__":
    raise SystemExit(evaluate())
