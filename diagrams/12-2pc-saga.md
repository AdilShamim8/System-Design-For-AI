# 12 — Two-Phase Commit vs. Saga: Two Ways to Span Systems

*The substrate under D.2 — atomic commit with a blocking window, or visible-in-between with compensation.*

```mermaid
flowchart TB
    subgraph TWOPC["2PC — atomic, blocking"]
        C1["COORDINATOR<br/>(agent service)"]
        P1["participant: answers"]
        P2["participant: budget"]
        P3["participant: audit log"]
        C1 -->|"PREPARE (lock rows)"| P1 & P2 & P3
        P1 & P2 & P3 -->|"YES — holding locks"| C1
        C1 -->|"COMMIT (decision logged)"| P1 & P2 & P3
        DEAD{{"coordinator dies<br/>between vote & commit"}}
        DEAD -.->|"participants BLOCKED<br/>locks held, can't commit or abort"| P2
    end
    subgraph SAGA["Saga — eventual, compensating"]
        S1["1. write answer"]
        S2["2. decrement budget"]
        S3["3. append audit"]
        S1 --> S2 --> S3
        S3 -->|"fails!"| COMP
        subgraph COMP["compensations run in reverse"]
            C2b["2'. refund budget"]
            C1b["1'. delete answer<br/>(mark PENDING during saga)"]
        end
    end
```

## What the diagram says

**2PC (top):** the coordinator asks every participant to PREPARE; each writes the change durably, takes locks, and votes YES — a *promise* to be able to commit. Only when all vote YES does the coordinator log a decision and broadcast COMMIT. Correctness comes from one place: the decision is made once, durably, and participants only obey. The cost is the red diamond: if the coordinator dies in the decision window, every YES-voter is stuck holding locks until a recovered coordinator finishes the protocol. **Correct but blocking.**

**Saga (bottom):** each step is a plain local transaction — no cross-system locks. When step 3 fails, compensations run in reverse: refund the budget, delete the answer. The system ends where it started, *eventually*, having been visibly in-between. Compensation is code you must write, make idempotent, and be able to retry forever — and some effects have no true inverse (an email sent, an LLM token spent), so you compensate *socially* (a reversal record, an apology credit) rather than mathematically.

## Choosing between them

| Signal | Pick |
|---|---|
| All data in systems you control, same datacenter, small lock window | **2PC** (or a consensus-backed commit) |
| Any step is an external API, a human approval, or minutes-long (an LLM call *is* one) | **Saga** |
| Money, ledgers, "must never be half-applied even for a second" | **2PC**, then question whether the ledger should be one system |
| Cross-service workflows with their own retries and outages | **Saga**, with PENDING states so the window is honest |

## The failure boundaries to narrate

1. **Coordinator death between phases (2PC):** participants block on locks; availability dies while dashboards say "up."
2. **Participant votes YES then dies:** its prepared state must survive the restart (disk-backed prepare) or the promise was a lie.
3. **Compensation that can fail (saga):** refund endpoint down too → torn state → retry-forever + dead-letter + page a human (the C.7 / 0.4 escalation ladder).
4. **The visible window:** between steps 1 and 2, an observer sees an answer nobody paid for. PENDING/PROCESSING states are not UI decoration — they are the saga's honesty mechanism.

**Say it in an interview:** "Metered generation is a saga — generate is a minutes-long external call, so locks are off the table; every step carries an idempotency key, every compensation is append-only, and the torn-state window is covered by a PENDING status with a freshness SLA."
