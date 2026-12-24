# db_index — B-tree vs full scan, the planner's table

Indexing is taught conceptually across the curriculum (a4's serving
store, the SQL one-pagers); the *cost model* — why an index wins, and
when it loses — is the classic engineering table this module runs with
a real B-tree (order 64, real node splits, counted descent).

## What it implements

| Piece | What it answers | Where taught |
|---|---|---|
| **BTree** | order-64 B-tree: real insert splits, real range descent with a nodes-visited counter | one-pager 06, a4 |
| **Full scan** | the sequential alternative: every row touched | — |
| **Selectivity ladder** | point / 0.1% / 5% / 40% ranges over 10,000 rows | the planner's daily decision |

## Run

```bash
python -m labs.code.db_index.run
python -m pytest tests/test_db_index.py -q
```

## Seeded results (2026-12-24, seed 20261224) — [measured]

10,000 distinct sorted rows; tree depth 3; counters are **rows touched**
and **B-tree nodes visited** (in-memory — the I/O story is stated, not
simulated):

| Query | Rows matched | Index nodes | Index rows | Scan rows | Index advantage |
|---|---:|---:|---:|---:|---:|
| point lookup | 1 | **3** | 1 | 10,000 | **10,000×** |
| range 0.1% | 8 | 4 | 8 | 10,000 | 1,250× |
| range 5% | 493 | 20 | 493 | 10,000 | 20× |
| range 40% | 4,064 | **134** | 4,064 | 10,000 | **2.5×** |

**The reading.** The index pays log-cost: a point lookup touches 3
nodes (the tree's depth) against a 10,000-row scan — the order-of-
magnitude story everyone knows. The ladder *down* is the story they
don't: at 5% selectivity the advantage is 20×; at 40% it collapses to
2.5× — and crucially the index now visits **134 nodes** to reassemble
4,064 rows that a sequential pass reads *in order*. Sequential reads
are cheaper per page than tree hops (the reason real planners
switch to scans near this crossover), and every extra "covered" index
column avoids the row fetch entirely. The whole table is the query
planner's daily decision, measured.

The B-tree is verified correct: a full-span range query returns
exactly the sorted 10,000 rows (the test pins membership *and* order).

## Interview connections

- **Q-BR-1** (the storage bank): "when does an index hurt?" — the 40%
  row is the answer with numbers.
- **a4**'s serving store / feature store: the point-lookup row is why
  they're key-value shaped.
- **Q-D1/D.2**: the B-tree is the log-structured counterpart the
  chapter contrasts with LSMs — this module is the B-tree side of that
  pair.

## Reproducibility

Seed fixed (20261224), stdlib only, <1s, no network. Results carry
`[measured]` with in-memory counters (the note says the I/O story is
stated, not simulated). Artifact in `docs/audit/artifacts/db_index.json`.
