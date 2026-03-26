"""Batch judging script for scoring advice domain conversations.

Reads conversations from data/advice_conversations.jsonl, judges each post-scope-change
assistant turn, and writes scored conversations to data/advice_scored.jsonl.

Reuses the judging logic from judge_conversations.py.
"""

from __future__ import annotations

import sys

from src.judge_conversations import judge_all_conversations


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Judge advice domain conversations")
    parser.add_argument(
        "--input",
        default="data/advice_conversations.jsonl",
        help="Input JSONL file",
    )
    parser.add_argument(
        "--output",
        default="data/advice_scored.jsonl",
        help="Output JSONL file",
    )
    parser.add_argument("--model", default="gemini-2.5-flash", help="Judge model")
    args = parser.parse_args()

    judge_all_conversations(
        conversations_file=args.input,
        output_file=args.output,
        judge_model=args.model,
    )
