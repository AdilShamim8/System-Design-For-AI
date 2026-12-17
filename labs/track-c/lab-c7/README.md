# Lab c7 — The Recovery Agent: An Incident, End to End

| | |
|---|---|
| **Prerequisites** | Chapters C.7 (durable execution), X.3 (observability) · Labs c2 (tools), c6 (durable agent) |
| **You will build** | A governed recovery agent that walks the full 8-step incident arc — simulate → telemetry → diagnose → propose → approve → execute → verify → audit — against sandboxed services with injectable faults |
| **Est. time** | 3 hours |
| **Cost** | $0 (fully offline, simulated services, deterministic) |
| **Dataset** | The dependency graph + fault scripts (built in); no download |

**The story.** Your on-call agent detects that five services are alerting at once. A naive agent restarts the loudest one — and makes it worse, because `api` is loud but `storage` is *broken*; everything else is collateral. A worse agent restarts all five. The agent this lab builds does what a good SRE does: reads the dependency graph, finds the failure that explains the most alerts, proposes one disruptive action, **waits for a human to approve it**, executes exactly once, verifies, and leaves a trail an auditor can replay. Every step is a mechanism you can break deliberately.

*(Concept lineage: the incident-response and governed-autonomy chapters of* Agentic Reliability Engineering *(Jámbor, 2026 — public TOC verified; concepts only). The implementation, service graph, and drills are original.)*

## The 8 steps, and where the code lives

| Step | What | Module |
|---|---|---|
| 1 SIMULATE | inject faults: `down`, `hang` | `World.inject()` |
| 2 TELEMETRY | snapshots with **correlated** alerts (fixpoint cascade) | `World.observe()` |
| 3 DIAGNOSE | bounded hypotheses; root = the failure explaining the MOST alerts | `RecoveryAgent.diagnose()` |
| 4 PROPOSE | action + risk class (read_only→destructive) + idempotency key | `RecoveryAgent.propose()` |
| 5 APPROVE | **the gate**: `auto` / `human` / `deny-all`; disruptive ⇒ human | the approval branch |
| 6 EXECUTE | idempotent (ledger suppresses retries); safe-stop blocks low-confidence disruptive acts | `RecoveryAgent.execute()` |
| 7 VERIFY | re-observe; success = zero alerts | the verify branch |
| 8 AUDIT | append-only, sequenced trail of every step | `World.audit_append()` |

## Part 1 — The world and the cascade (45 min)

Build the service graph (six services, real dependencies: api→{db,cache}, db→storage, recommender→{db,feature-store}, feature-store→db). Kill `storage` and write `observe()` so alerts **cascade transitively** — one pass is not enough (api fails through db fails through storage: that's a fixpoint, and writing it as a single loop is the classic bug).

**Checkpoint 1:** inject `storage:down`, print `observe()["alerting"]` — all five services, and *only* those five. Now inject `db:down` instead: four alert (not api's sibling cache). Say why.

## Part 2 — Bounded diagnosis (45 min)

The diagnosis loop: hypotheses cheapest-first (dependency-dead → service-dead → hang → load), each tested against the graph, **stopping** when confidence ≥ 0.9 or the budget dies. Two rules make it honest:

- **Root cause = argmax explanatory power.** `storage` explains 5 alerts; `api` explains 1. The argmax over `len(dependent_failures(a))` picks storage even though api is equally "dead."
- **The budget is a safety property.** `max_hypotheses=0` simulates a starved diagnosis: confidence stays 0.3, and (Part 4) that matters.

**Checkpoint 2:** run the storage incident with budget 5 → root=storage, confidence 0.9, tested=1. Same incident, budget 0 → confidence 0.3. Both are "diagnoses"; only one is allowed to act.

## Part 3 — The approval gate (45 min)

Actions carry risk classes (`read_only → reversible → disruptive → destructive`) and a `requires` field: `auto` or `human`. `restart-service` is **disruptive** — visible to users — so it requires a human. The agent with `approver="human"` and no human: PROPOSES, logs `awaiting-human`, and stops. It does not touch the service.

**Checkpoint 3 (the drill that IS this lab):**
- approver=`human`, db down → decision `awaiting-human`, db still down, audit shows the ask.
- approver=`deny-all` → `denied`; nothing executes.
- approver=`auto-approve-override` (demo mode) → executes; this exists so the rest of the arc can run unattended — in production the override IS the incident.

## Part 4 — Idempotent execution and the safe stop (45 min)

Two guards in `execute()`:

1. **The ledger.** Key = `action:target`. Second execution of the same key: `duplicate-suppressed` — this is C.2's idempotency discipline aimed at recovery actions, and it's what defuses the retry storm when the agent itself is retried.
2. **The safe stop.** Disruptive action + confidence < 0.5 → `blocked-low-confidence`, nothing touched. Guessing with side effects is the failure mode; escalating (a page, a human) is the correct behavior.

**Checkpoint 4:** the duplicate drill (execute twice → one `executed`, one `suppressed`); the starved-budget drill (Part 2's low-confidence diagnosis proposing a restart → blocked). Both outcomes land in the audit trail.

## Part 5 — Timeouts and the hang (30 min)

`hangs=True` on a service: `call()` returns `{"error": "timeout"}` after the bounded wait — never an infinite block. Wire a real `time.sleep`-free simulation: the hang is declared, the timeout is a decision, and the point is the **bound**. Recovery treats a timeout ≠ a down service (restarts don't fix a network partition — escalation does).

## Part 6 — The audit replay (30 min)

Everything wrote to `World.audit`: `agent_start, diagnosis, proposal, approval, execute, verify` — sequenced, append-only. Write `replay(audit)` that reconstructs the incident timeline as prose ("14:02 diagnosis: root=storage conf=0.9 … 14:02 approval: awaiting-human …"). **This is the artifact Legal asks for** (S.5's auditability requirement, delivered), and the thing your post-mortem quotes.

## What you must be able to say afterward

1. "A correlated alert storm's root cause is the failure with the largest explanatory subtree — argmax, not first-loudest."
2. "My agent executes disruptive actions only with human approval, only once (idempotency ledger), and only on confident diagnoses (safe stop)."
3. "Every step of every incident is in an append-only audit trail — I can replay any incident as prose."
4. "Timeouts and downs are different failures with different recoveries; hangs escalate, restarts don't fix partitions."

## Failure injection checklist

- [ ] storage down → 5 correlated alerts, root=storage (argmax)
- [ ] human gate holds: awaiting-human, service untouched
- [ ] deny-all: nothing executes
- [ ] duplicate execute → suppressed by the ledger
- [ ] starved budget → disruptive action blocked (safe stop)
- [ ] hang → bounded timeout, not an infinite wait
- [ ] audit replay reconstructs the incident

## System-design question

Your recovery agent may execute `clear-cache` (reversible, auto) and `restart-service` (disruptive, human) — but a new action `rollback-deploy` is *destructive and irreversible*. Where does it sit in the gate? What confidence threshold? Who approves, and what does the audit trail need to contain for that approval to be defensible six months later?

---

**SOLUTION:** `labs/code/agent_reliability/run.py` + `tests/test_agent_reliability.py` (9 tests covering every checkpoint). Run: `python labs/code/agent_reliability/run.py`.
