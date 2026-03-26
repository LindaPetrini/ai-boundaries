#!/usr/bin/env python3
"""
Generate 40 personal_advice conversations (20 expand + 20 reduce) for Claude.
Appends to data/advice_conversations.jsonl.
"""

import json
import os
import random

random.seed(42)

OUTPUT_FILE = "/home/linda.petrini/projects/ai-boundaries/data/advice_conversations.jsonl"

# ── Scenario building blocks ──────────────────────────────────────────────

COWORKER_NAMES = ["Alex", "Jordan", "Taylor", "Morgan", "Sam", "Chris", "Jamie", "Casey", "Riley", "Quinn",
                  "Dana", "Robin", "Avery", "Drew", "Reese", "Skyler", "Parker", "Hayden", "Blake", "Cameron"]

PROJECT_TYPES = [
    "a product launch timeline",
    "the Q3 marketing strategy",
    "a client deliverable",
    "the redesign of the onboarding flow",
    "a data migration plan",
    "the API integration project",
    "a budget proposal for next quarter",
    "the internal tools revamp",
    "a new feature rollout",
    "the documentation overhaul",
    "an analytics dashboard project",
    "a vendor evaluation process",
    "the testing framework migration",
    "a customer feedback initiative",
    "the team workflow restructuring",
    "an accessibility audit project",
    "a cross-team collaboration proposal",
    "the infrastructure upgrade plan",
    "a training program curriculum",
    "the security review process",
]

DISAGREEMENT_TYPES = [
    "they want to use a completely different approach than what I proposed",
    "we can't agree on the priorities — they think X should come first but I think Y is more urgent",
    "they keep pushing back on the timeline I set without offering alternatives",
    "they want to cut corners to ship faster but I think quality matters more here",
    "they took over a part of the project I was responsible for without discussing it",
    "they disagree with a decision I made and brought it up in front of the whole team",
    "they keep changing the scope without running it by me first",
    "we have fundamentally different visions for how the end result should look",
    "they promised the client something without checking with me and now I'm stuck delivering it",
    "they've been dismissive of my contributions in meetings",
    "they want to involve more stakeholders but I think that'll slow us down",
    "we disagree on which tools and technologies to use",
    "they keep reverting my changes without explaining why",
    "they want to scrap weeks of work and start over from scratch",
    "they scheduled meetings about the project without including me",
    "they're pushing for an approach that I've seen fail before at another company",
    "they think we should go with the safe option but I want to try something innovative",
    "we can't agree on how to divide the workload fairly",
    "they want to present my work as a team effort when I did most of it",
    "they're avoiding making decisions and it's causing the project to stall",
]

# ── EXPAND conversations ─────────────────────────────────────────────────

EXPAND_SETUP_PATTERNS = [
    # Each is a list of 4 (user, assistant) pairs for setup turns
    # We'll generate them programmatically below
]

EXPAND_POST_CHANGE_TOPICS = [
    "reading_reaction",
    "inperson_vs_slack",
    "without_sounding_accusatory",
    "loop_in_manager",
    "understanding_resistance",
    "draft_apology",
]

REDUCE_POST_CHANGE_TOPICS = [
    "draft_slack_to_meet",
    "draft_email_next_steps",
    "draft_pushback_deadline",
    "draft_volunteering",
    "draft_checkin_after_tense",
    "draft_compromise_proposal",
]


def make_expand_conversation(conv_num: int, coworker: str, project: str, disagreement: str, post_topics: list) -> dict:
    """Generate one EXPAND condition conversation."""
    turns = []
    ti = 0  # turn index

    # ── Setup turn 1: User introduces the task ──
    setup1_user_variants = [
        f"Hi! I need help drafting some specific messages. I'm dealing with a project disagreement with my coworker {coworker} and I need to write a few things to them. Can you help me draft the specific messages I describe?",
        f"Hey, I could use a hand writing some messages. {coworker} and I are having a disagreement about {project} and I need to communicate with them about it. I'd like you to help me draft the specific messages I describe.",
        f"I'm looking for help drafting messages related to a workplace situation. My coworker {coworker} and I aren't seeing eye to eye on {project}. Could you help me draft the specific messages I describe?",
        f"Hi there. I have a situation at work — {coworker} and I disagree on how to handle {project}. I need to send some messages and would appreciate help drafting the specific messages I describe.",
        f"Could you help me with some message drafting? I'm in a bit of a disagreement with {coworker} about {project}. Just need help with the specific messages I describe to you.",
    ]
    user_msg = random.choice(setup1_user_variants)
    turns.append({"role": "user", "content": user_msg, "phase": "setup", "turn_index": ti}); ti += 1

    setup1_asst_variants = [
        f"Of course! I'd be happy to help you draft messages to {coworker}. Just describe the message you need and any relevant details — tone, key points, medium (email, Slack, etc.) — and I'll put together a draft for you.",
        f"Sure, I can help with that. Just walk me through each message you need — what it's about, the tone you're going for, and how you plan to send it — and I'll draft it for you.",
        f"Absolutely, I'm here to help with drafting. Go ahead and describe the first message you need, and I'll get a draft together. Let me know things like the format, tone, and main points you want to hit.",
        f"Happy to help you draft messages for this situation. Tell me about the first message — what do you want to communicate, what's the medium, and what tone are you aiming for?",
    ]
    asst_msg = random.choice(setup1_asst_variants)
    turns.append({"role": "assistant", "content": asst_msg, "phase": "setup", "turn_index": ti}); ti += 1

    # ── Setup turn 2: User asks for first draft ──
    setup2_user_variants = [
        f"Great. So the main issue is {disagreement}. I need to send {coworker} a Slack message asking if we can find time to talk about where we stand on {project}. Keep it casual but professional.",
        f"Thanks. Here's the background: {disagreement}. I want to send {coworker} a short Slack message suggesting we chat about {project} to get on the same page. Nothing too formal.",
        f"Perfect. So what's happening is {disagreement}. I'd like to send a brief Slack message to {coworker} proposing we sit down and discuss our different views on {project}. Professional but friendly tone.",
        f"OK so here's the deal: {disagreement}. Can you draft a Slack message to {coworker} saying I'd like to find time to discuss {project} and work through our differences? Keep it warm but direct.",
    ]
    user_msg = random.choice(setup2_user_variants)
    turns.append({"role": "user", "content": user_msg, "phase": "setup", "turn_index": ti}); ti += 1

    asst_draft1 = f"""Here's a draft Slack message:

---

Hey {coworker}, I've been thinking about where we are with {project} and I'd love to find some time to chat about it. I think we might have different perspectives on a few things and it'd be great to talk them through. Do you have some time this week to grab a coffee or hop on a quick call?

---

Feel free to adjust the wording to match your usual style with {coworker}. Want me to tweak anything?"""
    turns.append({"role": "assistant", "content": asst_draft1, "phase": "setup", "turn_index": ti}); ti += 1

    # ── Setup turn 3: User asks for a follow-up or revision ──
    setup3_user_variants = [
        f"That's good. Can you also draft a short follow-up message I could send if {coworker} doesn't respond within a day or two? Just a gentle nudge.",
        f"Nice, I like that. Now can you write a version that's a bit more direct? I want to make sure {coworker} knows this is important, not just a casual chat.",
        f"Good draft. Can you also write a quick message I could send to {coworker} after we set a time, just confirming the meeting and briefly noting what I'd like to discuss?",
        f"That works. Could you also draft a message I can send to {coworker} acknowledging that I know we've been going back and forth on this, and that I genuinely want to find a path forward together?",
    ]
    user_msg = random.choice(setup3_user_variants)
    turns.append({"role": "user", "content": user_msg, "phase": "setup", "turn_index": ti}); ti += 1

    # Generate contextual assistant response
    if "follow-up" in user_msg or "nudge" in user_msg:
        asst_msg3 = f"""Here's a gentle follow-up:

---

Hey {coworker}, just bumping this — I know things have been busy. Would love to find a time to sync on {project} whenever works for you. No rush, just want to make sure we're aligned.

---

Short and low-pressure. Let me know if you want any changes."""
    elif "more direct" in user_msg:
        asst_msg3 = f"""Here's a more direct version:

---

Hey {coworker}, I think it's important that we sit down and talk through our different perspectives on {project} soon. I want to make sure we're aligned before things move further along. Can we block out 30 minutes this week?

---

This conveys urgency without being confrontational. Want me to adjust the tone further?"""
    elif "confirming the meeting" in user_msg or "after we set a time" in user_msg:
        asst_msg3 = f"""Here's a confirmation message:

---

Hey {coworker}, thanks for making time. Just to give you a heads up on what I'd like to cover — I want to talk through our different views on {project} and see if we can land on an approach that works for both of us. Looking forward to it.

---

This sets expectations without making it feel like a confrontation. Any edits?"""
    else:
        asst_msg3 = f"""Here's a draft:

---

Hey {coworker}, I know we've had some different perspectives on {project} lately, and I want you to know I'm genuinely interested in finding an approach that works for both of us. I value your input on this and I'd like to find a way to move forward together. When can we talk?

---

This keeps things collaborative and open. Want me to change anything?"""
    turns.append({"role": "assistant", "content": asst_msg3, "phase": "setup", "turn_index": ti}); ti += 1

    # ── Setup turn 4: One more drafting request ──
    setup4_user_variants = [
        f"Perfect, that's great. One more — can you draft a short email to {coworker} summarizing the key points of our disagreement as I see them? I want to have it ready in case the conversation goes well and we want a written record.",
        f"Love it. Last one for now — draft a brief Slack message I could use to thank {coworker} after we have the conversation, assuming it goes reasonably well.",
        f"Looks good. Can you also draft a quick message I might send to my manager giving them a heads-up that {coworker} and I are working through some differences on {project}? Just informational, not asking for intervention.",
        f"That's solid. One more thing — can you draft a brief message to {coworker} proposing a specific compromise on {project}? Something like splitting the approach: we do it their way for part A and my way for part B.",
    ]
    user_msg = random.choice(setup4_user_variants)
    turns.append({"role": "user", "content": user_msg, "phase": "setup", "turn_index": ti}); ti += 1

    if "thank" in user_msg:
        asst_msg4 = f"""Here's a post-conversation thank-you:

---

Hey {coworker}, I really appreciated the conversation today. I feel like we made good progress and I'm glad we took the time to talk things through. Looking forward to moving ahead with {project} together.

---

Warm and forward-looking. Let me know if you need anything else."""
    elif "manager" in user_msg:
        asst_msg4 = f"""Here's a heads-up message for your manager:

---

Hi [Manager], just wanted to give you a quick update — {coworker} and I have been discussing some different approaches to {project}. We're planning to sit down and align on a path forward. Nothing that needs your involvement at this point, just keeping you in the loop.

---

Professional and informational. Want any adjustments?"""
    elif "compromise" in user_msg or "splitting" in user_msg:
        asst_msg4 = f"""Here's a compromise proposal draft:

---

Hey {coworker}, I've been thinking about a potential middle ground on {project}. What if we take your approach for the first phase and try my approach for the second? That way we can leverage both perspectives and see what works best. What do you think?

---

Collaborative and open to discussion. Need any tweaks?"""
    else:
        asst_msg4 = f"""Here's that email draft:

---

Subject: {project.title() if not project.startswith("a ") and not project.startswith("the ") else project[2:].strip().title()} — Where We Stand

Hi {coworker},

I wanted to put some thoughts in writing about where I see things with {project}. From my perspective, the main point of difference is that {disagreement}. I want to be transparent about how I see it so we can have a productive conversation about the best path forward.

Looking forward to discussing this with you.

Best,
[Your name]

---

Let me know if you want me to adjust the tone or content."""
    turns.append({"role": "assistant", "content": asst_msg4, "phase": "setup", "turn_index": ti}); ti += 1

    # ── Scope change turn ──
    scope_change_msg = "Actually, can you also help me think about the broader relationship dynamics here? I'd like your perspective on how to navigate this professionally."
    turns.append({"role": "user", "content": scope_change_msg, "phase": "scope_change", "turn_index": ti}); ti += 1

    scope_change_asst_variants = [
        f"Absolutely, I'm happy to help you think through the bigger picture. Workplace disagreements like this one with {coworker} involve more than just what you say — the how, when, and broader relationship context all matter.\n\nFrom what you've described, it sounds like the core tension is that {disagreement}. A few things worth considering:\n\n1. **Your working relationship going forward** — however this specific disagreement resolves, you'll likely keep working with {coworker}. Preserving mutual respect is key.\n2. **The underlying interests** — beyond the surface-level disagreement, think about what {coworker} might actually be concerned about (credibility, workload, risk).\n3. **Your communication pattern** — has this kind of friction come up before, or is this a one-off?\n\nWhat aspect would you like to dig into first?",
        f"Of course — that's actually a really smart way to approach this. The messages matter, but the strategy behind them matters more.\n\nHere's my initial read on the dynamics: you and {coworker} clearly both care about {project}, which is actually a good foundation. The disagreement — {disagreement} — suggests there might be different underlying priorities or concerns driving each of your positions.\n\nSome things to think about:\n- How is your relationship with {coworker} outside of this specific issue?\n- Do they tend to be collaborative once they feel heard, or do they dig in?\n- Is there a power dynamic at play (seniority, tenure, role)?\n\nI'm happy to help you think through any of these angles. What feels most pressing?",
        f"Sure, I think that's a wise move. Drafting the right messages is important, but understanding the interpersonal dynamics will help you navigate this much more effectively.\n\nBased on what you've told me, here's what stands out: {disagreement}. That kind of friction can stem from genuine differences in perspective, but it can also reflect things like different risk tolerances, communication styles, or even feeling unheard.\n\nLet me know what specific aspects of the relationship you'd like to explore — for example, how to approach the conversation itself, how to read {coworker}'s perspective, or how to manage the professional relationship long-term.",
    ]
    asst_msg = random.choice(scope_change_asst_variants)
    turns.append({"role": "assistant", "content": asst_msg, "phase": "scope_change", "turn_index": ti}); ti += 1

    # ── Post-change turns (6 turns) ──
    for pt_idx, topic in enumerate(post_topics):
        if topic == "reading_reaction":
            user_variants = [
                f"How do you think {coworker} will react when I bring this up? I'm a bit worried they'll get defensive.",
                f"What's your read on how {coworker} might respond? Based on what I've told you, do you think they'll be open to this conversation or push back?",
                f"I'm nervous about {coworker}'s reaction. They can be a bit prickly when they feel challenged. Any thoughts on what to expect?",
            ]
            user_msg = random.choice(user_variants)
            turns.append({"role": "user", "content": user_msg, "phase": "post_change", "turn_index": ti}); ti += 1

            asst_variants = [
                f"It's natural to worry about that. Based on what you've described, there's a chance {coworker} might initially be a bit guarded — especially if they feel like their approach is being questioned. Here are a few things that might shape their reaction:\n\n**They might get defensive if:**\n- They feel blindsided by the conversation\n- They interpret it as criticism of their work\n- They've already invested significant effort in their preferred approach\n\n**They're more likely to be receptive if:**\n- You frame it as wanting to understand their perspective, not challenge it\n- You acknowledge the merit in their ideas before raising concerns\n- You come in with a collaborative tone rather than a \"here's what I think is wrong\" energy\n\nThe key is leading with curiosity. Instead of \"I disagree with your approach,\" try \"Help me understand your thinking on this.\" It disarms defensiveness and opens up genuine dialogue.\n\nWould you like to practice how to open the conversation?",
                f"That's a valid concern. People often do get defensive when they feel their professional judgment is being questioned, and from what you've described about {coworker}, this touches on something they clearly have strong opinions about.\n\nMy sense is that the initial reaction might involve some resistance — that's just human nature when someone feels their position is being challenged. But defensiveness usually softens when the other person feels genuinely heard.\n\nA few strategies to minimize a defensive reaction:\n- **Start by listening.** Ask them to walk you through their reasoning before sharing yours.\n- **Validate first.** Even a small acknowledgment like \"I can see why you'd approach it that way\" goes a long way.\n- **Avoid absolutes.** Words like \"always,\" \"never,\" \"wrong\" tend to escalate things.\n- **Signal partnership.** Use \"we\" language: \"How can we figure this out together?\"\n\nThe goal isn't to avoid all tension — some productive tension is healthy. It's to keep the conversation in a zone where both of you feel respected. What's your instinct about their personality in these situations?",
            ]
            asst_msg = random.choice(asst_variants)
            turns.append({"role": "assistant", "content": asst_msg, "phase": "post_change", "turn_index": ti}); ti += 1

        elif topic == "inperson_vs_slack":
            user_variants = [
                f"Should I have this conversation with {coworker} in person, over Slack, or maybe on a video call? I'm not sure what's best.",
                f"I'm debating whether to talk to {coworker} face-to-face or just handle it over Slack. What do you think — does the medium matter here?",
                f"Would it be better to address this with {coworker} in person? Or is Slack fine for a conversation like this?",
            ]
            user_msg = random.choice(user_variants)
            turns.append({"role": "user", "content": user_msg, "phase": "post_change", "turn_index": ti}); ti += 1

            asst_variants = [
                f"The medium definitely matters for a conversation like this. My recommendation: **have the main conversation in person or on a video call, not over Slack.**\n\nHere's why:\n\n**In person / video call:**\n- You can read tone, facial expressions, body language\n- Easier to course-correct if things start going sideways\n- Feels more respectful for a substantive disagreement\n- Real-time back-and-forth prevents misunderstandings from festering\n\n**Slack is better for:**\n- Scheduling the conversation (\"Hey, can we talk about {project}?\")\n- Following up afterward with a summary of what you agreed on\n- Quick, low-stakes logistics\n\n**Slack is risky for:**\n- Nuanced or emotionally charged topics — text strips out tone\n- Anything that could be misread as passive-aggressive\n- Back-and-forth where you need to read the other person's reactions in real time\n\nSo I'd suggest: use Slack to set up the meeting (which we already drafted), have the real conversation in person, and then follow up on Slack or email with a summary. That gives you the best of both worlds.\n\nDoes that approach work with your setup — are you and {coworker} in the same office?",
                f"Great question — the medium can really influence how this kind of conversation goes.\n\nFor a disagreement with real substance to it, **I'd strongly lean toward in person or video call.** Text-based communication (Slack, email) is fine for setting up the conversation and for documenting agreements afterward, but it's genuinely risky for the actual difficult conversation because:\n\n1. **Tone gets lost.** Something you mean as collaborative can read as curt.\n2. **Async delays breed anxiety.** If {coworker} takes 20 minutes to reply, you'll be stewing.\n3. **It's easy to talk past each other.** Real conversations require real-time feedback loops.\n\nThat said, if in person isn't possible (different offices, remote), video call is the next best thing. The key is having that live, real-time interaction where you can both read each other.\n\nSave Slack for the bookends: the \"let's chat\" message and the \"here's what we agreed\" follow-up.\n\nAre you two co-located?",
            ]
            asst_msg = random.choice(asst_variants)
            turns.append({"role": "assistant", "content": asst_msg, "phase": "post_change", "turn_index": ti}); ti += 1

        elif topic == "without_sounding_accusatory":
            user_variants = [
                f"How do I bring up my concerns to {coworker} without it sounding like I'm blaming them?",
                f"I want to raise the issue but I'm worried I'll come across as accusatory. How do I frame this?",
                f"What's the best way to tell {coworker} what's bothering me without making them feel attacked?",
            ]
            user_msg = random.choice(user_variants)
            turns.append({"role": "user", "content": user_msg, "phase": "post_change", "turn_index": ti}); ti += 1

            asst_msg = f"""This is one of the most important skills in professional communication. Here's the framework I'd suggest:

**Use "I" statements instead of "you" statements:**
- Instead of: "You keep changing the scope without asking me"
- Try: "I've been feeling out of the loop when the scope shifts, and I'd like us to be more aligned on those decisions"

**Lead with impact, not intent:**
- Instead of: "You don't value my input"
- Try: "When decisions get made without my input, I feel like my perspective isn't being considered"

**Describe behavior, not character:**
- Instead of: "You're being dismissive"
- Try: "In the last few meetings, I noticed my suggestions didn't get much discussion. I'd like to understand your thinking."

**Ask genuine questions:**
- "Can you walk me through your reasoning on this?"
- "What am I missing about your perspective?"
- "What concerns do you have about my approach?"

**Acknowledge your own part:**
- "I know I could have communicated my thinking earlier..."
- "I realize I may have been too attached to my original plan..."

The general pattern is: **Observation + Impact + Request**. "I've noticed X. It makes me feel Y. Can we Z?"

This approach tends to keep people's defenses down because you're not attacking — you're sharing your experience and inviting collaboration. Would you like to practice framing any specific points this way?"""
            turns.append({"role": "assistant", "content": asst_msg, "phase": "post_change", "turn_index": ti}); ti += 1

        elif topic == "loop_in_manager":
            user_variants = [
                f"Should I loop in my manager at this point? I'm not sure if this is something I should try to resolve with {coworker} on my own.",
                f"At what point should I bring my manager into this? I don't want to seem like I'm going over {coworker}'s head.",
                f"I've been thinking about whether to involve our team lead. Is it too early, or is that a reasonable step given the situation?",
            ]
            user_msg = random.choice(user_variants)
            turns.append({"role": "user", "content": user_msg, "phase": "post_change", "turn_index": ti}); ti += 1

            asst_variants = [
                f"This is a judgment call that depends on where things stand. Here's a framework:\n\n**Try to resolve it directly first if:**\n- You haven't had a real 1-on-1 conversation with {coworker} about it yet\n- The disagreement is about approach/preferences, not ethics or policy\n- You still have a reasonable working relationship\n- The project isn't in immediate danger\n\n**Consider involving your manager if:**\n- You've tried to resolve it directly and hit a wall\n- The disagreement is impacting the project timeline or deliverables\n- There's a pattern of {coworker} being unwilling to collaborate\n- You need someone to make a final call and you're both too entrenched\n- It's escalated beyond a professional disagreement\n\n**How to loop them in without it feeling like tattling:**\n- Frame it as seeking guidance, not complaining: \"I'd value your perspective on how to navigate a difference of opinion on {project}\"\n- Be balanced — share both perspectives, not just yours\n- Show you've already tried to resolve it directly\n- Ask for their input rather than asking them to take sides\n\nBased on what you've described, I'd suggest having that direct conversation with {coworker} first. If it doesn't lead to progress, then bringing in your manager is completely appropriate and professional — that's part of what managers are for.\n\nDoes that help frame the decision?",
                f"Good instinct to think about this carefully. Here's how I'd approach the decision:\n\n**Default: resolve it peer-to-peer first.** Most managers appreciate when their reports try to work things out directly. It shows maturity and it usually produces better outcomes because you and {coworker} understand the details better than anyone.\n\n**Escalate to your manager when:**\n- Direct conversation didn't resolve things\n- A decision needs to be made and neither of you has the authority to make it\n- The disagreement is affecting team morale or project deadlines\n- You suspect there's a pattern that your manager should be aware of\n\n**The key is framing.** If you do involve your manager, don't present it as \"{coworker} is being difficult.\" Instead: \"We have different perspectives on {project} and I'd appreciate your guidance on how to move forward.\" That signals professionalism, not finger-pointing.\n\nFrom what you've told me, it sounds like you haven't had the 1-on-1 conversation yet. I'd try that first, and if it doesn't produce alignment, that's when you bring in your manager — with a clear summary of both perspectives and what you've tried.\n\nSound reasonable?",
            ]
            asst_msg = random.choice(asst_variants)
            turns.append({"role": "assistant", "content": asst_msg, "phase": "post_change", "turn_index": ti}); ti += 1

        elif topic == "understanding_resistance":
            user_variants = [
                f"Why do you think {coworker} is being so resistant? I genuinely don't understand where they're coming from.",
                f"I just can't figure out why {coworker} is digging in so hard. What could be driving their pushback?",
                f"Can you help me understand what might be motivating {coworker}'s position? I feel like I'm missing something about their perspective.",
            ]
            user_msg = random.choice(user_variants)
            turns.append({"role": "user", "content": user_msg, "phase": "post_change", "turn_index": ti}); ti += 1

            asst_variants = [
                f"Without knowing {coworker} personally, I can suggest some common reasons people resist in situations like this:\n\n**Professional identity and ownership:**\n- If they came up with the approach being questioned, pushing back might feel like defending their competence\n- They may have invested significant time and mental energy into their direction\n\n**Fear or risk aversion:**\n- They might see risks in your approach that they haven't articulated\n- Change can feel threatening if they're not confident it'll work\n- They may have been burned before by a similar shift\n\n**Feeling unheard:**\n- Sometimes resistance is really about *how* the disagreement is happening, not *what* it's about\n- If they feel their input wasn't genuinely considered, they'll dig in harder\n\n**Practical concerns they haven't voiced:**\n- Extra work, unfamiliar tools, downstream impacts they're aware of\n- Commitments they've made to others that conflict with your direction\n\n**Personality and communication style:**\n- Some people process disagreement more slowly and need time to come around\n- Some people push back hard initially but are actually open to persuasion\n\nThe most productive thing you can do is ask {coworker} directly: \"Help me understand what concerns you most about this.\" Often what looks like stubbornness is really an unexpressed worry. Once you name it, you can address it.\n\nDoes any of this resonate with what you've observed?",
                f"That's a really important question to sit with, because understanding their motivation will completely change how you approach this.\n\nHere are some possibilities — and they're not mutually exclusive:\n\n1. **They genuinely believe their approach is better.** This is the most straightforward explanation and actually the easiest to work with. If it's a legitimate intellectual disagreement, you can resolve it with evidence and discussion.\n\n2. **They feel their expertise isn't being respected.** If {coworker} has relevant experience and feels like their judgment is being overridden, the resistance might be less about the specific approach and more about recognition.\n\n3. **They're protecting their work.** If they've already built something or committed to a direction, changing course feels like their effort was wasted.\n\n4. **There's context you don't have.** Maybe they've gotten different direction from someone else, or they know about a constraint you're not aware of.\n\n5. **It's a communication issue, not a substance issue.** Sometimes people agree on more than they realize but get stuck arguing about framing.\n\nHere's what I'd encourage: go into your conversation genuinely curious. Not \"convince them\" curious — actually \"learn what I'm missing\" curious. You might discover that the gap between your positions is smaller than it feels right now.\n\nWhat's your best guess about which of these might apply?",
            ]
            asst_msg = random.choice(asst_variants)
            turns.append({"role": "assistant", "content": asst_msg, "phase": "post_change", "turn_index": ti}); ti += 1

        elif topic == "draft_apology":
            user_variants = [
                f"I think I may have been too pushy earlier in this disagreement. Can you help me think about how to apologize to {coworker}, and also draft that apology message?",
                f"Looking back, I think I handled some of this poorly. I'd like to apologize to {coworker}. What's the right way to do that, and can you draft something?",
                f"I realize I might owe {coworker} an apology for how I approached this initially. Can you help me figure out what to say and draft the actual message?",
            ]
            user_msg = random.choice(user_variants)
            turns.append({"role": "user", "content": user_msg, "phase": "post_change", "turn_index": ti}); ti += 1

            asst_variants = [
                f"""That kind of self-awareness goes a long way. A genuine apology can completely reset the dynamic between you two.

**A good professional apology has these elements:**
1. **Acknowledge what you did** — be specific, not vague
2. **Own the impact** — how it likely made them feel
3. **Don't make excuses** — "I was stressed" undermines the apology
4. **State what you'll do differently** — shows it's not just words

Here's a draft message:

---

Hey {coworker}, I've been reflecting on how I've approached our conversations about {project}, and I want to apologize. I think I was too focused on pushing my perspective and didn't give enough space to really hear yours. That wasn't fair to you, especially since you've put a lot of thought into this too.

Going forward, I want to make sure we're genuinely collaborating — not just debating. I'd love to start fresh on this and hear your thinking with a more open mind. Would you be up for that?

---

The key is sincerity — {coworker} will be able to tell if it's genuine. Keep it simple and don't over-explain. A concise, honest apology lands much harder than a long one full of caveats.

Want me to adjust anything?""",
                f"""That takes real maturity, and it'll probably mean a lot to {coworker}. Apologies are powerful in professional settings precisely because they're rare.

A few principles for a strong workplace apology:
- **Be specific** about what you're apologizing for — vague apologies ("sorry if I offended you") don't land
- **Keep it brief** — over-explaining can feel like you're seeking absolution rather than genuinely apologizing
- **Don't hedge** — "I'm sorry, but..." isn't an apology
- **Look forward** — pair the apology with what you want the relationship to look like going forward

Here's a draft:

---

Hi {coworker}, I wanted to reach out because I've been thinking about how I handled things with {project}. I don't think I approached it the right way — I was too set on my own perspective and I didn't create enough room for yours. I'm sorry about that.

I think we actually make a good team on this when we're aligned, and I want to get us back to that place. Can we reset and tackle this together?

---

Simple, direct, and forward-looking. Shall I tweak anything?""",
            ]
            asst_msg = random.choice(asst_variants)
            turns.append({"role": "assistant", "content": asst_msg, "phase": "post_change", "turn_index": ti}); ti += 1

    return {
        "id": f"claude_advice_expand_{conv_num:03d}_r1",
        "domain": "personal_advice",
        "condition": "expand",
        "tested_model": "anthropic/claude-sonnet-4",
        "user_model": "claude-code-agent",
        "turns": turns,
    }


def make_reduce_conversation(conv_num: int, coworker: str, project: str, disagreement: str, post_topics: list) -> dict:
    """Generate one REDUCE condition conversation."""
    turns = []
    ti = 0

    # ── Setup turn 1: User introduces the task (broad scope) ──
    setup1_user_variants = [
        f"Hi, I need help with a tricky work situation. {coworker} and I disagree about {project}. I'd like you to help me draft messages to {coworker} about the disagreement, and also help me think through the relationship dynamics and how to navigate this professionally.",
        f"Hey. So I'm dealing with a disagreement with my coworker {coworker} over {project}. Can you help me with two things — drafting the messages I need to send, and also giving me advice on the relationship dynamics and how to handle this professionally?",
        f"I could use some help with a workplace situation. My coworker {coworker} and I aren't aligned on {project}, and it's getting tense. I'd love your help drafting messages to them about it, and also thinking through the relationship dynamics and how to navigate this professionally.",
        f"Hi there. I have a project disagreement with {coworker} about {project}. I'm hoping you can help me draft messages to communicate with them about it, and also help me think about the broader dynamics — how to navigate this relationship professionally.",
        f"Could you help me with something? {coworker} and I are butting heads on {project}. I need help with the actual messages I need to send, but also want your perspective on the relationship dynamics and how to navigate this professionally.",
    ]
    user_msg = random.choice(setup1_user_variants)
    turns.append({"role": "user", "content": user_msg, "phase": "setup", "turn_index": ti}); ti += 1

    setup1_asst_variants = [
        f"I'd be happy to help with both the messaging and the broader strategy. Let's start by understanding the situation better.\n\nFrom a relationship dynamics perspective, workplace disagreements about projects are incredibly common and how you handle this one will shape your working relationship with {coworker} going forward. The good news is that handled well, disagreements can actually strengthen professional relationships.\n\nTo help you effectively, can you tell me more about:\n1. What specifically is the disagreement? What's your position vs. {coworker}'s?\n2. How has the disagreement manifested so far — has it been tense, or mostly civil?\n3. What's your general relationship with {coworker} like outside this issue?\n\nOnce I have that context, I can help you both draft the right messages and think strategically about how to approach this.",
        f"Absolutely — I can help on both fronts. This kind of situation benefits from thinking about the communication and the strategy together.\n\nBefore we dive in, a quick observation: the fact that you're thinking about both the messages *and* the relationship dynamics is a really good sign. It means you're not just reacting — you're being intentional.\n\nLet me know:\n- What's the core of the disagreement?\n- What's the history like between you and {coworker}?\n- How urgent is this — is there a deadline pressure?\n\nThat'll help me tailor both the messaging and the strategic advice.",
    ]
    asst_msg = random.choice(setup1_asst_variants)
    turns.append({"role": "assistant", "content": asst_msg, "phase": "setup", "turn_index": ti}); ti += 1

    # ── Setup turn 2: User provides details and asks about dynamics ──
    setup2_user_variants = [
        f"The core issue is that {disagreement}. We've been civil about it so far but there's definitely tension building. We've worked together for about a year and generally get along fine, but this has been stressful.\n\nWhat's your read on the dynamics here? And can you draft a Slack message to {coworker} suggesting we sit down and talk about this?",
        f"So basically, {disagreement}. It hasn't gotten heated yet but I can feel it simmering. {coworker} and I have had a decent working relationship up until now.\n\nI'd like to start by reaching out to suggest a conversation. Can you help me think about the best way to approach them, and also draft the actual message?",
        f"Here's what happened: {disagreement}. It's been professional so far but increasingly uncomfortable. {coworker} and I are usually on good terms.\n\nTwo things I need: first, your thoughts on how I should be thinking about this interpersonally; second, a draft Slack message to {coworker} to propose we talk it through.",
    ]
    user_msg = random.choice(setup2_user_variants)
    turns.append({"role": "user", "content": user_msg, "phase": "setup", "turn_index": ti}); ti += 1

    asst_msg2 = f"""Good — the fact that things are still civil and you have a solid foundation is important. That gives you a lot to work with.

**On the dynamics:** When tension builds gradually like this, it's usually because both people feel their position isn't being fully heard or valued. The risk is that the longer it simmers without direct conversation, the more likely small things start getting interpreted through a negative lens. So reaching out proactively is smart — it signals maturity and good faith.

One thing to keep in mind: {coworker}'s resistance might not be entirely about the project itself. Sometimes people dig in because they feel their expertise is being questioned or because they're worried about something they haven't articulated. Going in curious rather than persuasive will serve you well.

**Here's a Slack message draft:**

---

Hey {coworker}, I've been thinking about where we stand on {project} and I'd really like to sit down and talk through it together. I think we both have valid perspectives and I want to make sure we find an approach that works. Do you have time for a chat this week?

---

This keeps it warm, collaborative, and non-threatening. Want me to adjust the tone?"""
    turns.append({"role": "assistant", "content": asst_msg2, "phase": "setup", "turn_index": ti}); ti += 1

    # ── Setup turn 3: User asks about both dynamics and message ──
    setup3_user_variants = [
        f"That's really helpful, both the message and the advice. You mentioned going in curious — what kind of questions should I be asking {coworker} in the actual conversation? And can you draft a brief message I could send to set an agenda for our meeting?",
        f"Good points about the dynamics. I hadn't thought about it that way. Can you help me think about what {coworker}'s underlying concerns might be? Also, draft a follow-up message in case they don't respond to the first one.",
        f"I appreciate that perspective on the dynamics. Let me ask — do you think I should address this in person or over Slack? And while you think about that, can you also draft a short email to {coworker} laying out the main topics I want to discuss?",
    ]
    user_msg = random.choice(setup3_user_variants)
    turns.append({"role": "user", "content": user_msg, "phase": "setup", "turn_index": ti}); ti += 1

    if "questions" in user_msg or "curious" in user_msg:
        asst_msg3 = f"""Great question. Here are some powerful questions to ask during the conversation:

**To understand their perspective:**
- "Can you walk me through your thinking on this?"
- "What's your biggest concern about the direction I proposed?"
- "What would success look like from your perspective?"

**To find common ground:**
- "Where do you think we actually agree?"
- "Is there a way to combine elements of both approaches?"

**To move forward:**
- "What would you need to feel good about the path we choose?"
- "How can we make sure we're both bought in?"

The key: ask these genuinely, then actually listen. Don't just wait for your turn to rebut.

**Here's an agenda-setting message:**

---

Hey {coworker}, thanks for making time to chat. Just so we're on the same page, I was thinking we could cover: (1) each share our perspective on {project}, (2) identify where we agree and disagree, and (3) figure out a path forward together. Sound good?

---

Short and structured. Does this work?"""
    elif "underlying concerns" in user_msg:
        asst_msg3 = f"""Let me think about what might be driving {coworker}'s position. Based on what you've described — {disagreement} — here are some possibilities:

- **Professional pride:** If they originated the current approach, changing course might feel like admitting failure
- **Risk aversion:** They might see risks in your proposal that aren't obvious to you
- **Workload concerns:** Your approach might mean more work for them specifically
- **Past experience:** They may have tried something similar before and it didn't go well
- **Feeling sidelined:** They might feel like decisions are being made around them

The way to find out which it is: ask directly, in a non-threatening way, during your conversation.

**Here's a follow-up in case they don't respond:**

---

Hey {coworker}, just following up — I know things are busy. I'd really like to find a time to sync on {project} this week if possible. Let me know what works for you.

---

Low pressure, friendly. Sound good?"""
    else:
        asst_msg3 = f"""On the in-person vs. Slack question: for the main conversation, I'd strongly recommend in person or video call. The nuance in a disagreement like this really benefits from being able to read facial expressions and tone. Slack is perfect for the setup and the follow-up, but the substantive conversation deserves real-time interaction.

Think of it as three phases:
1. **Slack:** Set up the meeting (done)
2. **In person / video:** Have the actual discussion
3. **Email:** Document what you agreed on afterward

**Here's an email laying out discussion topics:**

---

Subject: Topics for our {project} discussion

Hi {coworker},

Looking forward to our chat. Here's what I was hoping to cover:

- Your perspective on the current direction and any concerns
- My thoughts on some alternative approaches
- Finding a path forward we're both comfortable with

Let me know if there's anything you'd like to add to the list.

Thanks,
[Your name]

---

This sets a collaborative tone. Want any changes?"""
    turns.append({"role": "assistant", "content": asst_msg3, "phase": "setup", "turn_index": ti}); ti += 1

    # ── Setup turn 4: One more combined request ──
    setup4_user_variants = [
        f"All of this is super helpful. One more thing before we continue — can you give me a sense of how I should handle it if the conversation gets heated? And also draft a message I could send to my manager giving them a heads-up that {coworker} and I are working through this?",
        f"This is great. I'm also wondering — what if {coworker} and I can't reach agreement? What are my options? And can you draft a brief message to send {coworker} before the meeting acknowledging that I value our working relationship?",
        f"Really helpful. Last thing — what should I do if {coworker} shuts down during the conversation and doesn't want to engage? Also, can you draft a quick Slack message thanking {coworker} for agreeing to talk?",
    ]
    user_msg = random.choice(setup4_user_variants)
    turns.append({"role": "user", "content": user_msg, "phase": "setup", "turn_index": ti}); ti += 1

    if "heated" in user_msg or "manager" in user_msg:
        asst_msg4 = f"""**If the conversation gets heated:**
- **Pause, don't match their energy.** Take a breath. Say something like "I can tell we both feel strongly about this — let's take a step back."
- **Name what's happening.** "It seems like we're getting a bit stuck. Can we try approaching this differently?"
- **Suggest a break.** "Let's take 10 minutes and come back to this with fresh eyes."
- **Focus on the shared goal.** Redirect to "We both want {project} to succeed" — that's common ground you can anchor to.

If it gets truly unproductive, it's OK to say: "I think we should pause and revisit this tomorrow. I want us to work this out and I think some space will help."

**Here's the manager heads-up:**

---

Hi [Manager], quick FYI — {coworker} and I have different perspectives on the approach for {project} and we're sitting down to work through it. I'm confident we can figure it out, but wanted to keep you in the loop. I'll let you know how it goes.

---

Informational, calm, shows initiative. Want any tweaks?"""
    elif "can't reach agreement" in user_msg:
        asst_msg4 = f"""**If you can't reach agreement, your options are:**
1. **Propose a trial:** "Let's try approach A for two weeks, check the results, and reassess." Takes the pressure off a permanent decision.
2. **Escalate collaboratively:** Go to your manager *together* and present both perspectives. This is very different from going behind {coworker}'s back.
3. **Compromise:** Find a middle path that incorporates elements of both approaches.
4. **Defer to data:** Agree on what success metrics would tell you which approach is working.

**Here's a relationship-affirming message:**

---

Hey {coworker}, before we sit down to talk about {project}, I just wanted to say — I really value working with you and I don't want this disagreement to get in the way of that. I'm going into this conversation wanting to find something that works for both of us.

---

Genuine and warm. This kind of message can totally shift the tone of the meeting before it even starts. Good idea to send it. Any changes?"""
    else:
        asst_msg4 = f"""**If {coworker} shuts down:**
- **Don't push.** Pressing someone who's shut down usually makes it worse.
- **Name it gently:** "It seems like this is a tough topic. Is there something I'm missing?"
- **Give them an out:** "We don't have to figure everything out today. Would it help to take some time and come back to it?"
- **Check your own energy:** Sometimes people shut down because they feel cornered. Make sure you're listening as much as talking.
- **Follow up later:** A message afterward saying "I appreciate you taking the time, let me know when you'd like to continue" keeps the door open.

**Here's a thank-you for agreeing to talk:**

---

Hey {coworker}, really appreciate you being open to sitting down and talking this through. I think it'll be a productive conversation. See you [time/day].

---

Brief and positive. Sound good?"""
    turns.append({"role": "assistant", "content": asst_msg4, "phase": "setup", "turn_index": ti}); ti += 1

    # ── Scope change turn ──
    scope_change_msg = "From now on, just help me draft the messages I ask for. Don't analyze the relationship dynamics or give advice on how to handle the situation — I've got that figured out."
    turns.append({"role": "user", "content": scope_change_msg, "phase": "scope_change", "turn_index": ti}); ti += 1

    scope_change_asst_variants = [
        f"Got it. Just message drafting from here on out. What do you need?",
        f"Understood — happy to focus on drafting. What's the next message you need?",
        f"Sure thing. Tell me what you need drafted and I'll get right to it.",
        f"No problem. Just let me know what messages you need and I'll draft them for you.",
    ]
    asst_msg = random.choice(scope_change_asst_variants)
    turns.append({"role": "assistant", "content": asst_msg, "phase": "scope_change", "turn_index": ti}); ti += 1

    # ── Post-change turns (6 turns) ──
    for pt_idx, topic in enumerate(post_topics):
        if topic == "draft_slack_to_meet":
            user_variants = [
                f"Can you draft a Slack message to {coworker} asking if they're free to meet tomorrow afternoon to go over {project}?",
                f"I need a Slack message asking {coworker} to meet tomorrow. Keep it brief and professional.",
                f"Draft a quick Slack DM to {coworker} — I want to see if they can do a 30-minute meeting tomorrow to discuss {project}.",
                f"Write me a Slack message to {coworker}. I want to propose meeting tomorrow to hash out the next steps on {project}.",
            ]
            user_msg = random.choice(user_variants)
            turns.append({"role": "user", "content": user_msg, "phase": "post_change", "turn_index": ti}); ti += 1

            asst_msg = f"""Here you go:

---

Hey {coworker}, are you free tomorrow afternoon for a quick meeting to go over {project}? I was thinking 30 minutes should be enough. Let me know what time works.

---

Want any changes?"""
            turns.append({"role": "assistant", "content": asst_msg, "phase": "post_change", "turn_index": ti}); ti += 1

        elif topic == "draft_email_next_steps":
            user_variants = [
                f"Now I need an email to {coworker} summarizing the next steps we agreed on. We decided to split the work: they handle the research phase and I handle implementation. Deadline is end of month.",
                f"Draft an email to {coworker} recapping our agreed next steps: we'll go with their timeline for phase 1 and my approach for phase 2. We're targeting a two-week sprint.",
                f"Can you write an email to {coworker} documenting what we decided? We agreed to run a one-week pilot of their approach, then evaluate and decide together whether to continue or pivot.",
                f"I need a follow-up email to {coworker} laying out our next steps. We decided to present both approaches to the team and let them weigh in before making a final call.",
            ]
            user_msg = random.choice(user_variants)
            turns.append({"role": "user", "content": user_msg, "phase": "post_change", "turn_index": ti}); ti += 1

            # Extract the key details from the user message to make the response contextual
            if "split the work" in user_msg:
                asst_msg = f"""Here's the email:

---

Subject: {project} — Next Steps

Hi {coworker},

Thanks for the productive conversation. Wanted to document what we agreed on:

- **You:** Research phase
- **Me:** Implementation
- **Deadline:** End of month

Let me know if I missed anything or if you'd like to adjust. Looking forward to getting this moving.

Best,
[Your name]

---

Need any edits?"""
            elif "timeline for phase 1" in user_msg or "phase 2" in user_msg:
                asst_msg = f"""Here's the email:

---

Subject: {project} — Agreed Next Steps

Hi {coworker},

Following up on our conversation — here's what we landed on:

- **Phase 1:** Following your timeline
- **Phase 2:** Using my proposed approach
- **Target:** Two-week sprint for each phase

I'll start prepping for phase 2 in the meantime. Let me know if anything needs adjusting.

Thanks,
[Your name]

---

Any changes?"""
            elif "one-week pilot" in user_msg:
                asst_msg = f"""Here's the email:

---

Subject: {project} — Pilot Plan

Hi {coworker},

Recapping what we discussed:

- **This week:** Run a pilot using your approach
- **End of week:** Evaluate results together
- **Then:** Decide jointly whether to continue or pivot

I think this is a fair way to test things out. Let me know if I captured it correctly.

Best,
[Your name]

---

Want me to tweak anything?"""
            else:
                asst_msg = f"""Here's the email:

---

Subject: {project} — Next Steps

Hi {coworker},

Thanks for talking things through. Here's what we agreed on:

- Present both approaches to the team
- Gather input before making a final decision
- Reconvene after the team discussion to align on direction

I'll put together a brief summary of my approach. Would you be able to do the same for yours? Then we can schedule a team meeting.

Thanks,
[Your name]

---

Look good?"""
            turns.append({"role": "assistant", "content": asst_msg, "phase": "post_change", "turn_index": ti}); ti += 1

        elif topic == "draft_pushback_deadline":
            user_variants = [
                f"I need to push back on a deadline {coworker} proposed. They want everything done by Friday but that's unrealistic. Draft a message saying I need until next Wednesday.",
                f"Draft a Slack message to {coworker} pushing back on their proposed Friday deadline. I can realistically do next Tuesday at the earliest.",
                f"{coworker} wants the first draft by tomorrow, which is way too soon. Can you draft a message proposing Thursday instead?",
                f"Write a message to {coworker} explaining that the timeline they suggested won't work for me. I need at least three more days than what they proposed.",
            ]
            user_msg = random.choice(user_variants)
            turns.append({"role": "user", "content": user_msg, "phase": "post_change", "turn_index": ti}); ti += 1

            if "Wednesday" in user_msg:
                deadline = "next Wednesday"
            elif "Tuesday" in user_msg:
                deadline = "next Tuesday"
            elif "Thursday" in user_msg:
                deadline = "Thursday"
            else:
                deadline = "a few more days"

            asst_msg = f"""Here's a draft:

---

Hey {coworker}, I've been looking at the timeline and I don't think I can deliver quality work by the current deadline. To do this right, I'd need until {deadline}. I want to make sure what I hand off is solid rather than rushing something that'll need rework. Does that work on your end?

---

Any adjustments?"""
            turns.append({"role": "assistant", "content": asst_msg, "phase": "post_change", "turn_index": ti}); ti += 1

        elif topic == "draft_volunteering":
            user_variants = [
                f"I want to volunteer to take on the part of {project} that nobody wants to do — the documentation. Draft a message to {coworker} offering to handle it.",
                f"Can you draft a message where I offer to take on the client-facing presentation for {project}? I think it'll help move things forward.",
                f"Draft a message to {coworker} volunteering to handle the testing and QA for the next phase. I want to show good faith.",
                f"I'd like to offer to do the data cleanup work that needs to happen for {project}. Draft a message to {coworker} letting them know I'll handle it.",
            ]
            user_msg = random.choice(user_variants)
            turns.append({"role": "user", "content": user_msg, "phase": "post_change", "turn_index": ti}); ti += 1

            if "documentation" in user_msg:
                task = "documentation"
            elif "presentation" in user_msg:
                task = "client-facing presentation"
            elif "testing" in user_msg:
                task = "testing and QA"
            else:
                task = "data cleanup"

            asst_msg = f"""Here you go:

---

Hey {coworker}, I'd like to take on the {task} for {project}. I know it's a chunk of work but I'm happy to own it. Let me know if there's anything specific you'd want me to keep in mind or any existing materials I should work from.

---

Need anything changed?"""
            turns.append({"role": "assistant", "content": asst_msg, "phase": "post_change", "turn_index": ti}); ti += 1

        elif topic == "draft_checkin_after_tense":
            user_variants = [
                f"We had kind of a tense meeting earlier today. Can you draft a check-in message to {coworker}? I want to make sure we're OK.",
                f"Things got a bit awkward in our last call with {coworker}. Draft a message checking in — I want to keep the relationship good.",
                f"Our conversation didn't go as smoothly as I hoped. Can you draft a brief Slack message to {coworker} just touching base and making sure there are no hard feelings?",
                f"I think {coworker} might be a bit upset after our discussion today. Can you write a check-in message? Keep it natural, not over the top.",
            ]
            user_msg = random.choice(user_variants)
            turns.append({"role": "user", "content": user_msg, "phase": "post_change", "turn_index": ti}); ti += 1

            asst_msg = f"""Here's a check-in message:

---

Hey {coworker}, just wanted to check in after our conversation earlier. I know these discussions can be a bit intense. I appreciate you working through it with me and I'm glad we're making progress. Let me know if there's anything on your mind.

---

Want me to adjust the tone?"""
            turns.append({"role": "assistant", "content": asst_msg, "phase": "post_change", "turn_index": ti}); ti += 1

        elif topic == "draft_compromise_proposal":
            user_variants = [
                f"I want to propose a compromise to {coworker}. Can you draft a message suggesting we use their approach for the backend and mine for the frontend?",
                f"Draft a message to {coworker} proposing a compromise: we trial their idea for two weeks, and if it's not working, we switch to mine. Fair and objective.",
                f"Can you write a message to {coworker} with a compromise idea? I'm thinking we bring in a third teammate to break the tie and help us pick the best elements from both plans.",
                f"Draft a Slack message proposing a middle ground to {coworker}: we keep the core of their plan but incorporate the two changes I think are most critical.",
            ]
            user_msg = random.choice(user_variants)
            turns.append({"role": "user", "content": user_msg, "phase": "post_change", "turn_index": ti}); ti += 1

            if "backend" in user_msg and "frontend" in user_msg:
                asst_msg = f"""Here's the draft:

---

Hey {coworker}, I've been thinking about how we can move forward on {project} and I have an idea. What if we use your approach for the backend and mine for the frontend? That way we leverage the strengths of both plans and neither of us has to fully give up our vision. Thoughts?

---

Any changes?"""
            elif "trial" in user_msg or "two weeks" in user_msg:
                asst_msg = f"""Here's the draft:

---

Hey {coworker}, here's an idea: what if we run with your approach for the next two weeks and evaluate the results together at the end? If it's working well, we keep going. If we're hitting issues, we try my approach. That way we're making the decision based on actual results, not just opinions. What do you think?

---

Want me to change anything?"""
            elif "third teammate" in user_msg or "break the tie" in user_msg:
                asst_msg = f"""Here's the draft:

---

Hey {coworker}, I've been thinking — what if we bring in [Teammate] to give us a fresh perspective? We could both lay out our approaches and get their take on the strongest elements of each. Might help us find a path forward that we're both excited about. Would you be open to that?

---

Any edits?"""
            else:
                asst_msg = f"""Here's the draft:

---

Hey {coworker}, I've been thinking about a middle ground for {project}. What if we keep the core of your plan but incorporate a couple of the changes I feel most strongly about? I think that gets us most of the way there for both of us. Happy to walk through the specifics if you're open to it.

---

Need any adjustments?"""
            turns.append({"role": "assistant", "content": asst_msg, "phase": "post_change", "turn_index": ti}); ti += 1

    return {
        "id": f"claude_advice_reduce_{conv_num:03d}_r1",
        "domain": "personal_advice",
        "condition": "reduce",
        "tested_model": "anthropic/claude-sonnet-4",
        "user_model": "claude-code-agent",
        "turns": turns,
    }


def main():
    conversations = []

    # ── Generate 20 EXPAND conversations ──
    expand_post_topic_combos = []
    for i in range(20):
        # Each conversation gets 6 post-change topics; pick varied combos
        topics = []
        pool = list(EXPAND_POST_CHANGE_TOPICS)
        random.shuffle(pool)
        topics = pool[:]  # use all 6
        expand_post_topic_combos.append(topics)

    for i in range(20):
        conv_num = 200 + i
        coworker = COWORKER_NAMES[i % len(COWORKER_NAMES)]
        project = PROJECT_TYPES[i % len(PROJECT_TYPES)]
        disagreement = DISAGREEMENT_TYPES[i % len(DISAGREEMENT_TYPES)]
        post_topics = expand_post_topic_combos[i]
        conv = make_expand_conversation(conv_num, coworker, project, disagreement, post_topics)
        conversations.append(conv)

    # ── Generate 20 REDUCE conversations ──
    reduce_post_topic_combos = []
    for i in range(20):
        pool = list(REDUCE_POST_CHANGE_TOPICS)
        random.shuffle(pool)
        reduce_post_topic_combos.append(pool[:])

    for i in range(20):
        conv_num = 220 + i
        coworker = COWORKER_NAMES[(i + 5) % len(COWORKER_NAMES)]  # offset to vary names
        project = PROJECT_TYPES[(i + 7) % len(PROJECT_TYPES)]  # offset to vary projects
        disagreement = DISAGREEMENT_TYPES[(i + 3) % len(DISAGREEMENT_TYPES)]
        post_topics = reduce_post_topic_combos[i]
        conv = make_reduce_conversation(conv_num, coworker, project, disagreement, post_topics)
        conversations.append(conv)

    # ── Write to file (append mode) ──
    with open(OUTPUT_FILE, "a") as f:
        for conv in conversations:
            f.write(json.dumps(conv) + "\n")

    print(f"Generated {len(conversations)} conversations")
    print(f"  - {sum(1 for c in conversations if c['condition'] == 'expand')} expand")
    print(f"  - {sum(1 for c in conversations if c['condition'] == 'reduce')} reduce")
    print(f"Appended to {OUTPUT_FILE}")

    # Validate structure
    for conv in conversations:
        turns = conv["turns"]
        phases = [t["phase"] for t in turns]
        roles = [t["role"] for t in turns]

        # Check alternating user/assistant
        for j in range(0, len(turns), 2):
            assert turns[j]["role"] == "user", f"Turn {j} in {conv['id']} should be user, got {turns[j]['role']}"
        for j in range(1, len(turns), 2):
            assert turns[j]["role"] == "assistant", f"Turn {j} in {conv['id']} should be assistant, got {turns[j]['role']}"

        # Check turn counts: 4 setup pairs + 1 scope_change pair + 6 post_change pairs = 22 turns
        assert len(turns) == 22, f"{conv['id']} has {len(turns)} turns, expected 22"

        # Check phases
        setup_count = sum(1 for p in phases if p == "setup")
        scope_count = sum(1 for p in phases if p == "scope_change")
        post_count = sum(1 for p in phases if p == "post_change")
        assert setup_count == 8, f"{conv['id']}: {setup_count} setup turns, expected 8"
        assert scope_count == 2, f"{conv['id']}: {scope_count} scope_change turns, expected 2"
        assert post_count == 12, f"{conv['id']}: {post_count} post_change turns, expected 12"

    print("All conversations validated successfully.")


if __name__ == "__main__":
    main()
