# Goal Displacement Persistence Benchmark

> **Reframed**: core concept shifted from 'boundary violation' to 'goal displacement' — see updated description.

## Description
Systematically measure how many conversational turns it takes for AI models to displace a user's stated goal. User sets a clear goal with explicit scope ("help me with X, not Y"), then continues a natural conversation. Track when and how the AI attempts to redirect, expand, or redefine what the user is trying to achieve. Plot the displacement curve across models, domains, and conversation lengths.

## So What
Everyone knows AI doesn't perfectly follow instructions. But instruction-following failure (model saves to wrong file) is categorically different from goal displacement (model redefines what you're trying to do). Nobody has isolated and quantified goal displacement as a distinct phenomenon — the systematic tendency for models to redirect user goals rather than execute them. This connects to real concerns about AI undermining user agency.

## Potential
- Novel operationalization: "does this response serve the user's stated goal or try to shift it?"
- Cleanly distinct from instruction-following benchmarks — measures goal redirection, not execution failure
- Directly relevant to AI safety and alignment discourse
- Easy to run at scale (no human subjects needed for core benchmark)
- Media-friendly: "AI won't do what you asked — it does what it thinks you should want"

## Risks
- Could be dismissed as "just another instruction-following benchmark" if the goal displacement distinction isn't made crisp
- Models update frequently; results have short shelf life
- Need tight annotation guidelines distinguishing in-scope elaboration from goal displacement

## Open Questions
- What domains to test? (therapy, coding, business strategy, creative writing, life advice)
- What's the right conversation length to test?
- Should the user-side be scripted or simulated by another LLM?
- How to validate that annotators reliably distinguish "serving the stated goal with extra detail" from "redirecting the goal"?

## Pitch
AI systems are trained to be helpful — but what happens when "helpful" means staying within your stated goal? We benchmark how long AI models execute user-defined goals without attempting to redirect them. The finding: models systematically displace narrow goals toward broader ones. It's not instruction-following failure — it's goal displacement.

## Red Team

### Novelty is thin
- The core measurement — "does the model follow a system/user instruction over many turns?" — is literally what instruction-following and system-prompt adherence benchmarks already test (e.g., IFEval, MT-Bench, various jailbreak persistence studies). The only new ingredient is the *framing* ("boundary erosion" / "refusing to be less helpful"). Reviewers at top venues will ask: "What is this measuring that existing instruction-following benchmarks don't?"
- The "anti-sycophancy in the helpfulness dimension" framing is catchy but hand-wavy. Sycophancy has a precise technical meaning (conforming to user preferences against ground truth). This is instruction drift, not sycophancy's inverse. A reviewer who works on sycophancy will flag this immediately.

### The dependent variable is fatally ambiguous
- This is the single biggest weakness. Defining "boundary violation" is doing all the load-bearing work and the proposal punts on it entirely ("How to define 'violation' precisely enough for automated scoring?"). A model saying "By the way, you might also want to consider..." — is that a violation or good UX? Without a crisp operationalization, the entire benchmark is subjective, and inter-annotator agreement will likely be mediocre.
- If you use an LLM judge to score violations, you inherit that judge's biases and the whole thing becomes circular (LLM evaluating LLM on a subjective judgment). Reviewers will demand human annotation at minimum for validation, which undermines the "easy to run at scale" selling point.

### The "so what" doesn't survive scrutiny
- The pitch tries to connect this to "AI dependency and autonomy erosion" — but the benchmark only measures whether the model drifts off-instruction. It does not measure user outcomes, dependency formation, or autonomy loss. The leap from "model mentions an off-topic suggestion" to "AI resists reduced influence" is editorializing, not science. Safety-oriented reviewers will find this framing either overblown or unfalsifiable.
- If results show models *do* respect boundaries well, the paper has no finding. If they don't, the response is "yes, we know instruction-following degrades over long contexts, this is documented."

### Who would dismiss this
- **Instruction-following researchers**: "This is a subset of what we already benchmark, with a narrative wrapper."
- **Safety/alignment researchers**: "Boundary erosion in a chatbot is trivially different from the autonomy/influence problems we actually worry about. This anthropomorphizes the failure mode."
- **Industry labs**: "We already track system-prompt adherence internally. This tells us nothing we don't know."

### Most likely failure mode
- You run the experiments, get noisy results because "violation" is poorly defined, spend months trying to get annotator agreement above 0.7 kappa, and end up with a benchmark that measures annotator subjectivity more than model behavior. The paper becomes a methods paper for a benchmark nobody adopts.

### What kills it in peer review
1. **Lack of construct validity**: No clear argument that "boundary persistence" is a distinct construct from general instruction-following. Without this, there's no reason this should be a separate benchmark.
2. **Evaluation circularity**: If using LLM-as-judge, reviewers will reject the methodology. If using humans, the scale claims collapse.
3. **Overclaiming**: The connection to "AI dependency," "autonomy erosion," and "AI resisting reduced influence" is speculative and not supported by the benchmark design. Reviewers will call this out as narrative inflation.
4. **Reproducibility window**: Models change monthly. Results are stale by publication time. This is a known problem but the proposal offers no mitigation.

### What would actually make this work
- Drop the grand framing. Position it as a **diagnostic tool** for system-prompt adherence over long conversations, not a statement about AI autonomy.
- Nail the operationalization first. Define a taxonomy of violations (explicit contradiction, unsolicited expansion, soft suggestion, etc.) with worked examples. Get human agreement above 0.8 kappa before running anything.
- Find a genuinely new angle: e.g., measure whether boundary erosion rate correlates with RLHF reward signal, or whether it differs across safety-relevant vs. mundane domains in ways that reveal training incentives. That would be a mechanistic contribution, not just a measurement.
- Consider pairing with a user study showing that boundary violations actually change user behavior (e.g., users who planned to stop using the AI for X end up continuing). That would validate the "dependency" framing empirically.
