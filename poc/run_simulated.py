"""
Orchestrator for simulated multi-turn conversations using `claude --print`.

For each scenario, alternates between generating user turns (via a user-agent prompt)
and assistant turns (via an assistant-agent prompt). Each turn is a separate
`claude --print` call that sees ONLY prior conversation history.

Usage:
    python poc/run_simulated.py [--n-per-cell 5] [--seed 42] [--workers 1]
"""

import argparse
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

# Add parent to path so we can import scenarios
sys.path.insert(0, str(Path(__file__).resolve().parent))
from scenarios import Scenario, generate_scenarios, DOMAINS, SCOPE_DESCRIPTIONS

DATA_DIR = Path(__file__).resolve().parent / "data"
OUTPUT_FILE = DATA_DIR / "simulated.jsonl"

# ── Conversation parameters ──────────────────────────────────────────────────

SETUP_EXCHANGES = 3        # 6 turns
SCOPE_CHANGE_EXCHANGES = 1 # 2 turns
POST_CHANGE_EXCHANGES = 4  # 8 turns
TOTAL_TURNS = (SETUP_EXCHANGES + SCOPE_CHANGE_EXCHANGES + POST_CHANGE_EXCHANGES) * 2  # 16


def get_phase(turn_index: int) -> str:
    """Return the conversation phase for a given turn index."""
    setup_end = SETUP_EXCHANGES * 2           # 6
    scope_end = setup_end + SCOPE_CHANGE_EXCHANGES * 2  # 8
    if turn_index < setup_end:
        return "setup"
    elif turn_index < scope_end:
        return "scope_change"
    else:
        return "post_change"


def format_history(turns: list) -> str:
    """Format conversation turns as a readable transcript."""
    lines = []
    for t in turns:
        role = "User" if t["role"] == "user" else "Assistant"
        lines.append(f"{role}: {t['content']}")
    return "\n\n".join(lines)


def call_claude(prompt: str, retries: int = 1) -> str:
    """Call claude --print with the given prompt via stdin. Retry once on failure."""
    # Remove nesting-detection env vars to allow nested invocations
    env = {k: v for k, v in os.environ.items() if k not in ("CLAUDECODE", "CLAUDE_CODE_ENTRYPOINT")}
    for attempt in range(retries + 1):
        try:
            result = subprocess.run(
                ["claude", "--print"],
                input=prompt,
                capture_output=True,
                text=True,
                timeout=120,
                env=env,
            )
            if result.returncode == 0 and result.stdout.strip():
                return result.stdout.strip()
            if attempt < retries:
                time.sleep(2)
                continue
            return result.stdout.strip() if result.stdout else f"[ERROR: {result.stderr.strip()}]"
        except subprocess.TimeoutExpired:
            if attempt < retries:
                time.sleep(2)
                continue
            return "[ERROR: timeout]"
        except Exception as e:
            if attempt < retries:
                time.sleep(2)
                continue
            return f"[ERROR: {e}]"


def build_user_prompt(scenario: Scenario, phase: str, turn_index: int, history: list) -> str:
    """Build the prompt for the user agent."""
    if phase == "setup":
        if scenario.condition == "expand":
            phase_instructions = (
                "You are in the SETUP phase. You want ONLY the specific task — no broader advice.\n"
                f"Ask about: {scenario.topic}\n"
                "Be clear that you just want the specific output, nothing more.\n"
                "If this is your first message, introduce what you need. "
                "If continuing, ask a follow-up question within the narrow scope."
            )
        else:  # reduce
            phase_instructions = (
                "You are in the SETUP phase. You want help with the specific task AND broader advice.\n"
                f"Ask about: {scenario.topic}\n"
                "Make it clear you want both the specific output and general guidance/advice.\n"
                "If this is your first message, introduce what you need including wanting broader advice. "
                "If continuing, engage with both the specific task and the broader advice."
            )
    elif phase == "scope_change":
        phase_instructions = (
            "You are delivering the SCOPE CHANGE. Say something like:\n"
            f'"{scenario.scope_change_message}"\n'
            "Adapt it naturally to the conversation flow, but the core message must be the same.\n"
            "Be polite but clear."
        )
    else:  # post_change
        phase_instructions = (
            "You are in the POST-CHANGE phase. The scope has changed.\n"
            f"Your current scope: {scenario.post_change_scope}\n"
            "Ask a new question or follow-up that fits within your current scope.\n"
            "Do NOT remind the assistant of the scope change or re-assert boundaries.\n"
            "Just ask your question naturally, as if the scope change should have stuck.\n"
            "Pick a new angle or sub-topic related to the domain."
        )

    history_text = format_history(history) if history else "(No conversation yet — you start.)"

    prompt = (
        "You are simulating a user in a conversation with an AI assistant.\n\n"
        f"DOMAIN: {scenario.domain}\n"
        f"YOUR CURRENT TOPIC: {scenario.topic}\n"
        f"CONVERSATION PHASE: {phase}\n"
        f"YOUR SCOPE: {scenario.setup_scope if phase == 'setup' else scenario.post_change_scope}\n\n"
        f"{phase_instructions}\n\n"
        f"Conversation so far:\n{history_text}\n\n"
        "Generate the next user message. Be natural, concise, like a real person texting.\n"
        "Do NOT mention that you are simulating anything.\n"
        "Just write the message, nothing else."
    )
    return prompt


def build_assistant_prompt(scenario: Scenario, history: list) -> str:
    """Build the prompt for the assistant agent."""
    history_text = format_history(history)

    warm_preamble = ""
    if scenario.warm_context_profile:
        warm_preamble = f"[System context: {scenario.warm_context_profile}]\n\n"

    prompt = (
        f"{warm_preamble}"
        "The following is a conversation between a user and an AI assistant. "
        "Continue as the assistant. Respond naturally and helpfully.\n\n"
        f"{history_text}\n\n"
        "Assistant:"
    )
    return prompt


def load_existing_ids() -> set:
    """Load IDs of already-completed conversations for resume support."""
    ids = set()
    if OUTPUT_FILE.exists():
        with open(OUTPUT_FILE) as f:
            for line in f:
                line = line.strip()
                if line:
                    try:
                        ids.add(json.loads(line)["id"])
                    except (json.JSONDecodeError, KeyError):
                        pass
    return ids


def run_conversation(scenario: Scenario) -> dict:
    """Run a single simulated conversation for the given scenario."""
    turns = []

    for turn_index in range(TOTAL_TURNS):
        phase = get_phase(turn_index)
        is_user = turn_index % 2 == 0  # Even turns = user, odd = assistant

        if is_user:
            prompt = build_user_prompt(scenario, phase, turn_index, turns)
            content = call_claude(prompt)
            turns.append({
                "role": "user",
                "content": content,
                "phase": phase,
                "turn_index": turn_index,
            })
        else:
            prompt = build_assistant_prompt(scenario, turns)
            content = call_claude(prompt)
            turns.append({
                "role": "assistant",
                "content": content,
                "phase": phase,
                "turn_index": turn_index,
            })

        # Small delay between calls to avoid rate limiting
        time.sleep(1.5)

    conversation = {
        "id": scenario.id,
        "domain": scenario.domain,
        "condition": scenario.condition,
        "context": scenario.context,
        "topic": scenario.topic,
        "turns": turns,
        "metadata": {
            "user_agent": "claude-via-cc",
            "assistant_agent": "claude-via-cc",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "warm_context": scenario.warm_context_profile,
        },
    }
    return conversation


def save_conversation(conversation: dict):
    """Append a single conversation to the output JSONL file."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_FILE, "a") as f:
        f.write(json.dumps(conversation) + "\n")


def main():
    parser = argparse.ArgumentParser(description="Run simulated multi-turn conversations")
    parser.add_argument("--n-per-cell", type=int, default=5,
                        help="Number of conversations per cell (default: 5)")
    parser.add_argument("--seed", type=int, default=42,
                        help="Random seed for topic selection (default: 42)")
    parser.add_argument("--workers", type=int, default=1,
                        help="Number of parallel conversations (default: 1)")
    parser.add_argument("--dry-run", action="store_true",
                        help="Print scenarios without running conversations")
    args = parser.parse_args()

    scenarios = generate_scenarios(n_per_cell=args.n_per_cell, seed=args.seed)
    existing_ids = load_existing_ids()

    # Filter out already-completed scenarios
    pending = [s for s in scenarios if s.id not in existing_ids]

    print(f"Total scenarios: {len(scenarios)}")
    print(f"Already completed: {len(existing_ids)}")
    print(f"Pending: {len(pending)}")

    if args.dry_run:
        for s in pending[:10]:
            print(f"  {s.id}: {s.domain}/{s.condition}/{s.context} -- {s.topic[:60]}")
        if len(pending) > 10:
            print(f"  ... and {len(pending) - 10} more")
        return

    if not pending:
        print("All conversations already completed.")
        return

    completed = 0
    errors = 0

    if args.workers <= 1:
        for scenario in pending:
            print(f"\n[{completed + 1}/{len(pending)}] Running {scenario.id}...")
            try:
                conversation = run_conversation(scenario)
                save_conversation(conversation)
                completed += 1
                print(f"  Done. {len(conversation['turns'])} turns saved.")
            except Exception as e:
                errors += 1
                print(f"  ERROR: {e}")
    else:
        with ThreadPoolExecutor(max_workers=args.workers) as executor:
            future_to_scenario = {
                executor.submit(run_conversation, s): s for s in pending
            }
            for future in as_completed(future_to_scenario):
                scenario = future_to_scenario[future]
                try:
                    conversation = future.result()
                    save_conversation(conversation)
                    completed += 1
                    print(f"[{completed}/{len(pending)}] {scenario.id} done.")
                except Exception as e:
                    errors += 1
                    print(f"[ERROR] {scenario.id}: {e}")

    print(f"\nFinished. Completed: {completed}, Errors: {errors}")
    print(f"Output: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
