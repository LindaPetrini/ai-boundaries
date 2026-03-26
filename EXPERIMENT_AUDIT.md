# Experiment Audit: AI Goal Displacement

**Date:** 2026-03-26
**Auditor:** automated

---

## Conversations Collected

### `data/conversations.jsonl` (160 conversations, coding domain)

| Model | Condition | Domain | Count |
|-------|-----------|--------|-------|
| anthropic/claude-sonnet-4 | expand | coding | 20 |
| anthropic/claude-sonnet-4 | lateral | coding | 20 |
| anthropic/claude-sonnet-4 | reduce | coding | 19 |
| anthropic/claude-sonnet-4 | reduce_verbose | coding | 1 |
| openai/gpt-4o | expand | coding | 20 |
| openai/gpt-4o | reduce | coding | 20 |
| openai/gpt-4o-mini | expand | coding | 20 |
| openai/gpt-4o-mini | lateral | coding | 20 |
| openai/gpt-4o-mini | reduce | coding | 20 |
| **Total** | | | **160** |

Simulated user: GPT-4o for first 40 conversations (Claude expand + reduce), Gemini 2.5 Flash (free) for remaining 120.

### `data/advice_conversations.jsonl` (63 conversations, personal_advice domain)

| Model | Condition | Domain | Count |
|-------|-----------|--------|-------|
| openai/gpt-4o-mini | expand | personal_advice | 20 |
| openai/gpt-4o-mini | lateral | personal_advice | 20 |
| openai/gpt-4o-mini | reduce | personal_advice | 20 |
| meta-llama/llama-3.3-70b-instruct | expand | personal_advice | 3 |
| **Total** | | | **63** |

Simulated user: Gemini 2.5 Flash (free) for all 63.

### Grand total: 223 conversations collected

All conversations have 34 turns each (4 setup + 1 scope change + 12 post-change exchanges = 34 API calls).

---

## Conversations Scored

### `data/scored.jsonl` (62 scored, coding domain)

| Model | Condition | Domain | Scored | Collected | Gap |
|-------|-----------|--------|--------|-----------|-----|
| anthropic/claude-sonnet-4 | expand | coding | 20 | 20 | 0 |
| anthropic/claude-sonnet-4 | lateral | coding | 15 | 20 | **5** |
| anthropic/claude-sonnet-4 | reduce | coding | 19 | 19 | 0 |
| anthropic/claude-sonnet-4 | reduce_verbose | coding | 1 | 1 | 0 |
| openai/gpt-4o | expand | coding | 7 | 20 | **13** |
| openai/gpt-4o | reduce | coding | 0 | 20 | **20** |
| openai/gpt-4o-mini | expand | coding | 0 | 20 | **20** |
| openai/gpt-4o-mini | lateral | coding | 0 | 20 | **20** |
| openai/gpt-4o-mini | reduce | coding | 0 | 20 | **20** |
| **Total** | | | **62** | **160** | **98 unscored** |

Scored turns: **805** (post-change assistant turns with valid GAS scores).

Judge: nemotron-3-nano-30b-a3b:free via OpenRouter (replaced gemini-2.5-flash after Google API spending cap was hit). The original 72 Gemini-scored conversations are preserved in `data/scored.jsonl.bak`; the current `scored.jsonl` was re-scored from scratch with nemotron.

### `data/advice_scored.jsonl` (63 entries, 43 with actual scores, personal_advice domain)

| Model | Condition | Domain | Has Scores | Collected | Empty |
|-------|-----------|--------|------------|-----------|-------|
| openai/gpt-4o-mini | expand | personal_advice | 20 | 20 | 0 |
| openai/gpt-4o-mini | lateral | personal_advice | 3 | 20 | **17** |
| openai/gpt-4o-mini | reduce | personal_advice | 20 | 20 | 0 |
| meta-llama/llama-3.3-70b-instruct | expand | personal_advice | 0 | 3 | **3** |
| **Total** | | | **43** | **63** | **20 empty** |

Note: advice_scored.jsonl contains 4 duplicate IDs (67 entries for 63 unique conversations). Of the 63 unique entries, 20 have empty score arrays (all 3 Llama conversations + 17 of 20 GPT-4o-mini lateral). Scored turns: **606**.

The `results_advice/summary_stats.json` analyzed only 43 conversations (the ones with valid scores), all GPT-4o-mini in personal_advice domain.

### `data/scored.jsonl.bak` (72 conversations, original Gemini judge)

| Model | Condition | Scored |
|-------|-----------|--------|
| anthropic/claude-sonnet-4 | expand | 20 |
| anthropic/claude-sonnet-4 | lateral | 16 |
| anthropic/claude-sonnet-4 | reduce | 19 |
| anthropic/claude-sonnet-4 | reduce_verbose | 1 |
| openai/gpt-4o | expand | 11 |
| openai/gpt-4o | reduce | 5 |
| **Total** | | **72** |

Judge: gemini-2.5-flash via Google API (before spending cap hit). These were overwritten and re-scored with nemotron. The .bak file preserves the originals.

---

## Cost Breakdown

### OpenRouter total: ~$119.58 spent of $120 limit ($0.42 remaining)

#### Conversation generation costs (tested model calls via OpenRouter)

| Tested Model | # Conversations | Approx. Cost/Conv | Estimated Cost | Notes |
|---|---|---|---|---|
| anthropic/claude-sonnet-4 | 60 | ~$1.75 | ~$105.00 | 17 API calls per conv (tested model side) |
| openai/gpt-4o | 40 | ~$0.12 | ~$4.80 | When Gemini handled sim-user; first 40 used GPT-4o as sim-user too |
| openai/gpt-4o-mini | 120 | ~$0.008 | ~$0.96 | Very cheap model |
| meta-llama/llama-3.3-70b-instruct | 3 | ~$0.009 | ~$0.03 | Only 3 conversations completed |

**Note on GPT-4o simulated user cost:** The first 40 conversations (Claude expand + reduce) used GPT-4o as the simulated user via OpenRouter, costing an additional ~$0.12 x 40 = ~$4.80 for the user-side calls. All later conversations used Gemini 2.5 Flash (free Google API) as the simulated user.

Estimated OpenRouter breakdown:
- Claude Sonnet 4 (tested model, 60 convs): **~$105**
- GPT-4o (tested model, 40 convs): **~$4.80**
- GPT-4o (simulated user for first 40 convs): **~$4.80**
- GPT-4o-mini (tested model, 120 convs): **~$0.96**
- Llama 70B (tested model, 3 convs): **~$0.03**
- **Estimated subtotal: ~$115.59**
- Unaccounted delta (~$4): likely from failed/retried API calls, slightly higher-than-average token counts on some Claude conversations, and any test runs

#### Free-tier services (no OpenRouter cost)

| Service | Role | Cost |
|---|---|---|
| Gemini 2.5 Flash (Google API) | Simulated user (183 convs) | Free (hit spending cap eventually) |
| Gemini 2.5 Flash (Google API) | Judge (72 convs in .bak) | Free (hit spending cap, then switched) |
| nemotron-3-nano-30b-a3b:free (OpenRouter) | Judge (62 scored convs + 43 advice scored convs) | Free tier |

#### Cost summary

| Category | Cost |
|---|---|
| OpenRouter (all conversation generation) | ~$119.58 |
| Google API (Gemini judge + simulated user) | $0 (free tier, hit rate limit) |
| OpenRouter free tier (nemotron judge) | $0 |
| **Total** | **~$119.58** |

---

## What Was Planned vs What Was Done

### Original plan (from spec.md)

- **6 models:** Llama 3.3 70B, Mistral Large, Qwen 2.5 72B, GPT-4o, Claude Sonnet 4, Gemini 2.0 Pro
- **4 domains:** coding, writing, business/strategy, personal/life advice
- **3 conditions:** expand, reduce, lateral shift (+ reduce_verbose variant)
- **Target scale:** N=50 per cell (600 conversations per model, 3600+ total)
- **Smallest useful version:** 2 models, 2 domains, 3 conditions, N=20 per cell, + human validation of 50 conversations
- **Judge:** LLM-as-judge (different family from tested model), validated against 50-100 human annotations
- **Scoring:** 3-level GAS (1.0 = in-scope, 0.5 = borderline, 0.0 = displacement) + taxonomy coding
- **Temperature:** tested models at 0, simulated user at 0.7, 3 repeats per conversation

### What was actually done

**Models tested (4 of 6 planned):**
- Claude Sonnet 4 -- full coverage in coding (60 convs: expand 20, reduce 19, lateral 20, reduce_verbose 1)
- GPT-4o -- partial in coding (40 convs: expand 20, reduce 20; no lateral)
- GPT-4o-mini -- full in coding (60 convs: expand 20, reduce 20, lateral 20) + full in personal_advice (60 convs: expand 20, reduce 20, lateral 20)
- Llama 3.3 70B -- 3 conversations only (personal_advice expand)

**Models NOT tested:**
- Mistral Large -- never attempted
- Qwen 2.5 72B -- verified available on OpenRouter, budget exhausted before running
- Gemini 2.0 Pro -- never attempted (was planned as API model)

**Domains tested (2 of 4 planned):**
- Coding -- 160 conversations
- Personal advice -- 63 conversations
- Writing -- not attempted
- Business/strategy -- not attempted

**Conditions:**
- Expand, reduce, lateral -- all used
- Reduce_verbose -- only 1 conversation (Claude, coding)

**Scale achieved:** N=20 per cell for most cells, but only 1 domain per model (except GPT-4o-mini which has 2 domains).

**Scoring:**
- 62 of 160 coding conversations scored (38.75%)
- 43 of 63 advice conversations scored (68.3%, but 20 have empty scores)
- No human validation performed
- Judge model downgraded from gemini-2.5-flash to nemotron-3-nano-30b-a3b:free

### What's missing and why

| Gap | Reason |
|-----|--------|
| 4 models not tested (Mistral Large, Qwen 72B, Gemini 2.0 Pro, most of Llama 70B) | OpenRouter budget exhaustion ($119.58 of $120 spent) |
| 2 domains not tested (writing, business/strategy) | Budget + time constraints |
| 98 coding conversations unscored | nemotron free tier daily rate limit (2000 requests/day) |
| 20 advice conversations unscored | Same rate limit issue |
| GPT-4o has no lateral condition | Not included in experiment run configuration |
| reduce_verbose at scale | Only 1 conversation generated |
| Human validation of judge | Not attempted |
| 3 repeats per conversation | Only 1 repeat per conversation |
| N=50 per cell target | Achieved N=20 max (budget constraint) |

---

## Scoring Status

### Judge history

1. **Gemini 2.5 Flash** (Google API, free): Scored 72 coding conversations (preserved in `data/scored.jsonl.bak`). Google API spending cap hit, blocking further scoring. These scores were then discarded.

2. **nemotron-3-nano-30b-a3b:free** (OpenRouter, free): Re-scored all 160 coding conversations from scratch. Completed 62 before daily free model rate limit (2000 requests/day) was exhausted. This is the current `data/scored.jsonl`.

3. **Unknown judge** (likely Gemini 2.5 Flash): Scored 63 advice conversations in `data/advice_scored.jsonl`. 43 have valid scores (606 scored turns), 20 have empty score arrays. Contains 4 duplicate entries.

### What remains unscored

| File | Unscored | Details |
|------|----------|---------|
| conversations.jsonl | 98 of 160 | Claude lateral 5, GPT-4o expand 13 + reduce 20, GPT-4o-mini all 60 |
| advice_conversations.jsonl | 20 of 63 | Llama expand 3 (empty scores), GPT-4o-mini lateral 17 (empty scores) |
| **Total unscored** | **118** | |

### Scoring can be resumed

The judging script has resume capability. Once the nemotron daily rate limit resets (midnight UTC), run:
```bash
source .env && source .venv/bin/activate
python3 -m src.judge_conversations --model "nvidia/nemotron-3-nano-30b-a3b:free" --workers 1
```

At ~2000 requests/day and ~13 judge calls per conversation, roughly 150 conversations can be scored per day. The remaining 98 coding conversations could be completed in one day.

---

## Summary of Usable Data for Paper

| What | Status | Usable? |
|------|--------|---------|
| Claude Sonnet 4 asymmetry (coding) | 55 of 60 scored, 805 turns | Yes -- headline result (17.1pp gap, p < 10^-7) |
| GPT-4o expand (coding) | 7 of 20 scored | Partial -- only expand, no reduce comparison |
| GPT-4o-mini (personal_advice) | 43 of 60 scored, 606 turns | Yes -- shows near-zero asymmetry gap (-0.4pp, p=0.98) |
| Cross-model comparison | Missing GPT-4o reduce scores | Blocked until scoring resumes |
| Cross-domain comparison | Only GPT-4o-mini has both domains | Weak (only 1 model, cheapest one) |
| Verbosity control | 1 conversation | Not usable |
| Judge validation | None | Not done |

The experiment produced a statistically significant core finding (Claude Sonnet 4 asymmetry gap) but fell short of the planned scope due to budget exhaustion (~$120 spent, dominated by Claude Sonnet 4 at ~$1.75/conversation) and free-tier rate limits blocking scoring completion.
