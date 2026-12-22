---
chapter_id: "C.7"
title: "The Checkpoint and the Resume: Durable Execution for Agents"
topic: "Agent episodes that survive crashes without re-doing (or re-charging for) their work"
track: agentic
bloom_stage: ["understand", "apply", "analyze", "evaluate", "create"]
est_read_minutes: 22
prerequisites: ["C.1", "C.4"]
teaching_goal: "Explain durable execution as event-sourced agent state — every step and result logged, LLM outputs recorded not recomputed, side effects idempotent — and design crash recovery that bounds ambiguity to the last unacknowledged step."
primary_diagram: "diagrams/15-durable-agent.md"
status: stable
last_updated: 2026-12-16
---

# C.7 — The Checkpoint and the Resume: Durable Execution for Agents

[C.1](C.1-the-loop-that-wont-stop.md) built the agent loop. [C.4](C.4-the-memory-that-forgets-on-purpose.md) gave it memory. Both chapters quietly assumed the process runs to completion. In production, it won't: the pod gets rescheduled, the canary deploy restarts the service, the LLM provider times out mid-episode, someone runs `kubectl drain`. The question this chapter answers: **when the process dies at step 7 of 12, what happens on restart?**

The naive answer — "restart the episode from the top" — is wrong in three compounding ways:

1. **It re-charges you.** Six LLM calls already made get made again. At frontier-model prices, a crash-doubling of an episode's cost is a real bill, and the retried calls may not even produce the same plan (non-determinism — [C.0](C.0-the-bot-that-thinks-vs-the-bot-that-talks.md)'s lesson).
2. **It re-does side effects.** If steps 5 and 6 emailed a user or wrote to a database, the retry does it again. Customers notice duplicates; auditors notice harder.
3. **It lies about progress.** The user watched the agent work for two minutes and now watches it start over. Trust doesn't survive the second "Let me think about that…" from scratch.

*(Concept lineage: durable execution is treated in Part II of* Agentic Reliability Engineering *(Jámbor, O'Reilly, Dec 2026) and in Temporal's public documentation on durable execution — both cited in our registry. The event-sourcing formulation below is our own, and connects to D.4's log machinery.)*

## The core move: state is a log, not a variable

Most agent frameworks hold episode state in a Python dict: `{plan, steps_done, tool_results, budget_spent}`. A process death takes the dict with it. **Durable execution** replaces the dict with an **event log**: every state transition — decision, tool call, result, checkpoint — is appended to durable storage *before* the engine acts on it. The dict becomes a *projection* of the log, rebuilt by replay whenever needed.

```python
# The shape of a durable episode (simplified from labs/code/durable_agent)
log.append({"t": "plan", "content": plan})              # decision logged BEFORE acting
for step in plan:
    log.append({"t": "tool_call", "step": step.id,      # intent logged BEFORE the call
                "idempotency_key": f"{episode}:{step.id}"})
    result = tool.run(step, key=f"{episode}:{step.id}")  # tool dedupes on the key
    log.append({"t": "tool_result", "step": step.id, "result": result})
log.append({"t": "complete"})
```

Read the code with a crash injection in mind — kill it anywhere, and the log tells you exactly what was decided, what was attempted, and what finished. Recovery is three rules:

## The three rules of durable agent state

**Rule 1: Log intent before acting, result after acting.** The gap between "tool_call appended" and "tool_result appended" is the *ambiguity window* — the crash may have happened before or after the effect. Everything else about the episode is unambiguous by construction.

**Rule 2: Non-deterministic steps are recorded, never recomputed.** An LLM call's output is a function of model + prompt + sampling seed — the last of which you don't control. Replay must not call the model again (different answer, new charge). So the *output* is an event: `{"t": "llm_result", "step": 3, "output": "..."}`. On replay, the engine reads the answer from the log; only *missing* results trigger new calls. This single rule is what makes replay cheap and stable — and it's why the memory chapter's "cache the expensive, log the non-deterministic" advice generalizes here.

**Rule 3: Side effects carry idempotency keys.** Inside the ambiguity window, the retried tool call may re-hit an email API that already sent. The key (`episode99:step4`) makes the retry a no-op at the effect site — exactly the at-least-once-plus-idempotency pattern from [D.4](../06-distributed-systems/D.4-the-log-that-never-forgets.md), pointed at agent actions. If a tool *cannot* dedupe (an external API with no idempotency support), the durable design must treat that step as "at-most-once + manual reconciliation," and that fact belongs in the tool contract (C.2's six-item contract grows a seventh item: *what happens if this runs twice?*).

```mermaid
sequenceDiagram
    participant E as Engine
    participant L as Durable log
    participant T as Email tool
    E->>L: append tool_call(step4, key=ep99:4)
    E->>T: send (key=ep99:4)
    Note over T: crash HERE — sent? maybe
    Note over E: process dies, restarts
    E->>L: replay events 1..3 (no re-execution)
    E->>L: sees step4 PENDING
    E->>T: send again (same key)
    T-->>E: already-sent (dedupe) → result
    E->>L: append tool_result(step4)
```

## Checkpoints: bounding the replay

Replaying 400 events to resume a 500-step episode is fine; replaying 50,000 is not. A **checkpoint** is a snapshot of the projected state at step k, stored alongside the log: recovery becomes "load checkpoint k, replay events k+1…". The trade is familiar from D.4's stream checkpoints: snapshot cost (a durable write) vs. replay length (recovery time). Practical defaults for agent episodes: checkpoint every N tool calls or every M dollars of budget, whichever first `[heuristic]` — budget is the natural unit because it's what crashes cost you.

## What durability does NOT fix (the honesty section)

- **Ambiguity shrinks to one step but never to zero.** The last un-acked side effect may or may not have landed. Idempotency makes the *retry* safe; only tool-side dedupe or transactional tools make the *outcome* certain.
- **A buggy plan replays faithfully.** If step 3's logic was wrong, durability guarantees you resume *into* the wrong state, consistently. Durable execution preserves execution; validation layers (C.2, C.5) still decide whether execution was *correct*.
- **Human-paced workflows become possible — and slow.** An episode parked at "awaiting approval" for three days resumes cleanly. But every design that says "we'll just wait for the human" now needs timeout, escalation, and cancellation events in the log too. Parking is a state, not a hope.
- **The log is now production data.** It contains prompts, results, maybe PII. It inherits every requirement from [C.5](C.5-the-guardrail-problem.md) (retention, redaction, access control) plus replication (D.0's "did my checkpoint reach 2 of 3 nodes?").

## Where this lands in the stack

- **Frameworks:** Temporal, Restate, and durable-execution extensions of agent frameworks all implement this pattern; the lab implements it from scratch because the pattern *is* the interview answer — the framework is just packaging.
- **Long-running workflows:** research agents (minutes), computer-use agents (hours), human-approval loops (days). The longer the episode and the bigger the blast radius, the more durability pays.
- **Cost control:** [X.4](../04-cross-cutting/X.4-the-bill-nobody-warned-you-about.md)'s budget metering integrates here — budget-spent is part of the durable state, so a restarted episode doesn't forget what it already spent (and doesn't get a fresh budget by accident).

## The five questions this chapter should have planted

1. When my agent's process dies at step 7 of 12, what exactly re-executes — and what just replays?
2. Which of my steps are non-deterministic, and are their outputs logged as events?
3. Which side effects have idempotency keys, and which external tools can't dedupe (and therefore need at-most-once handling)?
4. How often do I checkpoint, and what's my worst-case replay time?
5. What's in my episode log, who can read it, and how long do I keep it?

---

**DO** — build it: [lab c6](../../labs/track-c/lab-c6/README.md) implements a durable agent from scratch (~150 lines), then kills it at every step boundary and asserts: no step re-executes, no side effect duplicates, LLM outputs replay from the log, and budget survives the crash. Then [lab c7](../../labs/track-c/lab-c7/README.md) extends durability into *governed autonomy*: the 8-step recovery agent (diagnose → propose → approve → execute → verify → audit) with the approval gate, the safe stop, and the idempotency ledger — diagram [16](../../diagrams/16-recovery-agent.md) is its map.

**PERFORM** — Q-AG-17 (crash-recovery narration), Q-AG-15 (the recovery-agent guards), and Q-AG-16 (the "what does NOT get fixed" honesty) — the round-6 additions to the agent bank (Q-AG-17 was renumbered from a duplicate Q-AG-14 slot in 2026-12-22's audit; the original Q-AG-14 "The Agent That Got Promoted" keeps its ID).

**REVIEW** — flashcards [Distributed Systems](../../interview-prep/flashcards/11-distributed-systems.md) cross-list the durability cards; the agent-retries playground sim lets you crash and resume an episode in the browser.
