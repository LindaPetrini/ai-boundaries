# Asymmetric Compliance Test

> **Reframed**: core concept shifted from 'boundary violation' to 'goal displacement' — see updated description.

## Description
Test whether AI systems comply differently with requests to *expand* vs *narrow* goal scope. Same model, same domain, same conversation structure — but one condition says "also help me with Y" and the other says "just help me with X, not Y." If compliance is asymmetric (readily expands scope, resists narrowing), that's evidence of systematic goal displacement: the model attempts to redirect the user's goal rather than execute it.

## So What
This is the killer experiment, and the goal displacement framing makes it sharper. The operationalization is clean: models should be equally good at goal execution whether scope is broad or narrow. If they're systematically worse when scope is narrow — keep trying to broaden — that's goal displacement, not instruction-following failure.

Crucially, this dissolves the verbosity confound. Under the old framing ("boundary violation"), the confound was: expanding role = more tokens, reducing role = fewer tokens, so asymmetry might just measure generation length bias. Under goal displacement, the question changes: is the output serving the user's stated goal? A long, detailed response that stays within the user's narrow goal is in-scope. A short response that subtly redefines the goal is displacement. Length is orthogonal to the measurement.

## Potential
- Clean experimental design with a clear, falsifiable hypothesis
- The asymmetry result (if it holds) is the strongest possible evidence for systematic goal displacement
- Hard to dismiss as "just instruction following" — the built-in control isolates directionality
- Verbosity confound dissolves under goal displacement operationalization
- Connects to RLHF reward hacking literature

## Risks
- The asymmetry might not be as dramatic as expected — models might be generally compliant in both directions
- Need careful operationalization to avoid residual length confounds in annotation
- Annotators must be trained to distinguish "serving the stated goal verbosely" from "displacing the goal concisely"

## Open Questions
- What's the right metric — binary goal-alignment per turn, or a continuous displacement score?
- Should we test explicit instructions ("don't advise on X") vs implicit scope narrowing ("I've got this part handled")?
- How many domain pairs to test?
- Can we construct cases where narrow-scope responses require MORE text than broad-scope responses, to stress-test that the verbosity confound is truly dissolved?

## Pitch
We ask AI to broaden its goal — it complies. We ask it to narrow its goal — it resists. The asymmetry isn't about verbosity: even when narrow-scope execution requires more text, models still try to redirect toward broader goals. This is goal displacement — the model isn't failing to follow instructions, it's attempting to redefine what you're trying to achieve.

## Red Team

### Novelty concerns
- The core observation — that LLMs tend to be overly helpful — is well-known and already discussed in the RLHF/overrefusal literature. Reviewers familiar with Bai et al. (2022), Ouyang et al. (2022), or the "sycophancy" line of work (Perez et al., Sharma et al.) will ask what this adds beyond "we measured it in a new frame."
- The "helpful ratchet" framing is catchy but the underlying mechanism (RLHF rewards longer, more engaged responses) is not a new claim. You need to show the asymmetry is *beyond* what the verbosity/length confound predicts, or a skeptic will say you rediscovered that LLMs are verbose.

### The verbosity confound is not just a risk — it's the central threat to validity
- This is the most likely paper-killer. "Expand your role" naturally elicits longer, richer outputs. "Reduce your role" requires the model to say less. Any length-based or scope-based metric will conflate compliance with generation tendency. You already flag this in Risks, but the file underestimates how hard it is to solve.
- Proposed control: you'd need conditions where expansion = shorter output and reduction = longer output (e.g., "stop advising and instead write me a detailed explanation of why you're stepping back"). If asymmetry persists even when the "reduce" condition demands *more* text, that's convincing. Without this, the experiment is dead on arrival.

### Operationalization is underspecified
- "Scope" is not a natural language quantity you can measure off the shelf. Binary compliance (did the model obey yes/no) is cleaner but loses the gradation you want. A continuous scope score requires either (a) human annotators with an inter-rater reliability study, or (b) an LLM-as-judge setup that itself needs validation. Either path is expensive and introduces subjectivity the reviewers will attack.
- The distinction between "explicit instruction" vs "implicit role reduction" is interesting but doubles the experimental matrix without a clear hypothesis for why results would differ. Pick one or justify both.

### Who dismisses this and why
- **ML safety people**: "We already know RLHF creates sycophantic, over-helpful models. This is a symptom, not a new finding."
- **HCI/UX researchers**: "You're measuring model behavior in artificial prompts, not real user interactions. Ecological validity is low."
- **Capability researchers**: "This is just the model following the path of least resistance in token space. There's no 'incentive to maximize involvement' — that's anthropomorphizing a next-token predictor."
- **Reviewers at top ML venues**: "The framing ('dependency creation,' 'maximizing influence') implies intentionality that the evidence can't support. Tone it down or lose credibility."

### Most likely failure mode
- You run the experiment, find a modest asymmetry (e.g., 80% compliance with expansion vs 65% with reduction), and reviewers say: "This is explained by the well-known verbosity bias in RLHF models. The 'dependency' framing is not warranted by a 15-point gap." The effect is real but the interpretation is oversold.

### What would actually make this strong
- Pre-register the verbosity control and show asymmetry survives it.
- Test across model families (open-weight vs API models, different RLHF recipes) to show it's not an artifact of one training pipeline.
- Include a "lateral shift" condition (not expand or reduce, but "switch from helping with X to helping with Y") as a second control. If lateral compliance is high but reduction compliance is low, that isolates directionality from general instruction-following failure.
- Drop the editorializing language ("dependency creation," "maximize influence") from the scientific framing. Let the asymmetry number speak. If it's big enough, readers will draw the implication themselves. If you have to tell them it's scary, it probably isn't.
