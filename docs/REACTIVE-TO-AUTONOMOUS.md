# The Unlock: Reactive AI Becomes Semi-Autonomous

Every chatbot in the world — Claude, ChatGPT, Gemini — is fundamentally
reactive. It sits idle until a human types something. No input, no output.

The sandbox changes this — by design.

Because the executor can't modify its own code, it *has* to call for help
when it hits a problem it can't solve within its boundaries. Found a bug
in its own code? It can read the file and test workarounds in the sandbox,
but it can't apply the fix. So it sends a message to the principal's
WhatsApp: "I found the issue, here's what needs to change." The principal
opens a new thread with the strategist, starts the confer, and walks away.
The strategist vets the repair and implements it. The principal comes back
when they're done — notified via the same WhatsApp thread.

The sandbox constraint that limits the executor is the same constraint
that *creates* the collaboration. It's not a bug — it's the architecture
working as intended.

This means a reactive AI has become a **callable strategic layer**, invoked
by the autonomous agent at the moment the work needs a second opinion —
all without the human typing the first prompt.

This is not full autonomy. The tool count limit on confer acts as a
governor — the strategist can advise, but execution remains bounded by
the human and the sandbox. The human still approves structural changes.
But the *thinking* happens on demand, asynchronously, even while the
principal sleeps.

The implication: with appropriate guardrails, bounded overnight collaboration
between two agents becomes plausible. Not unattended — bounded. Not
unsupervised — governed. The architecture makes this imaginable *because*
the constraints are structural, not just policies someone might forget to
enforce.
