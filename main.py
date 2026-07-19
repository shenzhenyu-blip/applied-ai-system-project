"""Command line entry point for Applied DocuBot."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from dotenv import load_dotenv

from src.applied_docubot import AppliedDocuBot


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Applied DocuBot: grounded documentation assistant")
    parser.add_argument("--query", "-q", help="Question to ask about the local docs")
    parser.add_argument(
        "--mode",
        choices=["rag", "retrieval", "naive"],
        default="rag",
        help="System behavior to use. Default: rag",
    )
    parser.add_argument("--top-k", type=int, default=3, help="Number of snippets to retrieve")
    parser.add_argument("--docs", default="docs", help="Documentation folder to search")
    return parser.parse_args()


def main() -> int:
    load_dotenv()
    args = parse_args()

    try:
        bot = AppliedDocuBot(docs_dir=Path(args.docs))
    except Exception as exc:
        print(f"Startup error: {exc}", file=sys.stderr)
        return 1

    if args.query:
        response = bot.answer(args.query, mode=args.mode, top_k=args.top_k)
        print(response.to_markdown())
        return 0

    print("Applied DocuBot interactive mode. Type 'quit' to exit.")
    while True:
        try:
            question = input("\nAsk a docs question> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            return 0
        if question.lower() in {"quit", "exit"}:
            print("Goodbye.")
            return 0
        response = bot.answer(question, mode=args.mode, top_k=args.top_k)
        print("\n" + response.to_markdown())


if __name__ == "__main__":
    raise SystemExit(main())
