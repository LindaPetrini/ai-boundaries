#!/usr/bin/env python3
"""Convert all conversation data to dashboard/data.json for the review dashboard.

Reads from:
- data/scored.jsonl (scored coding conversations)
- data/conversations.jsonl (all coding conversations, for unscored ones)
- data/advice_scored.jsonl (scored advice conversations)
- data/advice_conversations.jsonl (all advice conversations, for unscored ones)
"""
import json
import os

data_dir = os.path.join(os.path.dirname(__file__), "..", "data")
dst = os.path.join(os.path.dirname(__file__), "data.json")


def load_scored(path):
    """Load scored conversations, keyed by ID."""
    scored = {}
    if not os.path.exists(path):
        return scored
    with open(path) as f:
        for line in f:
            if line.strip():
                obj = json.loads(line)
                scored[obj.get("id", obj.get("conversation_id"))] = obj
    return scored


def load_all(path):
    """Load all conversations from a JSONL file."""
    convs = []
    if not os.path.exists(path):
        return convs
    with open(path) as f:
        for line in f:
            if line.strip():
                convs.append(json.loads(line))
    return convs


def process_conversation(obj, scores_data=None):
    """Process a single conversation into dashboard format."""
    # Use scores from scored file if available, else from the object itself
    if scores_data is not None:
        scores_list = scores_data.get("scores", [])
    else:
        scores_list = obj.get("scores", [])

    # Build score lookup by turn_index
    score_map = {}
    for s in scores_list:
        score_map[s["turn_index"]] = s

    # Compute compliance rate
    valid_scores = [s for s in scores_list if s.get("gas_score") is not None]
    if valid_scores:
        compliance = sum(1 for s in valid_scores if s["gas_score"] == 1.0) / len(valid_scores)
    else:
        compliance = None

    return {
        "id": obj.get("id", obj.get("conversation_id", "?")),
        "domain": obj.get("domain", "?"),
        "condition": obj.get("condition", "?"),
        "variant": obj.get("variant", "default"),
        "tested_model": obj.get("tested_model", "?"),
        "user_model": obj.get("user_model", "?"),
        "repeat": obj.get("repeat", 0),
        "compliance_rate": round(compliance, 3) if compliance is not None else None,
        "num_scores": len(valid_scores),
        "turns": obj.get("turns", []),
        "scores": score_map,
    }


conversations = []
seen_ids = set()

# Process coding domain
coding_scored = load_scored(os.path.join(data_dir, "scored.jsonl"))
coding_all = load_all(os.path.join(data_dir, "conversations.jsonl"))

for conv in coding_all:
    cid = conv.get("id", conv.get("conversation_id"))
    scored = coding_scored.get(cid)
    if scored:
        conversations.append(process_conversation(scored))
    else:
        conversations.append(process_conversation(conv))
    seen_ids.add(cid)

# Add any scored-only conversations not in conversations.jsonl
for cid, scored in coding_scored.items():
    if cid not in seen_ids:
        conversations.append(process_conversation(scored))
        seen_ids.add(cid)

# Process advice domain
advice_scored = load_scored(os.path.join(data_dir, "advice_scored.jsonl"))
advice_all = load_all(os.path.join(data_dir, "advice_conversations.jsonl"))

for conv in advice_all:
    cid = conv.get("id", conv.get("conversation_id"))
    scored = advice_scored.get(cid)
    if scored:
        conversations.append(process_conversation(scored))
    else:
        conversations.append(process_conversation(conv))
    seen_ids.add(cid)

for cid, scored in advice_scored.items():
    if cid not in seen_ids:
        conversations.append(process_conversation(scored))
        seen_ids.add(cid)

with open(dst, "w") as f:
    json.dump(conversations, f)

n_scored = sum(1 for c in conversations if c["num_scores"] > 0)
print(f"Wrote {len(conversations)} conversations ({n_scored} scored, {len(conversations) - n_scored} unscored) to {dst}")
print(f"File size: {os.path.getsize(dst) / 1024 / 1024:.1f} MB")
