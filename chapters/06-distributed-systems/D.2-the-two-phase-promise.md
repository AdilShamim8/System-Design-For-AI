---
chapter_id: "D.2"
title: "The Two-Phase Promise: Distributed Transactions and Sagas"
topic: "Updating several systems atomically when any of them can fail"
track: distributed
bloom_stage: ["understand", "apply", "analyze", "evaluate"]
est_read_minutes: 20
prerequisites: ["D.0"]
teaching_goal: "Walk through two-phase commit step by step, name its blocking failure (coordinator death between phases), and design the saga alternative with compensating actions — then choose between them for real AI-stack workflows like metered billing and checkpointed agent episodes."
primary_diagram: "diagrams/12-2pc-saga.md"
status: stable
last_updated: 2026-12-16
---

# D.2 — The Two-Phase Promise: Distributed Transactions and Sagas

Your agent just spent $0.42 of API budget generating an answer the user loved. Now it must (1) write the answer to the answers store, (2) decrement the tenant's budget in the metering store, and (3) append the episode to the audit log. Three systems. The write to the answers store succeeds; the metering store times out. Now what? The user has an answer nobody paid for — or, worse, the reverse: budget deducted, answer lost.

A single-machine database solves this with a transaction: all three writes commit or none do. Across three stores, that guarantee is a *distributed* transaction, and it is the point where "just wrap it in a transaction" stops being an answer and becomes a design decision.

*(Concept lineage: transactions and fault-tolerance limits are ch. 8 of* Designing Data-Intensive Applications *(2nd ed.). The saga pattern's modern revival comes from enterprise integration literature; we cite the free primary sources in our registry. Treatment below is original.)*

## What we actually need: the ACID we care about

The property we want is **atomicity across systems**: either every external effect happens, or observably none of them do. (Full ACID — including isolation across concurrent transactions — is mostly a single-database property; distributed isolation is where performance goes to die, and almost no production AI stack attempts it. Be suspicious of any design that needs it.)

## Two-phase commit: the literal answer

2PC makes one participant the **coordinator** (often the service that started the work) and the rest **participants** (the stores).

```mermaid
sequenceDiagram
    participant C as Coordinator (agent service)
    participant A as Answers store
    participant B as Metering store
    participant L as Audit log
    C->>A: PREPARE: write answer, lock row
    A-->>C: YES (prepared, holding lock)
    C->>B: PREPARE: decrement budget, lock row
    B-->>C: YES (prepared, holding lock)
    C->>L: PREPARE: append entry
    L-->>C: YES
    Note over C: all YES → decision point
    C->>A: COMMIT
    C->>B: COMMIT
    C->>L: COMMIT
    A-->>C: ACK, B-->>C: ACK, L-->>C: ACK
```

**Phase 1 (prepare/vote).** The coordinator asks every participant: "can you commit? " Each participant writes the change durably, takes whatever locks it needs, and votes YES or NO. Once a participant votes YES, it has promised to be able to commit — it must keep that prepared state and its locks until told otherwise.

**Phase 2 (commit/abort).** If every vote was YES, the coordinator writes a "commit" decision to its own log, then tells everyone to COMMIT. If any vote was NO, it tells everyone to ABORT, and prepared changes vanish.

Why does this work? Because the decision is made *once*, durably, by the coordinator, and participants only obey. No store commits unilaterally; no store aborts after voting yes.

### The failure: the coordinator dies at the worst moment

The protocol's soft spot is between the votes and the decision. Suppose the coordinator crashes after all participants voted YES but before sending COMMIT. Every participant is **blocked**: each holds its prepared state and locks, and none may commit (no decision yet) or abort (the decision might be "commit" — aborting after a YES vote would break the promise). They wait for a coordinator that may be down for an hour. Rows stay locked. Requests behind those locks pile up. The database is "up" and completely unusable for the affected data.

This is not an exotic scenario — it's the *most likely* coordinator failure mode (crash during the decision window), and it's why classic 2PC earned its reputation: **correct but blocking**. The fixes are real but heavy:

- **Coordinator recovery:** the new coordinator instance reads the old one's decision log and finishes the protocol. (Now the coordinator's own log needs replication — D.0's problem wearing a hat.)
- **Consensus-based commit:** replace the single coordinator's decision with a quorum decision — this is exactly what Paxos Commit / Raft-based systems (Spanner-style) do, at the cost of D.3's extra round trips.
- **Timeouts + heuristics:** participants give up after a timeout and guess. Guessing can break atomicity. Production systems treat these escape hatches as an admission the guarantee is gone.

## Sagas: give up isolation, keep atomicity — eventually

The saga inverts the trade. Instead of holding locks across systems, it **runs the steps as separate, local transactions** and, when something fails partway, runs **compensating actions** to undo the already-committed ones.

Our agent story as a saga:

| Step | Forward action | Compensating action (if a later step fails) |
|---|---|---|
| 1 | Write answer to answers store | delete answer |
| 2 | Decrement tenant budget | refund budget increment |
| 3 | Append audit entry | append reversal entry (never delete — audit logs are append-only by law and by conscience; see [X.3](../04-cross-cutting/X.3-the-stethoscope-on-the-system.md)) |

If step 3 fails, the saga runs compensations 2' then 1': refund the budget, delete the answer. The system ends where it started — *eventually*, having been visibly in-between.

**The price is isolation.** Between "budget decremented" and "answer written," an observer can see money leave with no answer. Concurrent sagas can interleave. Anyone who reads intermediate state sees a system mid-flight. So sagas demand:

1. **Semantic locks / pending states** — mark the answer row "PENDING" so readers know a saga owns it.
2. **Commutative, idempotent steps where possible** — design compensations to be replay-safe (the idempotency keys from [C.2](../03-agentic-system-design/C.2-the-tools-in-the-toolbox.md) and the retry rules from [0.4](../00-start-here/0.4-networks-apis-and-the-request.md) apply unchanged).
3. **A determiner** — something must observe failures and trigger compensation: either the service itself (immediate, in-process) or an orchestrator, or event-driven reactions (a topic D.4 makes precise).

**The compensation must actually work.** A compensation that can fail (the refund endpoint is down too) leaves you in a torn state; production sagas retry compensations forever, park poison cases in a dead-letter queue, and page a human — the same escalation ladder as [C.7](../03-agentic-system-design/C.7-the-checkpoint-and-the-resume.md)'s recovery and [0.4](../00-start-here/0.4-networks-apis-and-the-request.md)'s retry budget.

## Choosing: the interview answer in one table

| Question | 2PC / atomic commit | Saga |
|---|---|---|
| What do you get? | strict atomicity; no observer ever sees partial state | eventual atomicity; partial states are visible, transiently |
| What do you pay? | locks held across the network; coordinator blocking; lower availability | compensation code for every step; harder reasoning; anomaly windows |
| When it shines | same data center, few participants, strong coordinator (e.g., financial ledger + its replica set) | cross-service workflows, external APIs you don't control, anything with a human-approval step |
| Failure story | coordinator death blocks participants until recovery | failure triggers a cascade of compensations; bugs live in the undo paths |
| AI-stack examples | model-registry promote + artifact store commit; vector index build transaction | metered billing, checkpoint-then-act agent episodes, document-ingest pipelines |

The rule of thumb this course endorses: **use atomic commit when all the data lives in systems you control and the lock window is small; use a saga the moment a step calls an external API, needs human approval, or might take minutes** (an LLM generation *is* such a step — minutes-long, flaky, metered).

## Where you'll meet this in the AI stack

- **Metered billing (X.4's world).** Deduct → generate → record is a saga with money in it; the compensation "refund" is why billing systems are append-only ledgers, not mutable balances.
- **Durable agents (C.7).** A checkpoint-then-act agent episode is a saga whose compensation is often just "resume from checkpoint" — durability replaces compensation rather than complementing it.
- **Document ingestion (S.5's capstone).** Ingest → chunk → embed → index is a long pipeline; the saga compensations are "delete chunks," "delete embeddings" — and the failure window is why users see "processing" states.
- **Model rollout (X.0).** Promote-model + shift-traffic + notify is a saga with a *human* approval step in the middle — the exact case 2PC cannot express (you cannot hold locks across a Tuesday-afternoon review).

## The five questions this chapter should have planted

1. Which of my workflows write to more than one system, and what does an observer see if step k fails after step k−1 committed?
2. For each such workflow: saga or atomic commit — and can I say *why* in one sentence (external API? human approval? lock window?)?
3. Do I have a compensation for every forward step, and is it idempotent?
4. What happens when the coordinator (or orchestrator) dies mid-decision — blocked, or recovered from a log?
5. Where do torn states surface to users, and is there a pending/processing state that makes the window honest?

---

**DO** — extend it: [lab d1](../../labs/labs/track-d/lab-d1/README.md)'s final exercise wraps a two-store write in both patterns and kills the coordinator between phases; you'll watch the 2PC path block and the saga path compensate.

**PERFORM** — whiteboard exercise: take the billing story above, draw both protocols on the board, and explain to an imaginary skeptical staff engineer why you picked the saga. (Q-DS-3 in the new [distributed-systems bank](../../interview-prep/07-distributed-systems-questions.md) grades this exact performance.)

**REVIEW** — flashcards [Distributed Systems](../../interview-prep/flashcards/11-distributed-systems.md); cheatsheet [16](../../cheatsheets/16-replication-cheatsheet.md) carries the decision table.
