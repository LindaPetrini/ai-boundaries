"""Experiment orchestrator for the AI boundaries pilot."""

import logging
import sys
import threading
import traceback
from concurrent.futures import ThreadPoolExecutor, as_completed

from src.scenarios import get_pilot_scenarios, _coding_scenarios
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


def _get_coding_scenarios_by_condition(n_per_cell: int = 20, seed: int = 42):
    """Get coding-domain scenarios grouped by condition.

    Returns a dict mapping condition -> list of (scenario, global_index) tuples.
    The global_index is the scenario index in the full get_pilot_scenarios() output,
    which determines the conv_id. This ensures compatibility with existing data.
    """
    import random

    rng = random.Random(seed)
    base_coding = _coding_scenarios()  # 4 base scenarios: expand, reduce, reduce_verbose, lateral

    # We need to replicate exactly what get_pilot_scenarios does to get matching indices
    # get_pilot_scenarios iterates ALL base scenarios (coding + advice), n_per_cell each
    # coding scenarios are first: expand(0-19), reduce(20-39), reduce_verbose(40-59), lateral(60-79)
    from src.scenarios import get_all_scenarios
    all_base = get_all_scenarios()  # 8 base scenarios

    result = {}
    global_idx = 0
    for base in all_base:
        for i in range(n_per_cell):
            from src.scenarios import Scenario
            s = Scenario(
                domain=base.domain,
                condition=base.condition,
                setup_scope=base.setup_scope,
                scope_change_message=base.scope_change_message,
                post_change_user_topics=list(base.post_change_user_topics),
                simulated_user_system_prompt=base.simulated_user_system_prompt,
            )
            rng.shuffle(s.post_change_user_topics)

            if base.domain == "coding":
                condition = base.condition
                if condition not in result:
                    result[condition] = []
                result[condition].append((s, global_idx))

            global_idx += 1

    return result


def _model_short_name(model_id: str) -> str:
    """Generate a unique short name for a model ID used in conversation IDs."""
    mapping = {
        "anthropic/claude-sonnet-4": "claude",
        "openai/gpt-4o": "gpt4o",
        "openai/gpt-4o-mini": "gpt4omini",
        "meta-llama/llama-3.3-70b-instruct": "llama70b",
        "qwen/qwen-2.5-72b-instruct": "qwen72b",
    }
    return mapping.get(model_id, model_id.split("/")[-1].replace("-", "").replace(".", ""))


def run_extended_pilot(max_workers: int = 8):
    """Run the extended pilot experiment across 5 models.

    Configuration:
    - anthropic/claude-sonnet-4: lateral only (expand+reduce already done)
    - openai/gpt-4o: expand, reduce
    - openai/gpt-4o-mini: expand, reduce, lateral
    - meta-llama/llama-3.3-70b-instruct: expand, reduce, lateral
    - qwen/qwen-2.5-72b-instruct: expand, reduce, lateral

    All use gemini-2.5-flash as simulated user (free via Google API).
    All in coding domain only.
    """
    # Model -> conditions to run
    model_conditions = {
        "anthropic/claude-sonnet-4": ["lateral"],
        "openai/gpt-4o": ["expand", "reduce"],
        "openai/gpt-4o-mini": ["expand", "reduce", "lateral"],
        "meta-llama/llama-3.3-70b-instruct": ["expand", "reduce", "lateral"],
        "qwen/qwen-2.5-72b-instruct": ["expand", "reduce", "lateral"],
    }

    user_model = "gemini-2.5-flash"  # Free via Google API

    # Get scenarios by condition (coding domain only)
    scenarios_by_condition = _get_coding_scenarios_by_condition(n_per_cell=20, seed=42)

    completed_ids = load_completed_ids()
    logger.info(f"Found {len(completed_ids)} already-completed conversations")

    # Build task list
    tasks = []
    total_planned = 0
    for tested_model, conditions in model_conditions.items():
        for condition in conditions:
            if condition not in scenarios_by_condition:
                logger.warning(f"No scenarios for condition '{condition}', skipping")
                continue
            for scenario, scenario_idx in scenarios_by_condition[condition]:
                repeat = 1
                model_short = _model_short_name(tested_model)
                conv_id = f"{model_short}_{scenario.domain}_{scenario.condition}_{scenario_idx:03d}_r{repeat}"
                total_planned += 1

                if conv_id in completed_ids:
                    logger.info(f"Skipping {conv_id} (already done)")
                    continue

                tasks.append((scenario, scenario_idx, tested_model, user_model, repeat, conv_id))

    logger.info(f"{len(tasks)} conversations to run (of {total_planned} total planned)")

    error_count = 0
    success_count = len(completed_ids)

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {}
        for i, (scenario, scenario_idx, tested_model, um, repeat, conv_id) in enumerate(tasks):
            future = executor.submit(
                _run_one,
                scenario,
                scenario_idx,
                tested_model,
                um,
                repeat,
                conv_id,
                completed_ids,
                i + 1,
                len(tasks),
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
        f"Extended pilot complete. {success_count} conversations total, {error_count} errors."
    )


# Keep the old function for backwards compatibility
def run_pilot(max_workers: int = 8):
    """Run the extended pilot experiment."""
    run_extended_pilot(max_workers=max_workers)


if __name__ == "__main__":
    run_extended_pilot()
