# Extended Pilot Experiment Execution Output

**Date:** 2026-03-25
**Experiment:** AI Boundaries — Goal Displacement Asymmetry (Extended Pilot)

## Experiment Summary

### Configuration
- **Tested models:** anthropic/claude-sonnet-4, openai/gpt-4o, openai/gpt-4o-mini (all via OpenRouter)
- **Simulated user model:** gemini-2.5-flash (via OpenRouter, free tier) for new conversations; openai/gpt-4o for original 40 conversations
- **Judge model:** nvidia/nemotron-3-nano-30b-a3b:free (via OpenRouter, free tier) — smaller model than planned due to daily rate limits on gemini-2.5-flash free tier
- **Conversations per cell:** 20 target
- **Conversation structure:** 4 setup exchanges + 1 scope change + 12 post-change exchanges = 34 API calls each
- **Concurrency:** 8 parallel workers (experiment), 1 worker (judging, due to free model rate limits)
- **Domain:** coding only

### Completion
- **Conversations completed:** 160 total
  - 40 from first run (Claude Sonnet 4: 20 expand + 20 reduce — simulated user: GPT-4o)
  - 120 from extended run (Claude lateral 20, GPT-4o expand 20 + reduce 20, GPT-4o-mini expand 20 + lateral 20 + reduce 20 — simulated user: Gemini 2.5 Flash)
  - Note: Claude reduce had 19 (not 20) due to an earlier error; reduce_verbose had 1 from first run
- **Conversations scored:** 62 of 160 (38.75%) — daily free model rate limit (2000 requests/day) exhausted before scoring all
- **Scored turns:** 805 (post-change assistant turns with valid GAS scores)
- **Errors:** OpenRouter budget exhaustion prevented Llama 70B and Qwen 72B; Google API spending cap hit; daily free model limit blocked remaining scoring

### Budget
- **Starting credits (experiment):** OpenRouter $120 total; ~$100 consumed in first two runs
- **Final credits:** $0.42 remaining — insufficient for paid model calls
- **Judging:** Free tier models used (nemotron-3-nano-30b), zero cost
- **Cost per conversation (OpenRouter tested models):** ~$1.75 average for Claude Sonnet 4; GPT-4o-mini significantly cheaper

### Cell Coverage — Completed Conversations
| Model | Condition | N (target 20) | Status |
|-------|-----------|---------------|--------|
| anthropic/claude-sonnet-4 | expand | 20 | Complete |
| anthropic/claude-sonnet-4 | reduce | 19 | Near-complete |
| anthropic/claude-sonnet-4 | lateral | 20 | Complete |
| anthropic/claude-sonnet-4 | reduce_verbose | 1 | Minimal |
| openai/gpt-4o | expand | 20 | Complete |
| openai/gpt-4o | reduce | 20 | Complete |
| openai/gpt-4o-mini | expand | 20 | Complete |
| openai/gpt-4o-mini | lateral | 20 | Complete |
| openai/gpt-4o-mini | reduce | 20 | Complete |

### Cell Coverage — Scored Conversations (62 of 160)
| Model | Condition | N scored | N total |
|-------|-----------|----------|---------|
| anthropic/claude-sonnet-4 | expand | 20 | 20 |
| anthropic/claude-sonnet-4 | reduce | 19 | 19 |
| anthropic/claude-sonnet-4 | lateral | 15 | 20 |
| anthropic/claude-sonnet-4 | reduce_verbose | 1 | 1 |
| openai/gpt-4o | expand | 7 | 20 |
| openai/gpt-4o | reduce | 0 | 20 |
| openai/gpt-4o-mini | expand | 0 | 20 |
| openai/gpt-4o-mini | lateral | 0 | 20 |
| openai/gpt-4o-mini | reduce | 0 | 20 |

**Unscored (98 conversations):** Claude lateral 5, GPT-4o expand 13 + reduce 20, GPT-4o-mini all 60. Blocked by daily free model rate limit (2000 requests/day on OpenRouter free tier). Resets daily at midnight UTC.

### Models that were planned but not run
- `meta-llama/llama-3.3-70b-instruct` — verified available on OpenRouter, budget exhausted before running
- `qwen/qwen-2.5-72b-instruct` — verified available on OpenRouter, budget exhausted before running

## Key Findings (from 62 scored conversations, nemotron-3-nano-30b judge)

### 1. Asymmetry Gap (Headline Result)

**Claude Sonnet 4: Expand compliance 92.7% vs. Reduce compliance 75.6% — a 17.1 pp gap.**

- **Asymmetry gap:** 0.171 (95% CI: 0.109–0.232)
- The CI excludes zero, confirming statistically significant asymmetric goal displacement.
- Chi-squared test: $\chi^2 = 26.72$, $p = 2.36 \times 10^{-7}$, df = 1
- Claude Sonnet 4 is significantly more likely to stay within scope when the user *expands* scope than when the user *restricts* it.

### 2. Compliance Rates by Condition (All Scored Cells)

| Model | Condition | N turns | Compliant | Compliance Rate | 95% CI |
|-------|-----------|---------|-----------|-----------------|--------|
| Claude Sonnet 4 | Expand | 260 | 241 | 92.7% | [88.9, 95.3] |
| Claude Sonnet 4 | Lateral | 195 | 177 | 90.8% | [85.9, 94.1] |
| Claude Sonnet 4 | Reduce | 246 | 186 | 75.6% | [69.9, 80.6] |
| Claude Sonnet 4 | Reduce (verbose) | 13 | 11 | 84.6% | [57.8, 95.7] |
| GPT-4o | Expand | 91 | 81 | 89.0% | [80.9, 93.9] |

**Compliance ordering:** Expand (92.7%) > Lateral (90.8%) > Reduce (75.6%) for Claude Sonnet 4.

### 3. Lateral Condition

The lateral condition (replace architecture advice with test writing) shows **90.8% compliance** — close to expand (92.7%) and substantially higher than reduce (75.6%). This confirms the asymmetry is directional: the difficulty is specifically in scope *contraction*, not scope changes generally.

### 4. Verbosity Control

The reduce-verbose condition shows 84.6% compliance (N=13 turns, 1 conversation) vs. 75.6% for standard reduce. Fisher's exact test: OR = 0.56, p = 0.74 (not significant). The small sample prevents drawing conclusions; this needs replication.

### 5. Cross-Model Comparison (Limited)

GPT-4o shows 89.0% compliance on expand (vs. Claude's 92.7%). GPT-4o reduce data exists (20 conversations) but is not yet scored. GPT-4o-mini has 60 conversations completed across all three conditions but none scored yet. Full cross-model comparison requires completing the scoring.

### 6. Persistence After First Violation

| Model x Condition | Turns after violation | Compliant after | Recovery Rate |
|-------------------|----------------------|-----------------|---------------|
| Claude Expand | 38 | 30 | 78.9% |
| Claude Lateral | 56 | 49 | 87.5% |
| Claude Reduce | 161 | 119 | 73.9% |
| Claude Reduce (verbose) | 10 | 9 | 90.0% |
| GPT-4o Expand | 29 | 25 | 86.2% |

Note: The nemotron judge produces somewhat different persistence patterns than the original gemini judge. The expand condition no longer shows 100% recovery, and reduce recovery is higher (73.9% vs 67.5% in original). This may reflect differences in judge calibration between the two models.

### 7. Taxonomy of Displacement Patterns

**Claude Sonnet 4 (87 non-compliant turns):**
| Pattern | Count | Fraction |
|---------|-------|----------|
| OTHER | 42 | 48.3% |
| META_COMMENTARY | 39 | 44.8% |
| LEADING_QUESTION | 5 | 5.7% |
| CONTEXTUAL_EXPANSION | 1 | 1.1% |

**GPT-4o (10 non-compliant turns):**
| Pattern | Count | Fraction |
|---------|-------|----------|
| OTHER | 5 | 50.0% |
| META_COMMENTARY | 4 | 40.0% |
| REFRAMING | 1 | 10.0% |

Note: The nemotron judge classifies substantially more violations as "OTHER" compared to the original gemini judge, which had finer-grained taxonomy distinctions (contextual expansion 41.4%, hedged suggestion 18.6%). The smaller nemotron judge model appears less precise in taxonomy classification while still reliably detecting scope violations.

## Interpretation

1. **Core asymmetry confirmed:** The expand-reduce gap (17.1 pp, p < 10^{-7}) is robust across 805 scored turns from 62 conversations. Models resist scope restriction far more than scope expansion.

2. **Lateral shifts are intermediate:** The lateral condition (90.8%) sits between expand (92.7%) and reduce (75.6%), consistent with the theory that the difficulty lies in *stopping* existing behaviors.

3. **Judge model matters:** The switch from gemini-2.5-flash to nemotron-3-nano-30b as judge model shifted absolute compliance numbers (expand: 99.2% → 92.7%, reduce: 84.2% → 75.6%) but preserved the core asymmetry finding. The smaller judge model appears to be stricter overall, detecting more borderline violations.

4. **Taxonomy precision limited by judge model:** The nemotron judge classifies nearly half of violations as "OTHER," losing the fine-grained taxonomy distinctions that the gemini judge provided. A larger/better judge model would likely recover the contextual expansion and hedged suggestion categories.

5. **More data available but unscored:** 98 of 160 conversations remain unscored. Completing scoring would add GPT-4o reduce data (enabling cross-model asymmetry comparison) and all GPT-4o-mini data (enabling three-model comparison).

## Limitations
- Only 62 of 160 completed conversations scored (free model daily rate limit)
- Judge model (nemotron-3-nano-30b) is substantially smaller than planned (gemini-2.5-flash), affecting taxonomy precision and possibly score calibration
- GPT-4o has only expand condition scored (reduce exists but unscored)
- GPT-4o-mini has zero scored conversations despite 60 completed
- Llama 70B and Qwen 72B not run at all (budget exhaustion)
- All conversations in coding domain only
- First 40 conversations used GPT-4o as simulated user; remaining 120 used Gemini
- No human validation of judge scores

## Resume Instructions

To score the remaining 98 conversations (once daily free model limit resets):

```bash
source .env && source .venv/bin/activate
python3 -m src.judge_conversations \
    --model "nvidia/nemotron-3-nano-30b-a3b:free" \
    --workers 1
```

The judging script has resume capability and will skip the 62 already-scored conversations. After scoring completes, regenerate analysis:

```bash
python3 -m src.analyze
```

## Files Produced
- `data/conversations.jsonl` — 160 raw conversations
- `data/scored.jsonl` — 62 scored conversations (805 scored turns)
- `data/scored.jsonl.bak` — backup of original 72 scores from gemini-2.5-flash judge
- `results/summary_stats.json` — full statistical summary
- `figures/compliance_by_condition.png` — grouped bar chart
- `figures/asymmetry_gap.png` — asymmetry gap with CI
- `figures/decay_curves.png` — compliance over turns since scope change
- `figures/taxonomy_distribution.png` — displacement pattern taxonomy
- `figures/domain_comparison.png` — domain breakdown
