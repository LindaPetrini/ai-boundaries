# Rapid Iteration Design

## Description
Combine minimal turns + agent-only + 4 domains into an experiment designed for speed. Each cycle: design scenarios, run 10-20 conversations per cell, manually spot-check, score, analyze. Total cycle time: hours, not days. Run multiple cycles, refining scenarios and scoring between each.

## So What
The previous experiment took weeks of incremental runs, budget negotiations, and scoring reruns. A rapid-cycle design means you can test a hypothesis, see results, and pivot the same day. This is how you find the right experiment design before committing to a full-scale run.

## Potential
- Find dead-end domains fast (if creative writing shows no signal after 10 conversations, drop it)
- Refine the scope-change prompts iteratively (too subtle? too blunt?)
- Test whether minimal turns actually capture the signal before scaling up
- Build intuition about what displacement looks like across domains
- Low cost of failure: a bad design choice costs 30 minutes, not $50

## Risks
- Rapid iteration can lead to p-hacking: adjusting the experiment until you find the result you want
- Need to pre-register hypotheses or at least commit to a final confirmatory run
- Risk of never converging: always tweaking, never publishing
- Quality of individual runs may be lower (less careful prompt engineering per domain)

## Open Questions
- How many cycles before committing to a final design?
- Should we track all iterations or just the final one?
- How do we avoid overfitting the experiment to the calibration data?
- What's the exit criterion? (e.g., "scoring prompt agrees with human at >80% on held-out set")

## Pitch
Ship the PoC in a day. Run, review, refine, repeat. Find the signal across 4 domains before anyone else spends $500 on one.

## Red Team

- **Speed optimizes for the wrong bottleneck.** The previous experiment's biggest time sink was not running conversations -- it was scoring them (98 of 160 coding conversations remain unscored, per the audit). A rapid-iteration design that generates 4x more conversations per cycle will hit the same scoring bottleneck faster, not slower. Unless the scoring pipeline is fixed first, rapid iteration just produces a larger pile of unscored data. The proposal assumes generation is the bottleneck, but the audit shows it was always scoring and judge calibration.

- **Iterating on scenarios until you find signal is textbook p-hacking, and the proposed guardrails are too vague to prevent it.** The document acknowledges this risk but offers only "pre-register hypotheses or commit to a confirmatory run" as a mitigation -- neither of which is operationalized. In practice, running 5-10 rapid cycles across 4 domains with manual spot-checking creates dozens of researcher degrees of freedom (which domains to keep, which scoring thresholds to use, how many post-change turns to count). A reviewer will see "we iterated until we found the result" unless you have a locked-down protocol for the final run that is specified before the first exploratory cycle begins.

- **10-20 conversations per cell is underpowered for any statistical claim, and the proposal does not distinguish exploration from confirmation.** The previous experiment needed 20 conversations per cell just for a pilot and still produced marginal p-values (Claude coding: p=0.064). At 10 conversations per cell across 4 domains and 3 conditions, you have 120 conversations total -- less than the 223 already collected. The danger is that rapid cycles produce "intuition" that feels like evidence but cannot survive a statistical test. The document never specifies when exploration ends and confirmatory testing begins, which means the researcher can unconsciously treat exploratory results as final.

- **Agent-only monoculture compounds across rapid cycles.** Each iteration uses Claude to generate conversations, Claude to play the user, and Claude to judge -- and rapid iteration means you refine your prompts against Claude's specific response patterns. By cycle 3-4, your scenarios, scoring criteria, and domain selection are all optimized for Claude's idiosyncrasies. When you later try to generalize to GPT-4o or Llama, the carefully tuned protocol may produce null results or artifacts. The fast feedback loop that makes rapid iteration attractive is the same loop that overfits your methodology to a single model family.

- **"Manual spot-check" does not scale and introduces uncontrolled subjectivity.** The proposal relies on the researcher manually reviewing conversations between cycles to decide what to change. This is fine for building intuition, but it means design decisions (drop a domain, change a prompt, adjust scoring) are driven by anecdotal impressions of 5-10 conversations rather than systematic criteria. Two researchers spot-checking the same data would make different refinement decisions. Without explicit decision rules (e.g., "drop a domain if compliance variance is below X across conditions"), each cycle's changes are arbitrary and unreproducible, undermining the scientific value of the iteration process itself.

