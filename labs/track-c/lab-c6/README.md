# Lab c6 — The Durable Agent: Checkpoint, Crash, Resume

| | |
|---|---|
| **Prerequisites** | Chapters C.7 (durable execution), D.4 (the log) · Labs c1 (the loop), c2 (tools) |
| **You will build** | An event-sourced agent engine (~150 lines, no framework) that survives a kill at *every step boundary* — no re-execution, no duplicate side effects, no re-billed LLM calls |
| **Est. time** | 3 hours |
| **Cost** | $0 with the fake LLM; ~$0.05 if you point it at a real API for the last part |
| **Dataset** | A 5-step scripted episode (built in); no download |

**The story.** Your research agent is on step 4 of 5. It has spent $0.30, called the model three times, sent no emails yet. The pod restarts. **What happens?** For most agent stacks the honest answer is: the episode restarts from the top — re-billing, re-doing, and sometimes re-sending. In this lab you build the answer that production workflows demand: state is an event log, recovery is replay, and the crash costs exactly one step of ambiguity. This is C.7's three rules turned into running code you can kill.

## Part 1 — The log and the projection (45 min)

Two objects, and a strict discipline about which is which:

```python
class DurableLog:
    """Append-only. In real life this is a replicated store (D.0)."""
    def __init__(self):
        self.events = []
        self.snapshot = None       # checkpoint
        self.snapshot_at = 0
    def append(self, t, **payload):
        self.events.append((t, payload))

def apply(state, t, payload):
    """PURE projection: events -> state. No side effects allowed in here."""
    if t == "plan":        state["plan"] = payload["steps"]; state["done"] = []
    elif t == "tool_result":
        state.setdefault("results", {})[payload["step"]] = payload["result"]
        if payload["step"] not in state["done"]: state["done"].append(payload["step"])
    elif t == "llm_result":
        state.setdefault("results", {})[payload["step"]] = payload["output"]
    elif t == "budget":    state["budget_spent"] = state.get("budget_spent", 0) + payload["cost"]
```

The discipline: **`apply` never touches the world** — it only rebuilds what the log already says happened. If you find an `import requests` anywhere near `apply`, stop: that's a side effect in your projection, and replay will re-trigger it.

**Checkpoint 1:** hand-write a 6-event log (plan, 2 tool calls + results, an llm_result, complete) and project it. Assert the state matches what you'd expect by reading the events. You've built the recovery mechanism before the agent — that's the point.

## Part 2 — Intent before acting, result after (30 min)

The engine appends `tool_call` (with idempotency key) *before* executing, and the result event *after*:

```python
def execute_step(engine, step):
    key = f"{engine.episode}:{step['id']}"
    engine.log.append("tool_call", step=step["id"], idempotency_key=key)  # intent
    out = engine.tools[step["kind"]](step, key=key)                        # the act
    engine.log.append("llm_result" if step["kind"] == "llm" else "tool_result",
                      step=step["id"], **({"output": out} if step["kind"] == "llm" else {"result": out}))
    engine.log.append("budget", cost=0.10)
```

**The ambiguity window** is now a *precise, nameable thing*: any event pair `(tool_call, result)` with no result after it. Write a `find_pending(log)` that returns exactly those steps. This function is your crash detector — in production it's what the restart path consults first.

## Part 3 — The email that must not send twice (45 min)

The one tool with an irreversible side effect:

```python
class DedupeEmail:
    def __init__(self): self.sent = {}
    def send(self, to, body, key):
        if key in self.sent: return "duplicate-suppressed"     # idempotency in action
        self.sent[key] = body
        return "sent"
```

**The drill that IS the lab:** for the 5-step episode from the module (`plan → search → draft → EMAIL → summarize`), simulate a crash after logging `tool_call` for the email but *after the email actually sent* (the worst case: the effect landed, the log doesn't know). Then restart:

1. Project the log from scratch (Part 1).
2. `find_pending` says s4 is pending.
3. Resume: re-issue s4 **with the same key** → the tool returns `duplicate-suppressed`.
4. Continue to s5 with a fresh LLM call (no logged output exists).

Assert the three claims, in order: `llm.calls == 4` (three pre-crash + ONE resume — not 5, not 7), `len(email.sent) == 1`, `budget_spent == 0.5`. These three numbers are the whole chapter; if any is wrong, you've re-executed something.

**Crash-matrix exercise:** kill at every step boundary (5 runs), and for each record: steps re-executed, llm calls made, emails sent. All five rows should show ≤1 re-execution and exactly 1 email. The row where the crash is *before* the email's effect shows 0 re-executions for s4 (the retry does the send); the row *after* shows 0 sends (the dedupe). **Both are correct** — that's the ambiguity being *bounded*, not eliminated.

## Part 4 — Checkpoints bound the replay (30 min)

A 500-step episode shouldn't replay 500 events on restart. Add `log.checkpoint(state)` after every 10 steps; recovery = load snapshot + replay the tail. Measure: replay events processed with and without checkpoints for a 200-step episode (20 vs 200). The trade to write down: checkpoint cost (a durable write every 10 steps) vs. recovery time (10× fewer events) — and the knob a real system exposes ("checkpoint every N steps OR every $M of budget", because budget is what crashes cost).

## Part 5 — Real LLM, real money, real stakes (stretch)

Point the `llm` tool at a real API with a scripted 3-step episode and a hard $0.05 budget. Kill the process (actually `kill -9`, not a mock) after step 2. The lesson that no mock can teach: the resumed episode must reuse the *logged* output of step 2 — if your code re-asks the model, you'll see it in the bill and in a subtly different plan. Non-determinism + retry = a *different* episode; the log is what keeps it the same one.

## What you must be able to say afterward

1. "My agent's state is an event log; recovery is load-checkpoint-then-replay, and `find_pending` names the one ambiguous step."
2. "LLM outputs are logged, not recomputed — a crash at step 7 of 12 re-bills exactly 0 model calls."
3. "Every side effect carries `episode:step` as an idempotency key; the email drill proves 2 calls → 1 send."
4. "Checkpointing is a dial: every 10 steps cost __ writes and cut recovery from __ events to __."

## Failure injection checklist

- [ ] crash after intent, before effect → effect happens once (on resume)
- [ ] crash after effect, before result → dedupe no-op, no double-send
- [ ] crash mid-LLM → logged output reused, zero re-billing
- [ ] 5-boundary crash matrix: all rows ≤1 re-execution, exactly 1 email
- [ ] checkpoint replay measured (N vs N/10)

## System-design question

Your computer-use agent runs 40-minute episodes and occasionally hits its 3-hour tool timeout mid-episode. Design the durability layer: what's in the log, what's in checkpoints, what the idempotency key is for each of its five tools (browser click, file write, shell command, API call, payment), and which tool *cannot* be made safely retryable — and what you do about that one.

---

**SOLUTION:** `labs/code/durable_agent/run.py` + `tests/test_durable_agent.py` (6 tests covering every checkpoint above). Run it: `python labs/code/durable_agent/run.py`.
