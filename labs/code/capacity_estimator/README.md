# capacity_estimator — the back-of-envelope, executable

Every interview bank's first step ("do the math before the boxes") is
taught nowhere as runnable. This module is the estimator: three product
shapes, real arithmetic, every derived number printing its formula.

## What it implements

| Scenario | Stated spec | The binding constraint it reveals |
|---|---|---|
| **chat_assistant** | 100k DAU × 10 queries/day, 2k-token convs | QPS + bandwidth |
| **rag_store** | 10M docs × 3 chunks, 1536-d float32 embeddings | **RAM** (index-in-memory) |
| **agent_platform** | 5k agents × 20 tool-calls/day, state+logs | write throughput |

## Run

```bash
python -m labs.code.capacity_estimator.run
python -m pytest tests/test_capacity_estimator.py -q
```

## Seeded results (2026-12-24) — [measured]

| Scenario | Headline numbers |
|---|---|
| chat | 1M conv/day → mean 11.6 QPS, **peak 34.7** (3× rule), 2B tokens/day, 12 GB/day → 13.1 TB/yr (stated 3× growth applied to every day — the conservative reading) |
| rag | 30M chunks → embeddings 368.6 GB + text 120 GB, index 586.4 GB (1.2× stated overhead) → **0.59 TB RAM** for full index |
| agent | 100k calls/day → peak 3.5 CPS, logs 1 GB/day, (logs×365 + state) × 3× replication × 4× growth → 4.4 TB/yr |

**The reading.** The three shapes differ *completely*: chat is
QPS/bandwidth-bound with modest storage; the vector store is
storage/RAM-bound (0.59 TB of RAM for the index is *the* design
constraint — not QPS, which is tiny); the agent platform is
write-throughput-bound (every call logs state). Each shape dictates a
different first architectural decision — chat needs horizontal
request serving, RAG needs sharding + quantized vectors, agents need
log-tiering — which is the entire point of doing the math before the
boxes. Specs are STATED parameters (the module's note says so); the
formulas are the lesson.

## Interview connections

- **Every scenario bank's step 4** (capacity estimation): this module
  is the runnable version of that step, wired to real product shapes.
- **Q-BR-1/Q-CC-1**: "size the system first" — the three shapes show
  why the first decision differs by shape.
- **X.4**: the chat row is the bill's arithmetic basis (2B tokens/day
  at scale).

## Reproducibility

Deterministic, stdlib only, <1s. Arithmetic on stated specs — every
number prints its formula; the artifact carries them. Artifact in
`docs/audit/artifacts/capacity_estimator.json`.
