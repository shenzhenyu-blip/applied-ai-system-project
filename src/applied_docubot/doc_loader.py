"""Utilities for loading and chunking project documentation."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Iterable, List

from .types import Chunk, Document


SUPPORTED_EXTENSIONS = {".md", ".txt"}


def load_documents(docs_dir: str | Path) -> List[Document]:
    """Load Markdown and text documentation files from a directory."""
    root = Path(docs_dir)
    if not root.exists():
        raise FileNotFoundError(f"Docs directory not found: {root}")

    documents: List[Document] = []
    for path in sorted(root.rglob("*")):
        if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS:
            text = path.read_text(encoding="utf-8")
            title = _first_heading_or_filename(text, path)
            documents.append(
                Document(
                    doc_id=path.stem,
                    path=str(path.as_posix()),
                    title=title,
                    text=text.strip(),
                )
            )
    return documents


def chunk_documents(documents: Iterable[Document], max_chars: int = 650) -> List[Chunk]:
    """Split documents into heading/paragraph chunks for precise retrieval."""
    chunks: List[Chunk] = []
    for doc in documents:
        sections = _split_markdown_sections(doc.text)
        counter = 0
        for heading, section_text in sections:
            paragraphs = [p.strip() for p in re.split(r"\n\s*\n", section_text) if p.strip()]
            buffer = ""
            for paragraph in paragraphs:
                candidate = f"{buffer}\n\n{paragraph}".strip() if buffer else paragraph
                if len(candidate) <= max_chars:
                    buffer = candidate
                else:
                    if buffer:
                        chunks.append(_make_chunk(doc, heading, buffer, counter))
                        counter += 1
                    if len(paragraph) <= max_chars:
                        buffer = paragraph
                    else:
                        for piece in _fixed_size_split(paragraph, max_chars):
                            chunks.append(_make_chunk(doc, heading, piece, counter))
                            counter += 1
                        buffer = ""
            if buffer:
                chunks.append(_make_chunk(doc, heading, buffer, counter))
                counter += 1
    return chunks


def _make_chunk(doc: Document, heading: str, text: str, counter: int) -> Chunk:
    return Chunk(
        chunk_id=f"{doc.doc_id}:{counter}",
        doc_id=doc.doc_id,
        source_path=doc.path,
        heading=heading or doc.title,
        text=text.strip(),
    )


def _first_heading_or_filename(text: str, path: Path) -> str:
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("#"):
            return stripped.lstrip("#").strip()
    return path.stem.replace("_", " ").title()


def _split_markdown_sections(text: str) -> List[tuple[str, str]]:
    heading = "Overview"
    current: List[str] = []
    sections: List[tuple[str, str]] = []

    for line in text.splitlines():
        if line.strip().startswith("#"):
            if current:
                sections.append((heading, "\n".join(current).strip()))
            heading = line.lstrip("#").strip() or heading
            current = []
        else:
            current.append(line)

    if current:
        sections.append((heading, "\n".join(current).strip()))
    return [(h, body) for h, body in sections if body]


def _fixed_size_split(text: str, max_chars: int) -> List[str]:
    words = text.split()
    pieces: List[str] = []
    current: List[str] = []
    for word in words:
        candidate = " ".join(current + [word])
        if len(candidate) <= max_chars:
            current.append(word)
        else:
            if current:
                pieces.append(" ".join(current))
            current = [word]
    if current:
        pieces.append(" ".join(current))
    return pieces
