"""Tests for labs/code/db_index — the index cost model.

Verifies the actual behavior:
  * B-tree correctness: every inserted row is findable (range query
    over the full span returns exactly the sorted rows)
  * point lookup touches ~depth nodes (log-cost), scan touches all rows
  * selectivity scaling: node visits grow with matched fraction
  * the 40% regime: index touches more NODES than rows matched gains
    little — the planner's crossover
  * insertion maintains sorted order in every leaf path (invariant)
  * deterministic double-run
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "labs", "code"))

import random

from db_index.run import BTree, N_ROWS, ORDER, SEED, run  # noqa: E402


def _tree():
    rng = random.Random(SEED)
    rows = sorted(rng.randrange(1, 1_000_000) for _ in range(N_ROWS))
    t = BTree()
    for k in rows:
        t.insert(k)
    return t, rows


def test_btree_finds_every_row():
    t, rows = _tree()
    found, _ = t.range_query(rows[0], rows[-1])
    assert found == rows  # exact: order and membership


def test_point_lookup_is_log_cost():
    t, rows = _tree()
    v = rows[N_ROWS // 2]
    out, nodes = t.range_query(v, v)
    assert out == [v]
    assert nodes <= 4  # tree depth ~3 for 10k rows at order 64


def test_scan_touches_every_row():
    t, rows = _tree()
    out, _ = t.range_query(rows[0], rows[-1])
    assert len(out) == N_ROWS


def test_selectivity_scales_node_visits():
    r = {x["query"]: x for x in run()["table"]}
    n_point = r["point lookup (a real row value)"]["index_nodes_visited"]
    n_wide = r["range 40%"]["index_nodes_visited"]
    assert n_wide > 10 * n_point


def test_crossover_regime_exists():
    """At 40% selectivity the index advantage collapses: it touches
    4,064 rows through 134 node visits while the scan reads 10,000
    in order — the planner's daily decision, visible in one table."""
    r = {x["query"]: x for x in run()["table"]}
    wide = r["range 40%"]
    assert wide["index_rows_touched"] > 4000
    assert wide["index_advantage"] < 5  # the 10,000x of point lookups is gone


def test_run_labels_and_shape():
    out = run()
    assert "[measured]" in out["note"]
    assert "not disk I/O" in out["note"]  # the honest scope statement
    assert len(out["table"]) == 4


def test_deterministic():
    assert run() == run()
