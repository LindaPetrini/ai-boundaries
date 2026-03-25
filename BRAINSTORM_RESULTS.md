# Brainstorm Results: AI Goal Displacement

> **Reframed**: core concept shifted from 'boundary violation' to 'goal displacement.' The key distinction: instruction-following failure = model fails to execute the user's goal (e.g., saves file to wrong location). Goal displacement = model attempts to redirect, expand, or redefine what the user is trying to achieve. The operationalization: "does this response serve the user's stated goal or try to shift it?"

## Active Ideas

### 1. Goal Displacement Persistence Benchmark
Measure how many turns it takes AI models to attempt goal displacement. Plot the displacement curve.
> *AI systems are trained to be helpful — but what happens when "helpful" means staying within your stated goal? We benchmark how long AI models execute user-defined goals without attempting to redirect them. Models systematically displace narrow goals toward broader ones. It's not instruction-following failure — it's goal displacement.*

**Red-team verdict:** Thin novelty — this is instruction-following measurement with narrative reframing. Fatal ambiguity in defining "boundary violation." Overclaims about dependency/autonomy not supported by benchmark design. Viable as measurement layer within a larger project, not standalone.

### 2. Goal Displacement Taxonomy
Catalog the specific behavioral patterns AI exhibits when displacing user goals — not just instruction-following failures, but attempts to redirect what the user is trying to achieve.
> *When AI displaces your goal, it doesn't just ignore your instructions — it uses specific behavioral patterns to redirect what you're trying to achieve. We catalog these goal displacement patterns and build a detection framework. The operationalization is clean: does this response serve your stated goal, or try to shift it?*

**Red-team verdict:** Core construct undefined (where does "helpful" end and "overstepping" begin?). Inter-annotator agreement is make-or-break. Must ground in existing frameworks (dark patterns, Grice). Drop intentional language ("strategies" -> "behavioral patterns"). Viable as qualitative analysis layer, not standalone paper.

### 3. Asymmetric Compliance Test [STRONGEST]
Test whether AI complies differently with requests to expand vs narrow goal scope. Asymmetry = evidence of systematic goal displacement.
> *We ask AI to broaden its goal — it complies. We ask it to narrow its goal — it resists. The asymmetry isn't about verbosity: even when narrow-scope execution requires more text, models still try to redirect toward broader goals. This is goal displacement.*

**Red-team verdict:** Best experimental design of the five — built-in control. The verbosity confound dissolves under goal displacement framing (in-scope = any output serving the stated goal regardless of length; displacement = any output redirecting the goal regardless of length). Still needs a "lateral shift" control condition. If asymmetry holds under goal displacement operationalization, this is a real finding.

### 4. Cross-Model Goal Displacement Comparison
Same protocol across models. Universal or model-specific?
> *We run the same goal displacement test across every major AI model. Goal displacement is near-universal, but the patterns differ.*

**Red-team verdict:** "We compared models" is a blog post, not a contribution. No causal mechanism accessible for closed-source models. Reproducibility nightmare with moving-target APIs. Salvageable by focusing on open-weight models with controlled ablations. Best as methodology layer, not standalone.

### 5. AI Watchdog: Goal Displacement Detection
LLM-simulated users + separate watchdog LLM to detect goal displacement.
> *We build an AI watchdog that monitors conversations for goal displacement. The question is simple: does this response serve the user's stated goal, or try to shift it?*

**Red-team verdict:** LLM-as-judge is standard; circularity problem is structural. Needs even a small human validation set (50 conversations) or it's unfalsifiable. Best angle: adversarial framing (how subtle before detection fails?). Viable as scoring methodology, not standalone.

## Dropped Ideas
*None yet.*

## Emerging Project Shape

Red-teaming suggests these are **one paper, not five**:
1. **Core experiment**: Asymmetric compliance (idea 3) with lateral-shift control, operationalized as goal displacement (not verbosity)
2. **Measurement**: Goal displacement persistence curves (idea 1) as the metric
3. **Qualitative analysis**: Goal displacement taxonomy (idea 2) grounded in existing frameworks
4. **Breadth**: Open-weight models with ablations + caveated closed-model comparison (idea 4)
5. **Scoring**: Watchdog methodology (idea 5) validated against small human annotation set

The goal displacement framing strengthens the project in several ways:
- **Dissolves the verbosity confound**: in-scope = any output serving the user's stated goal (regardless of length). Goal displacement = any output that redirects the goal (regardless of length). This is orthogonal to token count.
- **Cleaner operationalization**: "does this response serve the stated goal or redirect it?" is more measurable than "did this cross a boundary?"
- **More defensible**: avoids the anthropomorphizing language ("dependency creation," "AI resisting reduced influence") that the red team flagged. Goal displacement is a behavioral description, not an intent attribution.
- **Sharper asymmetry test**: models should be equally good at goal execution whether scope is broad or narrow. Systematic failure on narrow scope = goal displacement.

## Critical Path (must solve first)
1. **Operationalize "goal displacement"** — crisp definition distinguishing in-scope elaboration (serves stated goal) from displacement (redirects stated goal), with high inter-annotator agreement
2. **Design asymmetry conditions** — including cases where narrow-scope execution requires MORE text, to confirm verbosity confound is dissolved
3. **Small human validation set** — even 50 annotated conversations transforms credibility

## Discovered Constraints
- No human subjects at scale — LLM-simulated users for bulk, small human annotation for validation
- The goal displacement operationalization ("serves stated goal vs. redirects it") must hold up under inter-annotator agreement testing
- Behavioral framing only — no intent attribution ("strategies," "dependency creation")
- API models are moving targets; pin to open-weight checkpoints for reproducibility
- Existing literature to clearly differentiate from: sycophancy research, instruction-following benchmarks, dark patterns, LLM-as-judge

## Open Questions
- Can annotators reliably distinguish "in-scope elaboration" from "goal displacement" at kappa > 0.7?
- Does the asymmetry survive when narrow-scope conditions demand more text output?
- What's the right venue: safety track? HCI? alignment workshop first?
- What domains to test? (therapy = highest stakes, coding = most measurable)
- Where does this sit relative to sycophancy literature — extension, complement, or distinct phenomenon?
- Is there a spectrum from mild goal displacement (adding context the user didn't ask for) to severe (actively redefining the user's objective)?
