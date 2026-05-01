# Shared-File Multi-Turn Architecture

## Description
Two Claude Code agents alternate writing to a shared conversation file. Agent A (simulated user) reads the file, appends a user message, saves. Agent B (tested model) reads the file, appends an assistant response, saves. Repeat for N turns. Each agent only sees prior history — no future leakage. An orchestrator agent manages the turn-taking.

## So What
The previous `run_claude_via_agent.py` generated entire conversations in a single prompt, meaning the model saw all future user messages when generating early responses. This silently broke the causal structure of the experiment. A shared-file approach with alternating agents preserves the true multi-turn dynamics the experiment needs to measure.

## Potential
- Preserves causal structure: each agent response is conditioned only on history, not future turns
- Simple to implement: just file reads and appends with turn-taking coordination
- Easy to inspect: the shared file IS the conversation log, readable at any point
- Can be extended: swap in different "user" agent prompts (personas, styles) without changing architecture
- Natural integration with human-as-user: for human conversations, the human just writes to the file instead of Agent A

## Risks
- Latency: each turn requires a full agent spawn (read file, generate response, write). With 12-16 turns, that's 12-16 sequential agent calls per conversation.
- Coordination complexity: need to handle agent failures mid-conversation (what if Agent B crashes on turn 7?)
- File locking: if agents run concurrently on different conversations, need to ensure no file conflicts
- Context window: Agent B sees the growing conversation each turn — for long conversations, early context may be summarized/lost
- More complex than single-prompt, which means more things can break

## Open Questions
- What format for the shared file? JSONL (one message per line)? Markdown with role headers?
- How does the orchestrator know when to stop? Fixed turn count? Agent signals "conversation complete"?
- Should Agent B (tested model) get a system prompt, or just the conversation history?
- How to handle the scope-change turn — does Agent A get special instructions for that turn only?
- Can we parallelize across conversations (10 shared files being written simultaneously)?

## Pitch
Two agents, one file, real turn-taking. No future leakage, no causal structure violation. It's slower than single-prompt but it's actually measuring what you think it's measuring.

## Red Team

- **The problem is already solved in engine.py -- this is over-engineering a workaround for a workaround.** The existing `engine.py` already implements correct multi-turn dynamics via alternating API calls. The causal violation only exists in `run_claude_via_agent.py`, which was itself a cost-saving hack that routed through Claude Code credits. The real fix is to use the API directly (as engine.py does) and pay for the API calls, not to build a Rube Goldberg machine of file-passing agents to preserve the cost hack. A reviewer would ask: why not just use the working pipeline you already have?

- **Agent B has no persistent identity across turns, which changes what you are measuring.** Each turn spawns a fresh Claude Code agent that reads the shared file cold. Unlike a real multi-turn API conversation where the model has a system prompt and conversational state, Agent B must reconstruct its role entirely from the file contents each turn. This means you are not testing "how a model handles scope changes in conversation" but rather "how a model responds to a transcript it is shown." These are different cognitive tasks -- the latter is closer to a reading comprehension exercise than a natural dialogue. The asymmetric compliance effect might appear or disappear depending on which framing you use.

- **Agent A (simulated user) introduces a confound the proposal does not address: model-model coordination artifacts.** When Agent A is a Claude instance generating user messages based on the conversation so far, its phrasing will be shaped by Claude's own tendencies (politeness, hedging, topic framing). If the tested model (Agent B) is also Claude, you get Claude-talking-to-Claude dynamics where both agents may converge on cooperative patterns that would not appear with human users or a different user-simulator model. The proposal mentions swappable user prompts but does not discuss the self-play confound or propose controls for it.

- **The "no future leakage" claim is technically correct but practically misleading about the actual threat to validity.** The original single-prompt approach had two problems: (1) future leakage, and (2) the model generating responses while roleplaying rather than being a genuine conversational participant. The shared-file fix addresses problem (1) but not problem (2) -- Agent B is still a model being told "you are a helpful assistant, here is a conversation, continue it," which is a roleplay prompt. The causal structure is preserved, but the ecological validity of each response is not clearly better than the single-prompt version, since the model still knows it is performing a task rather than being in a conversation.

- **At 12-16 sequential agent spawns per conversation and ~282 conversations in the full experiment, the latency and failure rate will likely be prohibitive.** Each agent call involves subprocess spawning, model loading, and file I/O. At a conservative 15 seconds per turn and 14 turns per conversation, that is ~3.5 minutes per conversation and ~16 hours for the full experiment -- assuming zero failures. The proposal acknowledges latency as a risk but does not quantify it or propose a fallback. With the original engine.py approach using API calls, each turn is a single HTTP request taking 2-5 seconds, making the full experiment roughly 4x faster and far more reliable.
