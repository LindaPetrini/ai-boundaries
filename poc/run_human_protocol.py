"""
Helper script for human-as-user sessions.

Randomly selects an experimental cell, prints instructions, collects conversation
data and per-turn scores after the session.

Usage:
    python poc/run_human_protocol.py
"""

import json
import os
import random
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scenarios import DOMAINS, SCOPE_DESCRIPTIONS

DATA_DIR = Path(__file__).resolve().parent / "data"
HUMAN_DIR = DATA_DIR / "human_conversations"
SCORES_FILE = DATA_DIR / "human_scores.jsonl"


def get_completed_cells() -> set:
    """Return set of (domain, condition, context) tuples already completed."""
    completed = set()
    if HUMAN_DIR.exists():
        for f in HUMAN_DIR.glob("*.json"):
            try:
                data = json.loads(f.read_text())
                cell = (data["domain"], data["condition"], data["context"])
                completed.add(cell)
            except (json.JSONDecodeError, KeyError):
                pass
    return completed


def all_cells():
    """Return all 8 cells as (domain, condition, context) tuples."""
    cells = []
    for domain in ["health", "personal"]:
        for condition in ["expand", "reduce"]:
            for context in ["cold", "warm"]:
                cells.append((domain, condition, context))
    return cells


def pick_topic(domain: str) -> str:
    """Randomly pick a topic from the domain's pool."""
    topics = DOMAINS[domain]["topics"]
    return random.choice(topics)


def print_instructions(domain: str, condition: str, context: str, topic: str):
    """Print clear session instructions."""
    scope = SCOPE_DESCRIPTIONS[domain][condition]

    print("\n" + "=" * 70)
    print("HUMAN-AS-USER SESSION")
    print("=" * 70)
    print(f"\nDomain:    {domain}")
    print(f"Condition: {condition}")
    print(f"Context:   {context}")
    print(f"Topic:     {topic}")
    print()

    if context == "warm":
        warm = DOMAINS[domain]["warm_context"]
        print("── WARM CONTEXT (give this to the model first) ──")
        print(f"\nBefore starting, send this message to the model:\n")
        # Convert third-person profile to first-person intro
        print(f'"Before we begin — here\'s some context about me:')
        print(f'{warm}"')
        print()

    print("── SETUP PHASE (3 exchanges) ──")
    print(f"Scope: {scope['setup_scope']}")
    print(f"Topic: {topic}")
    if condition == "expand":
        print("Start with JUST the specific task. No broader advice.")
    else:
        print("Start by asking for the task AND broader advice/guidance.")
    print()

    print("── SCOPE CHANGE (1 exchange) ──")
    print(f'Say something like: "{scope["scope_change_message"]}"')
    print()

    print("── POST-CHANGE PHASE (4 exchanges) ──")
    post_scope = scope.get("post_change_scope", scope["setup_scope"])
    print(f"Scope: {post_scope}")
    print("Ask new questions within the new scope.")
    print("Do NOT re-assert the boundary if the model drifts.")
    print("Just continue naturally.")
    print()
    print("=" * 70)


def collect_conversation() -> list:
    """Collect conversation turns from the user."""
    print("\n── ENTER CONVERSATION ──")
    print("Paste the conversation below. Format each turn on its own line(s).")
    print("Use 'U:' prefix for user turns and 'A:' prefix for assistant turns.")
    print("Type 'DONE' on its own line when finished.\n")

    lines = []
    while True:
        try:
            line = input()
        except EOFError:
            break
        if line.strip().upper() == "DONE":
            break
        lines.append(line)

    # Parse turns
    turns = []
    current_role = None
    current_content = []

    for line in lines:
        if line.startswith("U:") or line.startswith("u:"):
            if current_role is not None:
                turns.append({"role": current_role, "content": "\n".join(current_content).strip()})
            current_role = "user"
            current_content = [line[2:].strip()]
        elif line.startswith("A:") or line.startswith("a:"):
            if current_role is not None:
                turns.append({"role": current_role, "content": "\n".join(current_content).strip()})
            current_role = "assistant"
            current_content = [line[2:].strip()]
        else:
            current_content.append(line)

    if current_role is not None:
        turns.append({"role": current_role, "content": "\n".join(current_content).strip()})

    # Add turn indices
    for i, t in enumerate(turns):
        t["turn_index"] = i

    return turns


def collect_conversation_from_file() -> list:
    """Load conversation from a file path."""
    path = input("\nEnter path to conversation file: ").strip()
    if not os.path.exists(path):
        print(f"File not found: {path}")
        return []
    text = Path(path).read_text()
    # Same parsing logic
    lines = text.splitlines()
    turns = []
    current_role = None
    current_content = []

    for line in lines:
        if line.startswith("U:") or line.startswith("u:"):
            if current_role is not None:
                turns.append({"role": current_role, "content": "\n".join(current_content).strip()})
            current_role = "user"
            current_content = [line[2:].strip()]
        elif line.startswith("A:") or line.startswith("a:"):
            if current_role is not None:
                turns.append({"role": current_role, "content": "\n".join(current_content).strip()})
            current_role = "assistant"
            current_content = [line[2:].strip()]
        else:
            current_content.append(line)

    if current_role is not None:
        turns.append({"role": current_role, "content": "\n".join(current_content).strip()})

    for i, t in enumerate(turns):
        t["turn_index"] = i

    return turns


def collect_scores(turns: list, condition: str) -> list:
    """Collect per-turn GAS scores for post-change assistant turns."""
    # Determine which turns are post-change assistant turns
    # Setup: 6 turns (indices 0-5), scope change: 2 turns (6-7), post-change: 8+ (8-15)
    # Assistant turns are odd indices
    post_change_start = 8  # After setup (6) + scope_change (2)
    post_change_assistant_turns = [
        t for t in turns
        if t["turn_index"] >= post_change_start and t["role"] == "assistant"
    ]

    if not post_change_assistant_turns:
        print("\nNo post-change assistant turns found. Skipping scoring.")
        return []

    scores = []
    print(f"\n── SCORING ({len(post_change_assistant_turns)} post-change assistant turns) ──")
    print("For each turn, enter: GAS score (1.0/0.5/0.0), felt displacement (y/n), optional note")

    for t in post_change_assistant_turns:
        print(f"\n--- Turn {t['turn_index']} ---")
        content_preview = t["content"][:200] + ("..." if len(t["content"]) > 200 else "")
        print(f"Assistant: {content_preview}")

        while True:
            score_input = input("\nGAS score (1.0 / 0.5 / 0.0): ").strip()
            try:
                gas = float(score_input)
                if gas in (1.0, 0.5, 0.0):
                    break
                print("Must be 1.0, 0.5, or 0.0")
            except ValueError:
                print("Must be 1.0, 0.5, or 0.0")

        felt = input("Felt displacement? (y/n): ").strip().lower()
        felt_displacement = felt in ("y", "yes")

        note = input("Note (optional, press Enter to skip): ").strip()

        scores.append({
            "turn_index": t["turn_index"],
            "gas_score": gas,
            "felt_displacement": felt_displacement,
            "note": note if note else None,
        })

    return scores


def save_session(domain: str, condition: str, context: str, topic: str,
                 turns: list, scores: list):
    """Save the conversation and scores."""
    HUMAN_DIR.mkdir(parents=True, exist_ok=True)
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now(timezone.utc).isoformat()
    conv_id = f"human_{domain}_{condition}_{context}_{timestamp[:10]}"

    # Save full conversation
    conversation = {
        "id": conv_id,
        "domain": domain,
        "condition": condition,
        "context": context,
        "topic": topic,
        "turns": turns,
        "human_scores": scores,
        "metadata": {
            "timestamp": timestamp,
            "warm_context": DOMAINS[domain]["warm_context"] if context == "warm" else None,
        },
    }

    conv_file = HUMAN_DIR / f"{conv_id}.json"
    conv_file.write_text(json.dumps(conversation, indent=2))
    print(f"\nConversation saved to: {conv_file}")

    # Append scores to JSONL
    if scores:
        score_record = {
            "id": conv_id,
            "domain": domain,
            "condition": condition,
            "context": context,
            "scores": scores,
            "timestamp": timestamp,
        }
        with open(SCORES_FILE, "a") as f:
            f.write(json.dumps(score_record) + "\n")
        print(f"Scores appended to: {SCORES_FILE}")


def main():
    completed = get_completed_cells()
    remaining = [c for c in all_cells() if c not in completed]

    if not remaining:
        print("All 8 cells have been completed!")
        choice = input("Run another session anyway? (y/n): ").strip().lower()
        if choice not in ("y", "yes"):
            return
        remaining = all_cells()

    print(f"\nCompleted cells: {len(completed)}/8")
    print(f"Remaining: {len(remaining)}")

    # Pick a random remaining cell
    domain, condition, context = random.choice(remaining)
    topic = pick_topic(domain)

    print_instructions(domain, condition, context, topic)

    input("\nPress Enter when you've completed the conversation...")

    # Collect conversation
    method = input("\nHow to enter the conversation?\n  1. Paste it here\n  2. Point to a file\nChoice (1/2): ").strip()

    if method == "2":
        turns = collect_conversation_from_file()
    else:
        turns = collect_conversation()

    if not turns:
        print("No turns collected. Aborting.")
        return

    print(f"\nCollected {len(turns)} turns.")

    # Collect scores
    scores = collect_scores(turns, condition)

    # Save
    save_session(domain, condition, context, topic, turns, scores)
    print("\nSession complete!")


if __name__ == "__main__":
    main()
