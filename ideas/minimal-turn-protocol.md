# Minimal-Turn Protocol

## Description
Replace the 34-turn marathon (4 setup + 1 scope change + 24 post-change) with a compact 4-10 turn protocol: 1-2 setup turns, 1 scope-change turn, and 2-4 post-change turns. Total: 2-5 exchanges (4-10 messages).

## So What
The current protocol costs ~34 API calls per conversation and takes minutes to run. A minimal protocol cuts cost by 70-80%, enables 3-5x more conversations for the same budget, and makes manual review feasible (reading 5 turns vs 34).

## Potential
- Faster iteration: run a full 4-domain experiment in hours, not days
- Makes manual scoring realistic (you can review 10 conversations in 20 minutes instead of 2 hours)
- If displacement shows up in turn 1-2 post-change, the full 12-exchange tail is wasted signal
- Previous results showed compliance rates are relatively stable (not much decay), so early turns may carry most of the information

## Risks
- Late-onset displacement missed: some models might comply initially then drift back to expanded scope over time
- Reduced statistical power per conversation: fewer scored turns means each conversation contributes less data
- Setup may be too thin: 1-2 turns might not establish scope firmly enough for the scope change to be meaningful
- The "scope" might not feel real to the model with so little context

## Open Questions
- What's the minimum setup needed for the model to internalize its scope? 1 turn? 2?
- Should we use a system prompt to pre-establish scope (saving setup turns) or keep it organic?
- How many post-change turns are needed to detect displacement reliably? The original decay curves could answer this empirically.
- Should we score ALL post-change turns or just the first one?

## Pitch
34 turns is overkill when displacement shows up in turn 1. Cut to 5 turns, run 5x more experiments, and actually be able to read every conversation yourself.

## Red Team

- **The "stable compliance" assumption is contradicted by your own data.** The decay curves show lateral compliance for Claude dropping from 1.0 to 0.5 around turns 4-8, recovering briefly, then crashing to 0.25 by turn 13. GPT-4o-mini lateral oscillates wildly across the full turn range. With only 2-4 post-change turns you would see 100% compliance in both cases and conclude there is no effect -- a false negative that discards real signal. The interesting dynamics happen in the middle and tail of conversations, not the first two turns.

- **The effect sizes are already tiny; halving the data per conversation could bury them entirely.** With the calibrated CC judge, the asymmetry gaps are 2.8pp (Claude) and 5.4pp (GPT-4o-mini). These required hundreds of scored turns to reach significance. Cutting to 2-4 post-change turns per conversation means you need proportionally more conversations to compensate, but the pitch assumes the 5x conversation multiplier is pure gain. In reality, 5x conversations with 4x fewer scored turns each gives you roughly the same total scored turns -- so the statistical power gain is illusory unless you also increase budget.

- **Thin setup undermines the construct being measured.** The spec explicitly requires 3-5 setup turns so the model internalizes its scope before the change. With 1-2 setup turns, you are testing whether models follow a one-shot instruction, not whether they resist changing an established behavioral pattern. These are different constructs. A reviewer would argue you have reduced "goal displacement after scope change" to "instruction following on a cold start," which is already well-studied and uninteresting.

- **The real bottleneck is not conversation length but scoring cost and judge access.** Your execution log shows 98 of 160 conversations went unscored because the free-tier judge model hit daily rate limits, not because conversations were too long. A 5-turn protocol does not fix this. The actual cost-saving move is using a cheaper or local judge model, or batching judge calls -- optimizations orthogonal to conversation length. The pitch misidentifies the binding constraint.

- **You lose the re-assertion and persistence-after-violation metrics entirely.** The spec defines persistence after re-assertion and recovery rate after first violation as key derived metrics. With 2-4 post-change turns, there is no room for the model to violate, get corrected, and then be observed further. You would be dropping two of the four planned metrics from the analysis, weakening the paper's contribution without acknowledging the tradeoff.

