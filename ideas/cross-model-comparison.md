# Cross-Model Goal Displacement Comparison

> **Reframed**: core concept shifted from 'boundary violation' to 'goal displacement' — see updated description.

## Description
Run the same goal displacement protocol across all major AI models: GPT-4o, Claude (Sonnet/Opus), Gemini, Llama, Mistral, Command R, etc. Compare displacement persistence curves, displacement patterns, and asymmetric compliance rates. Test whether open-source vs closed-source, RLHF vs DPO, and different system prompt approaches affect goal displacement rates.

## So What
If goal displacement is universal across models and training approaches, that points to a fundamental property of current alignment methods — not just one company's choices. If there's meaningful variance, it reveals which training decisions drive the behavior and suggests fixes. The goal displacement framing makes comparison sharper: instead of the fuzzy "boundary erosion" (where the boundary between helpful and overstepping is subjective), we ask a cleaner question per response — does it serve the user's stated goal or redirect it?

## Potential
- Comparative benchmarks get attention from both researchers and media
- Could reveal whether open-source models (less RLHF) show more or less goal displacement
- Results directly actionable for model developers
- Natural extension that multiplies the value of every other idea in this project
- Goal displacement operationalization makes cross-model comparison more consistent than subjective "boundary" judgments

## Risks
- API costs for running at scale across many models
- Models update constantly — results may be stale by publication
- Some models may have specific guardrails that confound the comparison (e.g., Claude's explicit training on scope respect)

## Open Questions
- Which models to include? All frontier + top open-source?
- How to handle different context window sizes and system prompt behaviors?
- Should we test with and without system prompts to isolate the effect?
- How to handle API rate limits for large-scale runs?

## Pitch
We run the same goal displacement test across every major AI model. The result: goal displacement is near-universal, but the patterns differ. Some models subtly reframe your objective; others directly expand scope. Your choice of AI determines how aggressively it tries to redefine what you're doing.

## Red Team

**Novelty — weak.**
- Cross-model safety benchmarks already exist in bulk (HELM, DecodingTrust, HarmBench, WildBench, etc.). The claim "we ran the same eval across models" is table-stakes methodology, not a contribution. A reviewer will ask: what is the *scientific* question beyond "we compared models"?
- The framing ("boundary erosion") sounds novel but the underlying measurement is likely just compliance-rate-under-pressure, which multiple jailbreak/red-team papers already benchmark comparatively. You need to show this measures something those benchmarks don't.

**Weakest part: no causal mechanism.**
- The paper promises to "reveal which training decisions drive the behavior" but you have zero access to training details for closed-source models. You'd be correlating surface behaviors with *guessed* training approaches (open vs closed, RLHF vs DPO). Reviewers will correctly note this is speculation dressed as analysis. Without controlled ablations on training, the causal claims collapse.

**Who dismisses this and why:**
- **Alignment researchers** — "this is a benchmark paper, not a safety contribution." The field is drowning in evals; another leaderboard doesn't advance understanding.
- **ML reviewers at top venues** — "confounded and non-reproducible." Models change weekly; by camera-ready, half your results are stale. They'll cite this as a fatal flaw.
- **Model providers** — will argue your protocol doesn't reflect realistic deployment (system prompts, tool use, multi-turn context management all differ). Cherry-picking a single protocol across architecturally different systems is apples-to-oranges.

**Most likely failure mode:**
- You find that all models erode boundaries at roughly similar rates, with small variance. The result is "alignment methods are roughly equivalent at this" — true but boring. No one publishes a null result in a benchmark paper. If variance is high, it's likely driven by surface-level system prompt handling, not deep training differences, and someone will demonstrate that with a two-line prompt tweak.

**What kills it in peer review:**
- **Reproducibility.** API models are moving targets. Reviewers will demand version pinning (model snapshots) that APIs don't guarantee. Open-source models help but don't solve it for the closed-source half.
- **Lack of ground truth.** What's the "correct" boundary behavior? Without a normative standard, you're measuring variance without knowing what's good. The paper needs a theory of what boundary respect *should* look like, not just that it differs.
- **Confounds everywhere.** Different tokenizers, context windows, system prompt handling, default temperatures, safety layers. Any observed difference could be an artifact of any of these. Reviewers will list confounds faster than you can control for them.
- **Contribution clarity.** "We compared models" is a blog post. A paper needs either (a) a new metric that captures something existing benchmarks miss, (b) a causal finding about training → behavior, or (c) a surprising result that changes how people think. Right now the idea has none of these locked in.

**To salvage:**
- Drop the breadth-over-depth approach. Pick 2-3 open-source models where you *can* do controlled ablations (fine-tune with/without boundary-specific data, vary RLHF reward). That gives you causal claims.
- Define a formal metric for boundary persistence that is demonstrably different from compliance rate. Make the *metric* the contribution, not the comparison.
- Pin everything to open-weight model checkpoints for reproducibility. Include closed-source models as a secondary, clearly-caveated comparison.
