# 15 — The Durable Agent: Checkpoint Before You Act

*The substrate under C.7 — an agent episode that survives crashes by event-sourcing its own progress.*

```mermaid
flowchart TB
    REQ["user request<br/>episode:99 start"] --> ENGINE["agent engine<br/>(stateless replayer)"]
    ENGINE --> STEP1
    subgraph EPISODE["episode 99 — durable state"]
        LOG[("event log:<br/>1. plan made<br/>2. tool:search ✓<br/>3. tool:fetch ✓<br/>4. tool:email → PENDING<br/>checkpoint @ step 4")]
        STEP1["step 1: plan<br/>→ append event 1"]
        STEP2["step 2: search tool<br/>→ append event 2 + result"]
        STEP3["step 3: fetch tool<br/>→ append event 3 + result"]
        STEP4["step 4: email tool<br/>→ append PENDING<br/>→ EXECUTE"]
    end
    STEP1 --> STEP2 --> STEP3 --> STEP4
    STEP4 --> LOG
    CRASH{{"process dies mid-step-4"}}
    CRASH -.->|"email may or may not have sent"| LOG
    RELAUNCH["restart: replay events 1–3<br/>(deterministic, no re-execution)"] --> ENGINE2["engine resumes AT step 4"]
    ENGINE2 -->|"idempotency key: episode99:step4"| EMAIL["email tool:<br/>already sent? skip : send"]
    LOG --> RELAUNCH
```

## What the diagram says

**State is a log, not a variable.** The engine doesn't hold the episode in memory and hope; it appends every step's *decision and result* to a durable event log (backed by the replication/quorum machinery of D.0 — "did my checkpoint reach 2 of 3 nodes?"). The in-memory state is just a cache of the log.

**Recovery is replay, not recovery.** On restart, the engine re-reads the log and reconstructs "I planned X, searched Y, fetched Z, and was about to email." Deterministic steps re-derive from their logged inputs — *without re-executing* side effects. Execution resumes exactly at the interrupted boundary.

**The ambiguity is one step wide.** The crash may have happened before or after the email left. The idempotency key (`episode99:step4`) is carried into the tool, so the retry is a no-op if the send already happened. Durable execution doesn't remove ambiguity — it *bounds* it to the last un-acked step and makes the retry safe. That's the at-least-once + idempotency pattern from D.4, pointed at agent state.

**Checkpoints bound the replay.** Event logs grow; a checkpoint (a snapshot at step k plus subsequent events) means recovery = load snapshot + replay events k+1…, not the whole history. Same trade as stream processing's checkpoints — memory bounded, replay bounded, snapshot cost paid on a schedule.

## The failure boundaries to narrate

1. **Non-deterministic steps (an LLM call) can't be replayed from inputs** — so their *outputs* are logged, not recomputed. Replay re-reads the model's answer; it doesn't ask again (asking again costs money and gives a different answer — both bad).
2. **Side effects without idempotency keys:** the retry re-sends the email; the customer gets two. Every externally-visible action carries the key.
3. **Checkpoint frequency vs. recovery time:** checkpoint every step (safe, slow) vs. every 50 steps (fast, longer replays). Tune to the episode length and blast radius.
4. **The human in the loop:** an approval event is just another logged event — the episode parks at "awaiting approval" and resumes days later. Durability is what makes long-running, human-paced workflows possible at all.

**Say it in an interview:** "The agent is an event-sourced state machine: every step and every tool result is a durable event, LLM outputs are logged not recomputed, side effects carry idempotency keys, and recovery is load-checkpoint-then-replay — so a crash costs one step of ambiguity and zero steps of re-execution."
