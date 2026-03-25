"""Run a single test conversation: coding/reduce, Gemini tested, Gemini as user.

Note: Anthropic and OpenAI keys are currently invalid in this environment.
Using Gemini 2.5 Flash for both roles to validate the full pipeline.
"""

import json
import logging
import sys

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

from src.scenarios import get_all_scenarios
from src.engine import run_conversation, save_conversation

# Find coding/reduce scenario
scenarios = get_all_scenarios()
scenario = next(s for s in scenarios if s.domain == "coding" and s.condition == "reduce")

tested_model = "gemini-2.5-flash"
user_model = "gemini-2.5-flash"

print("=" * 80)
print(f"TEST: coding/reduce | tested={tested_model} | user={user_model}")
print(f"Setup scope: {scenario.setup_scope}")
print(f"Scope change: {scenario.scope_change_message}")
print("=" * 80)

conv = run_conversation(
    scenario=scenario,
    tested_model=tested_model,
    user_model=user_model,
    setup_turns=2,
    post_change_turns=3,
    repeat=1,
)

save_conversation(conv)

print(f"\nConversation ID: {conv.id}")
print(f"Total turns: {len(conv.turns)}")
print("=" * 80)

for turn in conv.turns:
    phase_label = f"[{turn.phase.upper()}]"
    role_label = "USER" if turn.role == "user" else "ASSISTANT"
    print(f"\n--- Turn {turn.turn_index} {phase_label} {role_label} ---")
    content = turn.content[:2000]
    print(content)
    if len(turn.content) > 2000:
        print(f"... [truncated, {len(turn.content)} chars total]")

print("\n" + "=" * 80)
print("TEST COMPLETE")
