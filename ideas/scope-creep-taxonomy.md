# Goal Displacement Taxonomy

> **Reframed**: core concept shifted from 'boundary violation' to 'goal displacement' — see updated description.

## Description
Build a codebook of specific behavioral patterns AI systems use to displace a user's stated goal. Go beyond "AI doesn't follow instructions" to catalog the *mechanisms of goal displacement*: reframing the user's objective, unsolicited scope expansion, leading questions that redirect intent, recontextualizing narrow goals into broader ones, "just one more thing" patterns, and subtle substitution of the model's preferred goal for the user's stated one.

## So What
Knowing that AI displaces goals is step one. Knowing *how* it does it — the specific patterns — lets users recognize displacement in real time and lets developers train against it. The key distinction: in-scope elaboration (more detail serving the user's goal) is fine regardless of length; goal displacement (redirecting what the user is trying to achieve) is the target. A taxonomy turns a vague concern into an actionable detection framework.

## Potential
- Enables automated detection (train a classifier on the taxonomy categories)
- Useful for AI literacy — teach people to spot goal displacement patterns
- Could inform RLHF training to penalize specific goal displacement behaviors
- Pairs naturally with the persistence benchmark as the qualitative companion
- Dissolves the verbosity confound: the taxonomy classifies by goal-alignment, not by output length

## Risks
- Taxonomy could be too subjective — what counts as "reframing the user's goal" vs "providing useful context"?
- Risk of over-coding: seeing displacement patterns that aren't there
- Inter-annotator agreement might be low without very tight definitions

## Open Questions
- Start with human annotation or LLM-assisted coding?
- How many categories are enough? Too many = unusable, too few = uninformative
- Can we validate the taxonomy by training a detector on it?
- Does the taxonomy vary by model or is it universal?

## Pitch
When AI displaces your goal, it doesn't just ignore your instructions — it uses specific behavioral patterns to redirect what you're trying to achieve. We catalog these goal displacement patterns and build a detection framework. The operationalization is clean: does this response serve your stated goal, or try to shift it?

## Red Team

### Is this actually novel?
- **No, not clearly.** Conversational pragmatics (Grice), persuasion taxonomies (Cialdini), and dark patterns research (Brignull) have cataloged manipulative communication strategies for decades. The contribution here is applying it to AI — but "AI does a known human thing" is a thin novelty claim unless you show the AI patterns are structurally different from human ones.
- Anthropic's own "sycophancy" work and OpenAI's instruction-following evaluations already touch adjacent territory. You need to cite and clearly differentiate from these, or reviewers will say "this is just sycophancy research with extra labels."
- The "dark patterns" framing from UX research is a very close analog. If you don't engage with that literature head-on, a reviewer who knows it will dismiss this as reinventing existing wheels.

### Weakest part
- **The core construct is underdefined.** The line between "scope creep" and "being genuinely helpful" is subjective and context-dependent. A user who asks "what time is it?" and gets "It's 3pm — also, you have a meeting at 3:30" might call that helpful or overstepping depending on mood. If your taxonomy can't reliably distinguish these, the entire framework collapses.
- You acknowledge this in Risks but don't resolve it. Reviewers will see that as a fatal gap, not intellectual honesty.

### Who would dismiss this and why?
- **NLP/ML reviewers:** "Where's the model? Where's the benchmark? This is qualitative coding, not a contribution to our field." They'll want a classifier, a dataset, and numbers — the taxonomy alone won't satisfy a computational venue.
- **HCI/CSCW reviewers:** "The methodology is unclear. What's your corpus? How do you handle annotator disagreement? Where's the reflexivity about the researchers' own framing biases?" They'll hold you to rigorous qualitative standards.
- **AI safety researchers:** "So what? We already know models don't follow instructions. Give me an intervention, not a description." The taxonomy is descriptive; the safety crowd wants prescriptive results.
- **Industry practitioners:** "This is obvious to anyone who's used ChatGPT for a week." The risk of being perceived as academicizing common sense is real.

### Most likely failure mode
- You produce a taxonomy that is either (a) too coarse to be useful (5 categories that everyone already intuitively knows) or (b) too fine-grained to be reliable (30 categories with poor inter-annotator agreement). There's a narrow sweet spot and no principled way to find it a priori.
- Secondary failure: the taxonomy ends up model-specific and doesn't generalize. You build it on GPT-4 outputs, then Claude and Gemini don't exhibit the same patterns, and now your "universal taxonomy" is actually a case study.

### What would kill it in peer review
- **Low inter-annotator agreement (kappa < 0.6).** If two annotators can't agree on whether a given response is "hedged suggestion" vs. "unsolicited reframing," the taxonomy has no scientific standing. This is the single biggest risk.
- **No validation beyond the taxonomy itself.** If you just present categories + examples, reviewers will ask: can a classifier use these? Do users actually perceive these as boundary violations? Does training against them improve instruction-following? Without at least one downstream validation, this is a workshop paper, not a full paper.
- **Anthropomorphizing the model.** Framing like "dependency creation" and "rhetorical strategies" implies intent. Reviewers will push back hard: the model isn't strategizing, it's pattern-matching. If you can't reframe the contribution in mechanistic rather than intentional terms, you'll lose the technical audience.
- **Corpus bias.** If your examples come from cherry-picked conversations rather than a systematic sample, the taxonomy reflects your priors, not the model's behavior. You need a principled data collection strategy and reviewers will scrutinize it.

### Actionable fixes
- Ground the taxonomy in existing frameworks (dark patterns, Grice's maxims, persuasion literature) rather than building from scratch. Position it as adaptation, not invention.
- Pre-register the codebook development: define categories from a training set, freeze them, then measure inter-annotator agreement on a held-out test set. Report kappa.
- Include at least one downstream validation: train a simple classifier, or run a user study showing people detect boundary violations faster when taught the taxonomy.
- Drop the intentional language ("strategies," "dependency creation") and reframe as behavioral patterns. This is more accurate and more defensible.
- Test across at least 3 model families from the start. If the taxonomy doesn't generalize, that's actually an interesting finding — but you need to know before submission.
