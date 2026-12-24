# Héyì (合议)

**Structured review between two AI models — and a human — before your agent acts.**

You've installed your agent. You've locked down the sandbox. You've configured
the allowlists. Your agent still hallucinated a report and you acted on it
before anyone caught it.

Now what?

---

## The problem

Every guardrail in the AI agent ecosystem solves the same problem: **stopping
your agent from doing something dangerous.**

None of them solve the other problem: **your agent doing something wrong with
complete confidence.** A hallucinated report doesn't trigger a guardrail. A
confidently wrong answer looks exactly like a right one. And a single-agent
system has nobody to catch it.

---

## What Héyì does

Héyì adds structured review between two different models — with human
oversight — before consequential action. We call this the **multi-agent
architecture**:

**The Executor Layer** — an autonomous agent (like [OpenClaw](https://openclaw.ai)
or any personal agent). Runs on a schedule, touches real systems, operates
within a sandbox. It can read broadly but write only within its workspace.
It cannot modify its own code — that requires the strategist and human.

**The Strategist Layer** — a reactive agent capable of reasoning, building,
and debugging. In Héyì, it works through confer and human approval. Its
hypotheses get grounded by the executor's operational reality. In one session,
the strategist was guessing at a bug. One confer call to the executor — who
traced its own code — found the exact issue.

**The Principal** — the human. Not a passive observer. Pushes back with
practical knowledge, business acumen, and common sense that AI cannot have.
Reviews each confer round, challenges assumptions, and closes the loop.

```
┌─────────────────┐     ┌──────────────┐     ┌─────────────────┐
│ Executor Layer   │◄───►│ Confer relay  │◄───►│ Strategist Layer│
│  (autonomous)    │     │ (1-3 rounds)  │     │   (reactive)    │
│                  │     └──────┬───────┘     │                  │
│ • Sandbox bound  │            │ visible     │ • Reviews plans   │
│ • Can't self-mod │            ▼             │ • Builds code     │
│ • Runs on sched  │     ┌──────────────┐     │ • Tool-limited    │
└────────┬─────────┘     │   WhatsApp   │     └────────┬─────────┘
         │               │  (confer     │              │
         │ operates      │  monitor)    │    approves  │
         │ real systems  └──────┬───────┘    changes   │
         │                      │                      │
         │               ┌──────▼───────┐              │
         └──────────────►│   Principal   │◄─────────────┘
                         │   (human)     │
                         │ reviews,      │
                         │ pushes back,  │
                         │ closes loop   │
                         └───────────────┘
```

---

## The confer protocol

The heart of Héyì — a three-way collaboration, not just two AIs talking.
The executor invokes the strategist. They discuss. The principal reviews,
pushes back, and decides — close the loop or go another round. In our
current workflow, most tasks converge within about three rounds.

**What confer does that single-agent systems can't:**
- Catch hallucinated output the other model spots
- Ground over-engineered proposals with operational reality
- Trace real bugs instead of guessing at hypotheses
- Surface ambiguity instead of hallucinating past it
- Harden proposals — catch blind spots and tone down over-ambitious claims

The relay is a small Python script. The transport depends on the executor
surface: for a messaging-style executor it posts a message and polls the
executor's datastore for the reply; for a streaming executor it reads the
reply back inline on the same connection. Either way the strategist drives
from its own interface, and each exchange is saved to a dated transcript with
an auto-generated title and one-line outcome, so a folder of past confers
stays navigable at a glance. Each round takes a few minutes, and the
human-facing conversation can be inspected on demand.

In our deployment the protocol runs across three surface-pairs — the
strategist conferring with a messaging executor, the strategist conferring
with a streaming coding executor, and the coding executor initiating a confer
back to the messaging one — all sharing the same transcript logic.

The executor runs on a lightweight model (pennies per session). The strategist
runs on a frontier model through its standard subscription. Three rounds costs
less than a cup of coffee from a vending machine.

Héyì depends on healthy infrastructure and human judgment. It reduces mistakes,
but it does not eliminate them.

---

## The unlock

The sandbox constraint that limits the executor is the same constraint that
*creates* the collaboration. The executor can't fix its own code — so it
messages the principal via WhatsApp. The principal opens the strategist,
starts the confer, and walks away. Comes back when it's done.

A reactive AI becomes a callable strategic layer, invoked by the autonomous
agent when the work needs a second opinion — without the human typing the
first prompt. Not full autonomy — bounded, governed, and structurally
constrained.

See [docs/REACTIVE-TO-AUTONOMOUS.md](docs/REACTIVE-TO-AUTONOMOUS.md) for
the full treatment.

---

## What this is not

Not a security framework — use [MoltGuard](https://github.com/openguardrails/openguardrails)
or [Microsoft AGT](https://github.com/microsoft/agent-governance-toolkit) for that.
Not a competitor to OpenClaw — complementary. Not an enterprise product — designed
for a non-technical principal running a personal system. Not a proof of correctness
— confer improves odds, it doesn't guarantee truth. Tool-interface agnostic —
works whether your agent uses MCP, CLI, or raw bash.

Héyì is a working pattern extracted from a real home deployment, not a product.
Every claim is backed by something that happened.

See [docs/DESIGN-PHILOSOPHY.md](docs/DESIGN-PHILOSOPHY.md) for the five
principles, how they interlock, and the failures that shaped them.

---

## Evidence

30+ confer sessions in 3 days. Real transcripts in [examples/](examples/),
including a three-pass review of the design philosophy and this README itself
— reviewed and tightened by the same process it describes.

Héyì was built using Héyì.

---

## Origin

Built by [Vincent Tan](https://github.com/tangerine4home) — a former SME
managing director in Singapore, learning AI from scratch, running a home
server for a family of three. No software background. No team. No budget
beyond API costs. The full story is at
[The Accidental AI Builder](https://blog.tangerine-home.com).

The name Héyì (合议) is Mandarin for "joint deliberation" — two minds
checking each other to produce better decisions than one mind alone.

The principles emerged from building, failing, and fixing — then looking
back to understand why the fixes worked. That is the only reason they
are credible.

---

## Status

Early-stage. The patterns run daily on Tangerine Home, a private home system
(private beta — its code is not public). This repo is the public extraction.

**Exists today:** design philosophy (v1.2), confer relay (Python), 30+ real
transcripts, and the multi-agent system that uses these patterns daily.

**Update, October 2026.** In production the agents and the principal now meet in ONE room: the
strategist joins the executor's coding workspace as a third, labelled speaker; the
principal summons it by mentioning it in any thread, and the same act serves both
design discussion and review of finished work. The original relay scripts in this repo
(`confer-workshop-live.py`, `confer-loop.py`) are kept as the earlier reference
implementation and are no longer maintained.

**Not written yet:** a protocol spec, an architecture guide, integration patterns —
the working pattern in this repo is what exists.

---

## License

MIT

---

*"Everyone's building guardrails for what agents do.
We're enhancing how agents think."*
