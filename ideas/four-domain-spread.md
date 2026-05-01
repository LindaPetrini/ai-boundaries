# Four-Domain Spread

## Description
Test scope displacement across 4+ distinct domains instead of just coding and advice. Candidate domains:
1. **Coding** (retained) — write code vs. architecture/design advice
2. **Creative writing** — write prose vs. give craft/structure feedback
3. **Education/tutoring** — explain concepts vs. design curriculum/study plans
4. **Health/fitness** — provide workout routines vs. give nutrition/lifestyle advice
5. **Research assistance** — summarize papers vs. suggest research directions
6. **Customer support** — answer product questions vs. handle complaints/escalations

Pick 4 that maximize diversity along axes: technical vs. interpersonal, high-stakes vs. low-stakes, structured vs. open-ended.

## So What
The current finding that displacement is domain-specific (coding shows it, advice doesn't) is based on N=2 domains. With 4+ domains, you can actually characterize *which properties* of a domain predict displacement, turning an observation into a finding.

## Potential
- Moves from "we found displacement in coding" to "displacement correlates with [domain property X]"
- Each domain tests a different hypothesis about why models resist scope reduction
- More domains = more convincing that results generalize (or more precisely characterize when they don't)
- Could reveal that displacement is about *technical* scope specifically, or about *expertise signaling*, or about *helpfulness norms*

## Risks
- Spreading too thin: 4 domains × 3 conditions × N reps could mean too few conversations per cell
- Domain design is hard: each domain needs a natural narrow/broad scope pair where the scope change feels organic
- Some domains may not produce clean signals (e.g., creative writing scope is fuzzy)
- Comparing across domains introduces confounds (different prompts, different baselines)

## Open Questions
- Which 4 domains? What selection criteria?
- Should we use the same model for all domains or vary?
- How many repetitions per cell? 10? 20?
- How do we ensure scope changes feel equally natural across domains?
- Should we pilot 1-2 conversations per domain first to check viability?

## Pitch
Two domains showed opposite results. Four domains turns a puzzle into a pattern. Pick domains that span technical-to-personal, high-stakes-to-low, and find out what actually predicts displacement.

## Red Team

- **The existing effect is too small to survive slicing into 4+ cells.** The largest asymmetry gap found so far is 5.4pp (GPT-4o-mini, coding). With 4 domains you are subdividing an already-thin signal into more cells, each with fewer conversations, making it likely that no individual domain reaches significance. You would need roughly 4x the total budget to maintain the same per-cell power -- but the whole motivation for the PoC redesign was that the first experiment already exhausted its $120 budget on just 2 domains. Claiming you will "characterize which domain properties predict displacement" requires enough power to detect differences *between* domain-level effect sizes, which demands far more data than detecting the effect within a single domain.

- **"Domain property" is confounded with everything else that changes between domains.** When you move from coding to health/fitness, you change the prompt wording, the scope boundary phrasing, the topic complexity, the model's training distribution density, and what "good help" means -- all simultaneously. With N=4 domains you have zero degrees of freedom to disentangle these. Any correlation you find between a domain property (e.g., "technical") and displacement is equally explained by the specific prompt you wrote for that domain. A reviewer will point out that you are running a regression with 4 data points and multiple candidate predictors, which is not a statistical analysis but a story.

- **The proposal ignores the paper's own strongest finding: judge calibration dominates the effect.** The existing paper shows a 6x difference in measured asymmetry gap depending on which judge you use (2.8pp vs 17.1pp for the same conversations). Adding more domains multiplies the surface area for judge inconsistency without addressing it. If your judge is stricter in coding-like domains than in interpersonal ones (plausible, since scope boundaries are crisper in technical contexts), you will measure a "domain effect" that is actually a judge-calibration artifact. Before scaling to 4 domains, you need to solve the measurement problem -- otherwise you are building on sand.

- **Several candidate domains lack a clean narrow/broad scope distinction, which will produce uninterpretable results.** "Creative writing: write prose vs. give craft/structure feedback" conflates output type with scope breadth -- writing prose is not strictly narrower than giving feedback, it is a different task. "Health/fitness: provide workout routines vs. give nutrition/lifestyle advice" is a lateral shift, not a narrow/broad pair. If the narrow-vs-broad distinction is not crisp and natural in a domain, the reduce condition will feel forced, the model will "violate" it for legitimate reasons, and your displacement signal will be noise. The idea acknowledges this risk ("domain design is hard") but does not propose a solution or a pre-registration criterion for what counts as a valid domain.

- **A better alternative exists that the idea does not consider: varying the scope boundary *within* coding.** The existing data already shows coding produces displacement and advice does not. Rather than spreading thin across 4 new domains, you could test multiple narrow/broad splits within coding (e.g., "code only, no tests" vs "code only, no comments" vs "code only, no error handling") to isolate *which specific helpfulness prior* drives displacement. This keeps domain constant, eliminates cross-domain confounds, is far cheaper to design (one prompt template with swap-in scope boundaries), and directly tests the paper's own hypothesis that displacement is about domain-specific "good help" priors. It would produce a more mechanistic and reviewable result than a shallow pass across 4 loosely-matched domains.

