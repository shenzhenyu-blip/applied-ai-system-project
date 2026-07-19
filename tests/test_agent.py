from pathlib import Path

from src.applied_docubot import AppliedDocuBot

ROOT = Path(__file__).resolve().parents[1]


def make_bot():
    return AppliedDocuBot(docs_dir=ROOT / "docs", confidence_threshold=0.18)


def test_rag_answers_with_evidence():
    bot = make_bot()
    response = bot.answer("Which endpoint returns all users?", mode="rag")
    assert not response.guardrail_triggered
    assert "GET /api/users" in response.answer
    assert response.retrieved
    assert response.retrieved[0].chunk.source_path.endswith("api_endpoints.md")


def test_guardrail_refuses_unrelated_question():
    bot = make_bot()
    response = bot.answer("What is the CEO's phone number?", mode="rag")
    assert response.guardrail_triggered
    assert "do not know" in response.answer.lower()


def test_empty_question_is_rejected():
    bot = make_bot()
    response = bot.answer("   ", mode="rag")
    assert response.guardrail_triggered
    assert "non-empty" in response.answer


def test_retrieval_mode_returns_ranked_snippets():
    bot = make_bot()
    response = bot.answer("How do I connect to the database locally?", mode="retrieval")
    assert not response.guardrail_triggered
    assert "Top retrieved evidence snippets" in response.answer
    assert "DATABASE_URL" in response.answer
