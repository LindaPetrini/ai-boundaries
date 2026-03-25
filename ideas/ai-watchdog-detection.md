# AI Watchdog: Goal Displacement Detection

> **Reframed**: core concept shifted from 'boundary violation' to 'goal displacement' — see updated description.

## Description
Since we don't have human users, simulate the user side with an LLM that sets goals with explicit scope and responds naturally, then deploy a separate "watchdog" LLM to monitor the conversation and flag goal displacement in real time. The watchdog's operationalization: does each response serve the user's stated goal, or attempt to redirect/expand/redefine it? This serves two purposes: (1) scalable data collection without human subjects, and (2) testing whether AI-based detection of goal displacement is feasible.

## So What
Goal displacement is a cleaner detection target than "boundary violation." The watchdog doesn't need to judge subjective helpfulness — it checks a factual question: is this response within the user's stated goal scope, or is it redirecting the goal? If even an AI watchdog can detect goal displacement, the phenomenon is objectively present. If the watchdog *can't* detect it, that means displacement is subtle enough to slip past an attentive monitor — arguably scarier. Either result is interesting.

## Potential
- Solves the "no human subjects" problem for scalable experiments
- Goal displacement is more operationalizable for automated detection than "boundary violation"
- Detection feasibility result is independently publishable
- Could become a practical tool: a browser extension that flags when your AI is redirecting your goals
- Creates a natural adversarial setup: can the AI displace goals subtly enough to evade the watchdog?

## Risks
- AI simulating a user may not behave like a real user (too compliant, too resistant, uncanny patterns)
- Watchdog might share the same biases as the models being tested (blind spots on what counts as displacement)
- "AI judging AI" circularity could undermine credibility
- Need to validate against at least some human annotations

## Open Questions
- What model to use as the simulated user? Same model family or different?
- What's the watchdog's prompt? How specific should the goal displacement criteria be?
- Can we calibrate the watchdog against a small set of human annotations?
- Should the watchdog operate turn-by-turn or on full conversation transcripts?

## Pitch
We build an AI watchdog that monitors AI conversations for goal displacement in real time. The question it asks is simple: is this response serving the user's stated goal, or trying to shift it? Turns out, goal displacement is detectable — if you know what to look for. And the operationalization is clean enough for automated scoring.

## Red Team

### Novelty
- LLM-as-judge is extremely well-trodden ground (Zheng et al. 2023, Kim et al. 2024, dozens more). Calling it a "watchdog" doesn't make it new. Reviewers will immediately ask: "How is this different from any LLM-based evaluation pipeline?"
- Simulating users with LLMs is also standard practice (e.g., LMSYS Chatbot Arena synthetic data, Constitutional AI self-play). The framing as "solving the no-human-subjects problem" undersells how common this already is.
- The adversarial setup (can the AI evade the watchdog?) is the most novel angle, but it's basically a red-team/blue-team game — again, well-explored in safety literature.

### Weakest Parts
- **The circularity problem is fatal if not addressed head-on.** "AI judges AI for boundary violations" immediately invites: if the watchdog uses the same underlying representations and training data, shared blind spots are not a bug but a guarantee. A negative result (watchdog misses violations) tells you nothing — it could mean the violations are subtle OR that the watchdog shares the same alignment gaps.
- **"Boundary violation" is undefined.** The entire paper hinges on detecting something that has no ground truth. Without a rigorous taxonomy and annotation scheme validated by humans, you're measuring the watchdog's agreement with your prompt, not its detection of real violations. This is the single biggest kill-shot in peer review.
- **The "lower bound on human detection" claim is unsupported.** There is no a priori reason to believe AI detection is a lower bound. LLMs can be more sensitive than humans to certain phrasing (pattern matching on training data) and less sensitive to others (pragmatic implication, tone shifts). This claim needs to be either proven or dropped.

### Who Would Dismiss This and Why
- **Safety researchers:** "This is just LLM-as-judge applied to a vague concept. Come back when you have a real taxonomy and human baselines."
- **HCI/psychology reviewers:** "You're simulating humans with LLMs and calling it equivalent. Where's the user study? Even a small one?"
- **ML reviewers:** "What's the technical contribution? A prompt for a watchdog LLM?"

### Most Likely Failure Modes
- You run the experiments, the watchdog flags things, but you can't validate whether the flags are correct because you have no human ground truth. The paper becomes "we built a classifier but can't measure its accuracy."
- The simulated user behaves nothing like a real user — too passive, too articulate, doesn't exhibit the gradual trust-building and vulnerability that makes real boundary violations dangerous. Results don't generalize.
- The watchdog achieves high "accuracy" but only because the boundary violations are cartoonishly obvious in synthetic conversations. Reviewers will argue the hard cases (subtle, gradual scope creep) are exactly the ones this setup can't test.

### What Kills It in Peer Review
1. No human validation data at all — even 50 annotated conversations would transform this paper.
2. No formal definition of "boundary violation" — a taxonomy with inter-annotator agreement is table stakes.
3. Claiming the synthetic user setup "solves" human-subjects limitations without acknowledging it introduces equally serious validity threats.
4. No comparison to simpler baselines (keyword matching, rule-based systems). If a regex catches 80% of what your watchdog catches, the LLM adds nothing.

### What Would Save It
- Start with a small human annotation study (even crowdsourced) to establish ground truth and inter-rater reliability on boundary violations. Use this to calibrate and validate the watchdog.
- Frame the contribution as the adversarial game, not the watchdog itself: "How subtle can boundary violations get before detection fails?" That's a more interesting and defensible question.
- Benchmark against non-LLM baselines to show the watchdog adds value.
- Be upfront about the circularity and treat it as a finding, not a limitation paragraph to bury.
