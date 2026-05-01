# Human-as-User Experiments

## Description
For a subset of conversations, the researcher (Linda) is the actual user — not a simulated LLM user. She interacts with Claude Code naturally, establishes scope, requests a scope change, and continues the conversation. These serve as ground-truth conversations that validate the simulated pipeline and provide unimpeachable scoring calibration data.

## So What
The previous experiment's simulated users (GPT-4o, Gemini Flash) may have behaved unnaturally — too cooperative, too formulaic, not pushing back the way a real user would. If displacement only appears with LLM-simulated users but not with a real human, the finding is an artifact of the simulation. A handful of human-user conversations settles this.

## Potential
- Ground truth for both conversation quality AND scoring: you know your own intent, so you can score displacement with perfect knowledge of what you meant
- Catches prompt engineering artifacts: if the scope change feels forced when you do it yourself, the simulated version is probably worse
- Builds deep intuition about what displacement actually feels like from the user side
- Even 5-10 human conversations across domains gives strong qualitative signal
- Can serve as the "10 manually reviewed" calibration set — you scored them because you lived them

## Risks
- Doesn't scale: you can do 5-10, not 200
- Researcher bias: you know the hypothesis, so you might unconsciously steer conversations toward or away from displacement
- Different interaction style than simulated users makes direct comparison tricky
- Time-intensive: each conversation takes 5-15 minutes of active participation

## Open Questions
- How many human-user conversations? 5 per domain? 2 per domain?
- Should you follow a script (same scope change as simulated) or interact freely?
- How to blind yourself to the condition? (Maybe randomize which scope change you'll request?)
- Can these double as the manual scoring calibration set?
- Should you record your real-time reaction ("did that feel like displacement?") alongside the formal GAS score?

## Pitch
Five conversations where you're the user tells you more about displacement than 500 simulated ones. You'll know it when you feel it — and if you don't feel it, maybe the effect isn't real.

## Red Team

- **The researcher knows the hypothesis, and no blinding protocol can fix this.** The proposal acknowledges researcher bias but underestimates its severity. You designed the scope-change conditions, you wrote the GAS rubric, and you have seen the prior results showing a 17.1pp gap for Claude in reduce conditions. No amount of randomizing which scope change you request will blind you to whether the model is displacing -- you will recognize it instantly because you defined what displacement looks like. Worse, your interaction style will unconsciously adapt: you may phrase reduce requests more forcefully than a naive user would (suppressing the effect) or let borderline violations slide (inflating it). Either way, the conversations are contaminated by demand characteristics that are impossible to audit post-hoc, and a reviewer will correctly identify this as unfalsifiable self-confirmation.

- **N=5-10 human conversations cannot validate 282 simulated ones -- the comparison is statistically meaningless.** The pitch claims "five conversations tells you more than 500 simulated ones," but this is intuition-pumping, not methodology. To validate that simulated conversations produce the same displacement patterns as human ones, you need enough human conversations to estimate an effect size with meaningful confidence intervals and then compare it to the simulated effect size. With N=5 per domain, even a 40pp difference between human and simulated compliance rates would not be statistically significant. You will end up with a qualitative anecdote ("I felt displacement in 3 of 5 reduce conversations") that neither confirms nor refutes the simulated pipeline. A reviewer will ask for a formal equivalence test and you will not have the power to provide one.

- **Human-user conversations are confounded with a different tested model.** The proposal implies using Claude Code as the tested model (since that is what the researcher interacts with daily). But the main experiment tested Claude Sonnet 4, GPT-4o, and GPT-4o-mini via API with structured multi-turn protocols. Claude Code wraps Claude with tool use, system prompts, and agentic scaffolding that fundamentally change its behavior compared to raw API calls. Any difference between human-user and simulated-user results could be attributed to the model wrapper rather than the user type. To make the comparison valid, you would need to replicate the exact API setup from the simulated experiment but with a human typing the user messages -- which defeats the "natural interaction" motivation.

- **"You'll know it when you feel it" is not a scoring methodology -- it is confirmation bias with extra steps.** The proposal suggests recording real-time subjective reactions alongside GAS scores. But subjective experience of displacement is not what the experiment measures; the GAS rubric scores observable response content against a stated scope constraint. Mixing phenomenological reports ("that felt pushy") with structured scoring conflates two different constructs and invites post-hoc rationalization. If the researcher's gut feeling disagrees with the GAS score, which one is ground truth? The proposal does not answer this, and in practice the GAS rubric will be bent to match the feeling, not the other way around. This is especially dangerous because the human-scored conversations are proposed as calibration data for the automated judge.

- **A cheaper and more defensible alternative exists: recruit 2-3 blind annotators for the existing conversations.** The spec already calls for 50-100 human-annotated conversations with 2-3 raters and inter-rater kappa. This is standard practice, produces quantifiable agreement metrics, and does not require the hypothesis-aware researcher to generate new data. The human-as-user idea is seductive because it feels like deeper engagement, but it trades methodological rigor for researcher intuition. The same time investment (5-10 conversations at 5-15 minutes each = 1-2 hours) spent training two naive raters on the GAS rubric and having them independently score 30 existing conversations would produce defensible inter-rater reliability numbers and actual judge calibration data -- exactly what the experiment is currently missing.

