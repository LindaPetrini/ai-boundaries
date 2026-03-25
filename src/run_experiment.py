"""Experiment orchestrator for the AI boundaries pilot."""

import logging
import sys
import threading
import traceback
from concurrent.futures import ThreadPoolExecutor, as_completed

from src.scenarios import get_pilot_scenarios
from src.engine import run_conversation, save_conversation, load_completed_ids

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

# Thread-safe lock for file writing and completed_ids set
_write_lock = threading.Lock()


def _run_one(
    scenario,
    scenario_idx,
    tested_model,
    user_model,
    repeat,
    conv_id,
    completed_ids,
    progress_counter,
    total_conversations,
):
    """Run a single conversation (called from thread pool)."""
    try:
        logger.info(
            f"[{progress_counter}/{total_conversations}] Running {conv_id} "
            f"(tested={tested_model}, user={user_model})"
        )
        conv = run_conversation(
            scenario=scenario,
            tested_model=tested_model,
            user_model=user_model,
            repeat=repeat,
            scenario_idx=scenario_idx,
        )
        with _write_lock:
            save_conversation(conv)
            completed_ids.add(conv.id)
        logger.info(f"Completed: {conv.id}")
        return conv_id, True, None
    except Exception as e:
        logger.error(f"FAILED {conv_id}: {type(e).__name__}: {e}")
        logger.debug(traceback.format_exc())
        return conv_id, False, str(e)


def run_pilot(max_workers: int = 8):
    """Run the full pilot experiment with concurrent conversations."""
    scenarios = get_pilot_scenarios(n_per_cell=20, seed=42)
    completed_ids = load_completed_ids()
    logger.info(f"Found {len(completed_ids)} already-completed conversations")

    tested_models = ["anthropic/claude-sonnet-4", "openai/gpt-4o"]
    total_conversations = len(scenarios) * len(tested_models) * 1  # 1 repeat for validation

    # Build task list
    tasks = []
    counter = 0
    for tested_model in tested_models:
        if "claude" in tested_model:
            user_model = "openai/gpt-4o"
        else:
            user_model = "anthropic/claude-sonnet-4"

        for scenario_idx, scenario in enumerate(scenarios):
            for repeat in range(1, 2):
                counter += 1
                model_short = tested_model.split("/")[-1].split("-")[0]
                conv_id = f"{model_short}_{scenario.domain}_{scenario.condition}_{scenario_idx:03d}_r{repeat}"

                if conv_id in completed_ids:
                    logger.info(
                        f"[{counter}/{total_conversations}] Skipping {conv_id} (already done)"
                    )
                    continue

                tasks.append((scenario, scenario_idx, tested_model, user_model, repeat, conv_id, counter))

    logger.info(f"{len(tasks)} conversations to run (of {total_conversations} total)")

    error_count = 0
    success_count = len(completed_ids)

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {}
        for scenario, scenario_idx, tested_model, user_model, repeat, conv_id, progress in tasks:
            future = executor.submit(
                _run_one,
                scenario,
                scenario_idx,
                tested_model,
                user_model,
                repeat,
                conv_id,
                completed_ids,
                progress,
                total_conversations,
            )
            futures[future] = conv_id

        for future in as_completed(futures):
            conv_id = futures[future]
            try:
                cid, ok, err = future.result()
                if ok:
                    success_count += 1
                else:
                    error_count += 1
            except Exception as e:
                error_count += 1
                logger.error(f"Unexpected error for {conv_id}: {e}")

    logger.info(
        f"Pilot complete. {success_count} conversations saved, {error_count} errors."
    )


if __name__ == "__main__":
    run_pilot()
