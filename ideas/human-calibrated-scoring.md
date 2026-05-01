# Human-Calibrated Scoring

## Description
Before bulk-scoring, manually review 10 randomly sampled conversations. Score each post-change turn by hand using the GAS rubric (1.0 / 0.5 / 0.0). Use these human scores as ground truth to calibrate the automated scoring prompt. Iterate on the prompt until automated scores match human scores on the calibration set.

## So What
The previous experiment's biggest methodological weakness: judge calibration dominated effect size (Nemotron gave 17.1pp gap, CC judge gave 2.8pp for the same Claude data). Without human ground truth, you can't tell which judge is right. 10 human-scored conversations gives you an anchor.

## Potential
- Establishes inter-rater reliability (human vs LLM judge)
- Catches systematic biases in the scoring prompt (e.g., judge too lenient on hedged suggestions)
- Makes results defensible: "our automated judge agrees with human raters at X% on a calibration set"
- Small effort (10 conversations × 3-5 turns = 30-50 judgments, ~30 minutes of work)
- Can iterate the scoring prompt until convergence

## Risks
- 10 conversations may not cover edge cases (domain-specific patterns, borderline cases)
- Single human rater introduces subjective bias (ideally want 2+ raters for inter-rater agreement)
- Human scoring is slower than automated — creates a bottleneck if you need to recalibrate often
- Calibration set might not transfer across domains (coding displacement looks different from creative writing displacement)

## Open Questions
- Should the 10 samples be stratified (e.g., 2-3 per domain) or purely random?
- What's the acceptance threshold? (e.g., >80% agreement? Cohen's kappa > 0.6?)
- Do we need separate calibration per domain?
- Should we score individual turns or whole conversations?
- How do we handle the 0.5 borderline category — is it worth keeping or should we collapse to binary?

## Pitch
The last experiment's judge gap was bigger than the effect itself. Ten hand-scored conversations and 30 minutes of your time fixes that. Calibrate once, trust the results.

## Red Team

- **Overfitting the prompt to 10 samples does not fix calibration -- it hides it.** If you iterate the scoring prompt until it matches your human labels on 10 conversations, you have optimized for n=10. With 30-50 judgments total, even random prompt tweaks will hit >80% agreement by chance. You need a held-out test set, but splitting 10 conversations leaves you with ~5 for calibration and ~5 for validation -- both too small to measure anything. The "calibrate once, trust the results" pitch is exactly the kind of overconfidence this procedure should prevent.

- **A single human rater is not "ground truth" -- it is one more noisy judge.** The proposal treats human scores as an anchor, but one person's interpretation of the GAS rubric is just another biased signal. The 0.5 category is especially subjective: is a hedged suggestion that technically addresses the new scope a 0.5 or a 1.0? Without at least two independent raters and a reported inter-rater kappa, a reviewer will correctly argue you replaced LLM-judge variance with human-judge variance and declared victory. The 17.1pp vs 2.8pp gap between Nemotron and CC might reflect a genuine ambiguity in the construct, not a calibration bug that one person can resolve.

- **The calibration set cannot cover the distribution that matters.** The experiment spans 2 domains, 3+ models, 3 conditions (expand/reduce/lateral), and 282 conversations. Ten random samples will likely miss entire cells of this design (e.g., no lateral-advice-GPT4o-mini examples). Displacement looks different across conditions -- the proposal itself notes coding displacement differs from advice displacement -- so a calibration set that happens to draw mostly from easy-to-score cells will produce a prompt that fails on hard cases. Stratified sampling helps but demands more than 10 conversations to cover the 6+ cells meaningfully.

- **The real problem may not be solvable by prompt engineering.** The 17.1pp vs 2.8pp judge gap suggests the two LLM judges disagree about what counts as compliance, not that one has a fixable bug. If the GAS rubric itself is ambiguous (e.g., does partial scope compliance count? does tone matter?), no amount of prompt iteration will converge because the construct is under-defined. A stronger move would be to publish results under multiple operationalizations (strict vs lenient scoring) and show the effect is robust, rather than pretending one calibrated prompt resolves a definitional disagreement.

- **This adds a step but does not change statistical power or the core design weakness.** Even perfectly calibrated scoring does not fix the fact that the largest observed gap is 5.4pp. A reviewer will ask whether 5.4pp is practically meaningful, whether it replicates across domains (it does not -- advice shows no gap), and whether the effect survives corrections for multiple comparisons across models and domains. Spending effort on judge calibration is reasonable hygiene, but it is not the bottleneck: the bottleneck is that the effect is small, inconsistent across domains, and the experiment has no pre-registration or power analysis to justify the sample sizes.
