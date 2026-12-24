# Tangerine Home — Design Philosophy
**Version**: 1.2 — 2026-04-12
**Origin**: Distilled from 7 weeks of operational experience building a governed
personal agent runtime. Not a whiteboard exercise.
**Revised**: v1.1 after first confer with Jimi. v1.2 after second confer +
Vincent's pushback on token cost and recovery scope.

---

## The Core Thesis

> **Trust is not earned by being right. It is earned by making it safe to be wrong.**

Every design decision in Tangerine Home flows from this. We do not trust the
system because it is accurate. We trust it because when it is wrong — and it
will be wrong — the consequences are contained, visible, and recoverable.

This is the difference between a system that works in demos and one that a
family can rely on.

---

## The Problem We Are Actually Solving

Single-agent systems place the entire burden of verification on the human.
If the agent hallucinates, you either catch it or you don't. The only answer
the industry offers is "use a stronger model" — which shifts the problem
without solving it.

The deeper problem is not model quality. It is **who checks the checker**.

A second, related problem: most AI systems require the user to be skilled at
prompt engineering to get consistent results. The better you prompt, the better
your output. This is a real adoption barrier — not for complete novices who
want a chatbot, but for the more interesting group: sound-minded users, novice
developers, people who know roughly what they want but cannot yet articulate it
with precision.

Tangerine Home addresses both through architecture, not model selection.

---

## The Five Principles

These principles do not stand alone. They form a system.
Remove any one and the others degrade.

---

### 1. Ambient but Legible

The system should operate below the threshold of friction but above the
threshold of trust.

Jimi should feel like weather — present, useful, occasionally worth paying
attention to. Not a chatbot you have to remember to talk to. Not a surveillance
system that demands justification.

The interaction texture is invisible. The governance layer is not.

**In practice:** Jimi acts without being asked. Outcomes surface naturally.
The family sees results, not machinery. But every autonomous action leaves a
trace a non-technical family member can understand if they ever need to.

---

### 2. Complementarity, Not Symmetry

The two agents are not equals checking each other. They have deliberately
different characteristics — and the human is the structural element that
completes the loop.

**Jimi**: autonomous, bounded by sandbox, operational ground truth. Closest
to the actual state of files, tasks, and systems. When Claude is speculating,
Jimi has the real output.

**Claude**: passive, bounded by human-in-the-loop, reasoning skeptic. Broader
pattern recognition, fact-checking, calling out when something smells wrong.
When Jimi hallucinates, Claude is the skeptic.

**Vincent**: the principal who closes the loop. Not just the user — a
structural element of the architecture. Vincent resolves disagreements between
agents, defines what a completed output looks like, and is the final authority
on whether the loop is actually closed. Without a human in this position, the
system is automation. With one, it is a governed runtime.

**What this produces:** The user is never alone with either agent. A second
opinion is always available — from a fundamentally different vantage point —
without having to explicitly ask for it.

**Why complementarity matters more than symmetry:** Two identical agents
checking each other share the same blind spots and can collude into the same
wrong answer. Different models, different contexts, different failure modes —
that is what makes the verification meaningful.

---

### 3. Governance by Architecture

Safety constraints are structural, not policy documents.
Policies get ignored. Architecture does not.

**The three structural controls:**

**Sandbox boundary** — Jimi's write boundary is `Jimi-Sandbox\` only. Read
access is broader. Jimi cannot touch its own code. Every filesystem action is
logged. Wrong actions do not propagate far.

**Promotion gate** — Jimi can propose skill changes and new capabilities.
Claude reviews and promotes to live, then commits to git. No autonomous
self-modification. This is not a rule Jimi follows — it is a wall Jimi
cannot cross.

**Tool count limit on confer** — When Jimi invokes Claude via confer while
Vincent is away, Claude's tool access is bounded. Claude can reason and advise
but cannot execute freely. This converts Claude from a passive layer into a
bounded autonomous layer without requiring a redesign. The constraint is the
governor.

**Recovery — architecture enables it, practice maintains it:**
The structural controls contain blast radius. Recovery after failure requires
two things working together: the architecture providing a known-good state to
return to, and the human maintaining the git discipline that makes rollback
meaningful.

One important scope note: git rollback recovers code and configuration.
It does not recover stateful side effects — calendar events sent, WhatsApp
messages delivered, task labels applied, external tool actions completed.
Those require a different recovery approach: honest acknowledgement, manual
correction, and where possible, idempotent tool design. The architecture
minimises irreversible actions. It does not eliminate them.

Moving fast without committing regularly breaks the recovery mechanism — not
the architecture, but the practice that makes it useful. This is a known
failure mode. It has happened.

---

### 4. Goal-Clear, Method-Loose

Specify what a good output looks like. Trust the model to find the path.

Over-constraining prompts produce brittle, mechanical behaviour.
Under-specifying produces hallucinated reports and missed intent.
The target is neither.

Tell Jimi what good looks like: the buckets, the tone, the format, the
audience. Do not tell Jimi how to produce it.

**The test:** Does this instruction encode a business rule the model cannot
infer, a format requirement, or a genuine destructive action warning? Keep it.
Does it tell the model when to use its own judgment, repeat what is obvious
from the tool name, or exist only because an older model made a specific
mistake? Cut it.

**Why this only works within Principles 2 and 3:** Goal-clear method-loose
requires trust in the model's judgment. That trust is only warranted when the
governance architecture limits the consequences of poor judgment. Freedom
within bounds — not freedom without bounds.

---

### 5. The System Lowers the Barrier — Not Removes It

The confer mechanism reduces the prompt skill floor. It does not eliminate it.

When Jimi escalates to Claude mid-task, the two models negotiate intent between
themselves. Jimi brings operational context. Claude brings reasoning and
clarification. Between them, they triangulate what the user actually needed —
even when expressed vaguely or incompletely.

**Confer is also an ambiguity detector.** When a request is genuinely
under-specified — when ambiguity changes the target, the scope, or the risk —
neither agent will confidently hallucinate into the gap. They will surface the
ambiguity and ask. The user gets a clarifying question rather than a confident
wrong answer. That is a better failure mode than silent misinterpretation.

**The hard boundary:** when ambiguity changes the artifact itself, the system
stops and clarifies. Imprecision is absorbed when it is harmless. When the
stakes of misinterpretation are high enough, the agents ask rather than guess.

**The target audience is not a complete novice.** This system is for users
who have enough intent and interest to engage — someone who knows roughly what
they want, even if they cannot articulate it with precision. The barrier
lowered is the prompt engineering skill floor, not the willingness to think.

**What this produces:**
- Verification: catches errors and hallucinations before they matter
- Accessibility: compensates for imprecise but genuine intent
- Ambiguity surfacing: forces clarification when proceeding would be worse
  than pausing

---

## How the Principles Interlock

You cannot have Principle 4 without Principles 2 and 3. The freedom to be
method-loose only exists because the architecture catches errors and limits
blast radius.

You cannot have Principle 1 without Principle 4. Ambient operation requires
the agents to interpret intent accurately from minimal input — which requires
goal-clear prompting, not step-by-step instructions.

You cannot have Principle 5 without Principle 2. Confer only lowers the skill
floor because two fundamentally different models are checking each other.
A single agent conferring with itself is just re-sampling.

The human completing the loop (Principle 2) is what makes all of it
trustworthy rather than just functional. A system of two agents with no human
in the architecture is automation. A system with a human structurally in the
loop is a governed runtime.

The system is a system. Not a list.

---

## Known Tradeoffs

**Multi-agent confer doubles token cost per interaction.** This is the honest
cost of structural verification. The analogy is internet access in the late
1990s — expensive, occasionally slow, directionally inevitable. Nobody in 1998
said "email is too expensive, we'll stick with fax." The ones who built the
workflow early were ready when the cost dropped to near zero.

Token costs are falling rapidly. Models are swappable — Jimi already runs on
a lightweight model, not a frontier one, and confer invocations can route to
cheaper models for lower-stakes verification. Confer is invoked selectively,
not on every interaction. The cost is proportional to the stakes of the task,
which is the right behaviour.

The cost of not conferring is also real: a hallucinated report acted on, a
wrong file overwritten, a missed escalation. Token spend is the cheaper failure
mode. The architecture is designed for a world where this cost is negligible.
We are building the muscle memory now.

---

## What This Is Not

**Not a competitor to OpenClaw.** OpenClaw solves "how do I run a personal
agent?" This framework solves "how do I trust one." They are complementary.
OpenClaw handles the plumbing. This layer handles the governance.

**Not an enterprise framework.** Designed for a non-technical principal
operating a personal and family system. The threat model is hallucination,
overreach, and loss of control — not adversarial attacks or compliance audits.

**Not theoretical.** Every principle here emerged from operational experience.
The confer mechanism was tested and proven. The sandbox caught real mistakes.
The promotion gate has prevented real overreach. The hallucinated report
happened. Claude caught it. The git rollback broke down under fast progress.
That happened too. The honest failures are in here because they are what made
the principles credible.

**Not for complete beginners.** The system lowers the barrier for engaged,
intent-driven users. It is not designed for someone who wants a chatbot that
requires no thought. Some willingness to engage is assumed — and that is a
feature, not a bug.

---

## Origin

Built by Vincent Tan over 7 weeks (April 2026) while winding down a business,
learning AI from scratch, and running a home server for a family of three.
No software engineering background. No team. No budget beyond API costs.

The principles were not designed upfront. They emerged from building, failing,
and fixing — then looking back to understand why the fixes worked.

That is the only reason they are credible.

---

*This document is the foundation for the Héyì project — a governance layer
for personal agent runtimes, built as an open-source complement to OpenClaw.*
