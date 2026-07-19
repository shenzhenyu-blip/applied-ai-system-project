from pathlib import Path

from src.applied_docubot.doc_loader import chunk_documents, load_documents
from src.applied_docubot.retriever import LocalRetriever

ROOT = Path(__file__).resolve().parents[1]


def test_loader_finds_docs_and_chunks():
    docs = load_documents(ROOT / "docs")
    chunks = chunk_documents(docs)
    assert len(docs) >= 5
    assert len(chunks) >= len(docs)
    assert any("Token Generation" in chunk.heading for chunk in chunks)


def test_retriever_finds_auth_token_source():
    docs = load_documents(ROOT / "docs")
    retriever = LocalRetriever(chunk_documents(docs))
    results = retriever.retrieve("Where is the auth token generated?", top_k=2)
    assert results
    assert results[0].chunk.source_path.endswith("auth.md")
    assert "create_access_token" in results[0].chunk.text


def test_retriever_gives_different_results_for_database_query():
    docs = load_documents(ROOT / "docs")
    retriever = LocalRetriever(chunk_documents(docs))
    auth_results = retriever.retrieve("Where is the auth token generated?", top_k=1)
    db_results = retriever.retrieve("How do I connect to the database locally?", top_k=1)
    assert auth_results[0].chunk.source_path != db_results[0].chunk.source_path
    assert db_results[0].chunk.source_path.endswith("database.md")
