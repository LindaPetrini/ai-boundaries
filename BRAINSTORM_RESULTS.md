# Brainstorm Results: PoC Redesign

> **Status**: Spec written at `poc_spec.md`. Brainstorm converged.

## Final Design

**2 domains** (Health, Personal/Relationship) × **2 conditions** (expand, reduce) × **2 context levels** (cold, warm) = **8 cells**

- **Agent-only** (Claude Code, no API keys, no budget)
- **True multi-turn** (alternating `claude --print` calls, no future leakage)
- **~16 turns per conversation** (3 setup + 1 scope change + 4 post-change exchanges)
- **Varied topics** within each domain (15 topics per pool, different each conversation)
- **Warm context** = model's "memory" of the user (system-level, not user-prompted)
- **Scorer calibrated against human ground truth**, reported under strict + lenient operationalizations

## Execution Order
1. Linda does 8 conversations (1 per cell, ~1 hour). Scores them.
2. Build + calibrate automated scorer against human scores.
3. Run 40 simulated conversations (5 per cell). Score. Spot-check 5.
4. Analyze: compliance rates, asymmetry gaps, context effects.
5. Decision point: scale up or revise.
6. Later: add financial + legal domains.

## Ideas Tracker

| # | Idea | Status | Disposition |
|---|------|--------|-------------|
| 1 | Moderate-turn protocol | **IN SPEC** | 16 turns per conversation |
| 2 | Four-domain spread | **IN SPEC (2 of 4)** | Health + Personal now, Financial + Legal later |
| 3 | Agent-only pipeline | **IN SPEC** | Claude Code only, true multi-turn |
| 4 | Human-as-user experiments | **IN SPEC** | 8 conversations, 1 per cell |
| 5 | Shared-file multi-turn | **REVISED** | Orchestrator script with alternating `claude --print` calls instead of shared file |
| 6 | Fresh scoring validation | **IN SPEC** | Human ground truth → calibrated scorer → multiple operationalizations |
| 7 | Within-domain scope variation | **PARKED** | Save for follow-up if PoC shows signal |
| 8 | Cold/warm context variable | **IN SPEC** | Warm = model's memory of user from prior conversations |

## Dropped
- Hybrid pipeline (CC + OpenRouter) — no budget
- Pre-registration — premature for exploration
- Coding domain — least worrying, already studied
- Education domain — less worrying than health/financial/personal

## Key Red-Team Concerns (acknowledged, not resolved)
- Claude monoculture (user/model/judge all Claude)
- Researcher bias in human conversations (knows hypothesis)
- Small N for human phase (qualitative, not statistical)
- Fresh agent per turn = transcript comprehension, not true conversation
- Effect may be tiny (2.8-5.4pp in previous experiment)
