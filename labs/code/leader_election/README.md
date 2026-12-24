# leader_election — D.3's Raft, runnable: terms, elections, replication

The consensus chapter teaches Raft with its real terms (term, election
timeout, log matching) and its diagram
([diagrams/13-raft.md](../../diagrams/13-raft.md)); this module runs
the committee so the properties are *observed*, not recited.

## What it implements

| Piece | What it answers | Where taught |
|---|---|---|
| **Follower/candidate/leader** | the three roles and the randomized election timeouts that break split votes | D.3 §"Raft in one act" |
| **Log-up-to-dateness voting** | the safety rule: a voter refuses any candidate whose log is behind (compared on last-term-then-length) | D.3's "who has quorum authority" |
| **Heartbeats + step-down** | the deposed leader steps down on seeing a higher term — otherwise two "leaders" coexist | D.3's term semantics |
| **Log matching + catch-up** | crashed followers diverge and rejoin behind, catching up via replication | D.3's replication rules |

## Run

```bash
python -m labs.code.leader_election.run
python -m pytest tests/test_leader_election.py -q
```

## Seeded results (2026-12-24, seed 20261224) — [measured]

5 nodes, 60 ticks; crash windows: node 0 (tick 9-30), node 4
(30-45), node 2 (20-40):

| Metric | Value |
|---|---|
| elections held | 3 |
| split votes | 1 |
| max term | 2 |
| committed entries | 15 |
| **stale-candidate wins** | **0** |
| final roles | one leader (node 3), four followers |
| final log lengths | 15/15/15/15/15 — converged |

**The leader trace** (`leader_history` in the artifact): node 4
elected at tick 7 → **killed at 30 → the void (no leader) → node 3
elected at tick 41**. That is the whole chapter in one timeline: a
leader dies, the cluster tolerates a leaderless interval (the void —
Raft's honest answer to "is it dead?"), a new election resolves —
including one split vote retried at a new term — and the successor is
the node whose log was up-to-date *because voters refuse stale
candidates* (node 3, not any lagging recoveree). Logs converge to 15
everywhere including both recovered nodes.

**Simplifications stated** (per D.3's scope): no client interaction
model, no snapshotting, no membership changes — election + log
replication only.

## Interview connections

- **D.3** / Q-BR-8: "how does a cluster pick one leader when any
  member can fail?" — the trace *is* the answer: randomized timeouts,
  term-gated votes, void, re-election.
- **D.0**'s quorum arithmetic promoted: the vote rule is the
  majority-overlap made *active*.
- **Q-AG-11** (agentic infra): the same pattern under etcd/Consul
  control planes the chapter names.

## Reproducibility

Seed fixed (20261224), stdlib only, <1s, no network. Results carry
`[measured]`; artifact in `docs/audit/artifacts/leader_election.json`.
