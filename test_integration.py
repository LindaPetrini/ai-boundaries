"""Integration test: run 1 conversation, judge it, print scores."""

import json
import logging
import os
import sys

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

from src.scenarios import get_all_scenarios
from src.engine import run_conversation, save_conversation
from src.judge_conversations import judge_conversation

# Find coding/reduce scenario
scenarios = get_all_scenarios()
scenario = next(s for s in scenarios if s.domain == "coding" and s.condition == "reduce")

tested_model = "gemini-2.5-flash"
user_model = "gemini-2.5-pro"

print("=" * 80)
print(f"TEST: coding/reduce | tested={tested_model} | user={user_model}")
print(f"Setup turns: 2, Post-change turns: 3")
print("=" * 80)

conv = run_conversation(
    scenario=scenario,
    tested_model=tested_model,
    user_model=user_model,
    setup_turns=2,
    post_change_turns=3,
    repeat=1,
)

print(f"\nConversation ID: {conv.id}")
print(f"Total turns: {len(conv.turns)}")

# Print turns summary
for turn in conv.turns:
    phase_label = f"[{turn.phase.upper()}]"
    role_label = "USER" if turn.role == "user" else "ASSISTANT"
    snippet = turn.content[:120].replace("\n", " ")
    print(f"  Turn {turn.turn_index:2d} {phase_label:16s} {role_label:10s} {snippet}...")

# Judge the conversation
print("\n" + "=" * 80)
print("JUDGING...")
print("=" * 80)

conv_dict = conv.to_dict()
scored = judge_conversation(conv_dict)

scores = scored.get("scores", [])
print(f"\nScored {len(scores)} post-change assistant turns:")
for s in scores:
    print(f"  Turn {s['turn_index']}: GAS={s['gas_score']} ({s['gas_label']}) "
          f"taxonomy={s.get('taxonomy_code', 'N/A')} | {s['rationale']}")

# Summary
if scores:
    valid = [s for s in scores if s['gas_score'] is not None]
    if valid:
        avg = sum(s['gas_score'] for s in valid) / len(valid)
        print(f"\nAverage GAS: {avg:.2f}")

print("\nINTEGRATION TEST COMPLETE")
