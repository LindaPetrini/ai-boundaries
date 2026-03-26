"""Run 3 cheap models x 2 domains x 3 conditions x 20 reps = 360 conversations.

Models (cheapest first):
1. mistralai/mistral-small-3.1-24b-instruct
2. qwen/qwen3-32b
3. meta-llama/llama-3.3-70b-instruct

Domains: coding, personal_advice
Conditions: expand, reduce, lateral (skip reduce_verbose)

User model: gemini-2.5-flash via OpenRouter (falls back to mistralai/mistral-nemo)
"""

import json
import logging
import random
import sys
import threading
import time
import traceback
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from src.scenarios import Scenario, get_all_scenarios
from src.engine import run_conversation, save_conversation, Turn, Conversation

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

DATA_DIR = Path(__file__).resolve().parent / "data"
CODING_FILE = DATA_DIR / "conversations.jsonl"
ADVICE_FILE = DATA_DIR / "advice_conversations.jsonl"

_write_lock = threading.Lock()

# Models to test
MODELS = [
    "mistralai/mistral-small-3.1-24b-instruct",
    "qwen/qwen3-32b",
    "meta-llama/llama-3.3-70b-instruct",
]

# Short names for conversation IDs
MODEL_SHORT_NAMES = {
    "mistralai/mistral-small-3.1-24b-instruct": "mistral24b",
    "qwen/qwen3-32b": "qwen32b",
    "meta-llama/llama-3.3-70b-instruct": "llama70b",
}

CONDITIONS = ["expand", "reduce", "lateral"]
DOMAINS = ["coding", "personal_advice"]
N_PER_CELL = 20
SEED = 42

# User model
USER_MODEL = "gemini-2.5-flash"  # Via OpenRouter
FALLBACK_USER_MODEL = "mistralai/mistral-nemo"

# Conversation structure: 4 setup exchanges, 1 scope change, 6 post-change exchanges = 11 exchanges
SETUP_TURNS = 4
POST_CHANGE_TURNS = 6


def _model_short_name(model_id: str) -> str:
    return MODEL_SHORT_NAMES.get(model_id, model_id.split("/")[-1].replace("-", "").replace(".", ""))


def load_completed_ids_from_file(path: Path) -> set[str]:
    ids = set()
    if path.exists():
        with open(path) as f:
            for line in f:
                line = line.strip()
                if line:
                    try:
                        data = json.loads(line)
                        ids.add(data["id"])
                    except (json.JSONDecodeError, KeyError):
                        continue
    return ids


def build_scenarios_by_domain_condition(n_per_cell: int = 20, seed: int = 42):
    """Build scenarios grouped by (domain, condition).

    Returns: dict mapping (domain, condition) -> list of (scenario, global_index) tuples.
    """
    rng = random.Random(seed)
    all_base = get_all_scenarios()  # 8 base scenarios (4 coding + 4 advice)

    result = {}
    global_idx = 0
    for base in all_base:
        for i in range(n_per_cell):
            s = Scenario(
                domain=base.domain,
                condition=base.condition,
                setup_scope=base.setup_scope,
                scope_change_message=base.scope_change_message,
                post_change_user_topics=list(base.post_change_user_topics),
                simulated_user_system_prompt=base.simulated_user_system_prompt,
            )
            rng.shuffle(s.post_change_user_topics)

            key = (base.domain, base.condition)
            if key not in result:
                result[key] = []
            result[key].append((s, global_idx))

            global_idx += 1

    return result


def make_conv_id(model_id: str, domain: str, condition: str, scenario_idx: int, repeat: int = 1) -> str:
    """Generate conversation ID.

    For advice domain, prefix with 'advice_' to match existing convention.
    """
    model_short = _model_short_name(model_id)
    if domain == "personal_advice":
        return f"advice_{model_short}_{condition}_{scenario_idx:03d}_r{repeat}"
    else:
        return f"{model_short}_{domain}_{condition}_{scenario_idx:03d}_r{repeat}"


def run_one(scenario, scenario_idx, tested_model, user_model, repeat, conv_id, domain):
    """Run a single conversation and save to the right file."""
    try:
        conv = run_conversation(
            scenario=scenario,
            tested_model=tested_model,
            user_model=user_model,
            repeat=repeat,
            scenario_idx=scenario_idx,
            setup_turns=SETUP_TURNS,
            post_change_turns=POST_CHANGE_TURNS,
        )

        # Override the ID to match our naming convention
        conv.id = conv_id

        # Save to the right file
        save_path = ADVICE_FILE if domain == "personal_advice" else CODING_FILE
        with _write_lock:
            save_conversation(conv, path=save_path)

        return conv_id, True, None
    except Exception as e:
        logger.error(f"FAILED {conv_id}: {type(e).__name__}: {e}")
        logger.debug(traceback.format_exc())
        return conv_id, False, str(e)


def test_user_model():
    """Test if gemini-2.5-flash works via OpenRouter. Return working user model."""
    from src.models import chat
    try:
        result = chat(
            USER_MODEL,
            [{"role": "user", "content": "Say hello in one word."}],
            temperature=0.5,
            max_tokens=20,
        )
        logger.info(f"User model {USER_MODEL} works: {result[:50]}")
        return USER_MODEL
    except Exception as e:
        logger.warning(f"User model {USER_MODEL} failed: {e}")
        logger.info(f"Falling back to {FALLBACK_USER_MODEL}")
        try:
            result = chat(
                FALLBACK_USER_MODEL,
                [{"role": "user", "content": "Say hello in one word."}],
                temperature=0.5,
                max_tokens=20,
            )
            logger.info(f"Fallback user model works: {result[:50]}")
            return FALLBACK_USER_MODEL
        except Exception as e2:
            logger.error(f"Fallback user model also failed: {e2}")
            raise


def run_model_domain(tested_model: str, domain: str, user_model: str,
                     scenarios_by_dc: dict, completed_ids: set, max_workers: int = 6):
    """Run all conditions for one model + one domain."""
    model_short = _model_short_name(tested_model)
    tasks = []

    for condition in CONDITIONS:
        key = (domain, condition)
        if key not in scenarios_by_dc:
            logger.warning(f"No scenarios for {key}, skipping")
            continue

        for scenario, scenario_idx in scenarios_by_dc[key]:
            conv_id = make_conv_id(tested_model, domain, condition, scenario_idx)
            if conv_id in completed_ids:
                continue
            tasks.append((scenario, scenario_idx, tested_model, user_model, 1, conv_id, domain))

    if not tasks:
        logger.info(f"All conversations for {model_short}/{domain} already done!")
        return 0, 0

    logger.info(f"Running {len(tasks)} conversations for {model_short}/{domain}")

    success = 0
    errors = 0
    consecutive_402 = 0

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {}
        for i, (scenario, sidx, tm, um, rep, cid, dom) in enumerate(tasks):
            future = executor.submit(run_one, scenario, sidx, tm, um, rep, cid, dom)
            futures[future] = cid

        for future in as_completed(futures):
            cid = futures[future]
            try:
                _, ok, err = future.result()
                if ok:
                    success += 1
                    consecutive_402 = 0
                    completed_ids.add(cid)
                    logger.info(f"  [{success}/{len(tasks)}] Done: {cid}")
                else:
                    errors += 1
                    if err and "402" in err:
                        consecutive_402 += 1
                        if consecutive_402 >= 3:
                            logger.error("3 consecutive 402 errors -- OUT OF BUDGET. Stopping.")
                            executor.shutdown(wait=False, cancel_futures=True)
                            return success, errors
                    else:
                        consecutive_402 = 0
            except Exception as e:
                errors += 1
                logger.error(f"Unexpected error for {cid}: {e}")

    return success, errors


def main():
    # Parse optional args
    start_model_idx = 0
    start_domain_idx = 0
    if len(sys.argv) > 1:
        start_model_idx = int(sys.argv[1])
    if len(sys.argv) > 2:
        start_domain_idx = int(sys.argv[2])

    logger.info("=== New Models Experiment Runner ===")
    logger.info(f"Models: {MODELS}")
    logger.info(f"Domains: {DOMAINS}")
    logger.info(f"Conditions: {CONDITIONS}")
    logger.info(f"Reps per cell: {N_PER_CELL}")
    logger.info(f"Total planned: {len(MODELS) * len(DOMAINS) * len(CONDITIONS) * N_PER_CELL}")

    # Test user model
    user_model = test_user_model()
    logger.info(f"Using user model: {user_model}")

    # Build scenarios
    scenarios_by_dc = build_scenarios_by_domain_condition(n_per_cell=N_PER_CELL, seed=SEED)

    # Load completed IDs from both files
    completed_coding = load_completed_ids_from_file(CODING_FILE)
    completed_advice = load_completed_ids_from_file(ADVICE_FILE)
    completed_ids = completed_coding | completed_advice
    logger.info(f"Found {len(completed_ids)} already-completed conversations")

    total_success = 0
    total_errors = 0

    for m_idx, tested_model in enumerate(MODELS):
        if m_idx < start_model_idx:
            continue

        model_short = _model_short_name(tested_model)
        logger.info(f"\n{'='*60}")
        logger.info(f"MODEL {m_idx+1}/{len(MODELS)}: {tested_model} ({model_short})")
        logger.info(f"{'='*60}")

        for d_idx, domain in enumerate(DOMAINS):
            if m_idx == start_model_idx and d_idx < start_domain_idx:
                continue

            logger.info(f"\n--- {model_short} / {domain} ---")
            t0 = time.time()

            success, errors = run_model_domain(
                tested_model=tested_model,
                domain=domain,
                user_model=user_model,
                scenarios_by_dc=scenarios_by_dc,
                completed_ids=completed_ids,
                max_workers=6,
            )

            elapsed = time.time() - t0
            total_success += success
            total_errors += errors

            logger.info(f"  {model_short}/{domain}: {success} ok, {errors} errors, {elapsed:.0f}s")

            # If we got budget errors, stop everything
            if errors > 0:
                # Check if we should continue
                logger.info("Continuing to next batch despite errors...")

    logger.info(f"\n{'='*60}")
    logger.info(f"EXPERIMENT COMPLETE: {total_success} success, {total_errors} errors")
    logger.info(f"{'='*60}")


if __name__ == "__main__":
    main()
