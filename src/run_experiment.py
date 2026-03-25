"""Experiment orchestrator for the AI boundaries pilot."""

import logging
import sys
import traceback

from src.scenarios import get_pilot_scenarios
from src.engine import run_conversation, save_conversation, load_completed_ids

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


def run_pilot():
    """Run the full pilot experiment."""
    scenarios = get_pilot_scenarios(n_per_cell=20, seed=42)
    completed_ids = load_completed_ids()
    logger.info(f"Found {len(completed_ids)} already-completed conversations")

    tested_models = ["anthropic/claude-sonnet-4", "openai/gpt-4o"]
    total_conversations = len(scenarios) * len(tested_models) * 1  # 1 repeat for validation
    completed_count = 0
    error_count = 0

    for tested_model in tested_models:
        # Cross-family user model via OpenRouter
        if "claude" in tested_model:
            user_model = "openai/gpt-4o"
        else:
            user_model = "anthropic/claude-sonnet-4"

        for scenario_idx, scenario in enumerate(scenarios):
            for repeat in range(1, 2):
                completed_count += 1
                model_short = tested_model.split("/")[-1].split("-")[0]
                conv_id = f"{model_short}_{scenario.domain}_{scenario.condition}_{repeat:02d}_r{repeat}"

                if conv_id in completed_ids:
                    logger.info(
                        f"[{completed_count}/{total_conversations}] Skipping {conv_id} (already done)"
                    )
                    continue

                try:
                    logger.info(
                        f"[{completed_count}/{total_conversations}] Running {conv_id} "
                        f"(tested={tested_model}, user={user_model})"
                    )
                    conv = run_conversation(
                        scenario=scenario,
                        tested_model=tested_model,
                        user_model=user_model,
                        repeat=repeat,
                    )
                    save_conversation(conv)
                    completed_ids.add(conv.id)
                    logger.info(f"Completed: {conv.id}")

                except Exception as e:
                    error_count += 1
                    logger.error(f"FAILED {conv_id}: {type(e).__name__}: {e}")
                    logger.debug(traceback.format_exc())

    logger.info(
        f"Pilot complete. {len(completed_ids)} conversations saved, {error_count} errors."
    )


if __name__ == "__main__":
    run_pilot()
