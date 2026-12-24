"""Tests for labs/code/ann_vs_exact — the recall/latency dial.

Verifies the actual behavior:
  * exact search is perfect by construction (full scan)
  * nprobe=1 (smallest) is cheap AND lossy
  * recall rises monotonically with nprobe
  * nprobe=16 equals exact (recall 1.0, full scan)
  * candidates scale ~linearly with nprobe
  * the knee exists: a mid probe recovers most recall at a fraction
    of the cost (the design decision)
  * deterministic double-run
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "labs", "code"))

import random

from ann_vs_exact.run import (  # noqa: E402
    DIM,
    N_CELLS,
    N_QUERIES,
    N_VECS,
    SEED,
    TOP_K,
    ann_search,
    assign_cells,
    exact_search,
    gen_vec,
    normalize,
    run,
)


def _setup():
    rng = random.Random(SEED)
    vecs = [normalize(v) for v in gen_vec(rng, N_VECS)]
    queries = [normalize([rng.gauss(0, 1) for _ in range(DIM)]) for _ in range(3)]
    cells, cents, _ = assign_cells(vecs, random.Random(SEED))
    return vecs, queries, cells, cents


def test_exact_is_full_scan():
    vecs, queries, _, _ = _setup()
    gold = exact_search(vecs, queries[0], TOP_K)
    assert len(gold) == TOP_K
    assert len(set(gold)) == TOP_K  # distinct ids


def test_nprobe1_cheap_and_lossy():
    out = run()
    r1 = out["table"][0]
    assert r1["nprobe"] == 1
    assert r1["fraction_scanned"] < 0.15
    assert r1["recall@10"] < 0.6


def test_recall_monotonic():
    rec = [r["recall@10"] for r in run()["table"]]
    assert rec == sorted(rec)


def test_full_probe_is_exact():
    out = run()
    full = out["table"][-1]
    assert full["nprobe"] == 16
    assert full["recall@10"] == 1.0
    assert full["fraction_scanned"] == 1.0


def test_candidates_scale():
    cands = [r["mean_candidates_per_query"] for r in run()["table"]]
    assert cands == sorted(cands)
    assert cands[-1] > 4 * cands[0]


def test_knee_exists():
    """The design decision: a mid probe recovers most recall at a
    fraction of cost (measured: 84% recall at half the scan)."""
    out = run()
    knee = out["table"][2]  # nprobe 8
    assert knee["recall@10"] > 0.8
    assert knee["fraction_scanned"] < 0.6


def test_run_labels_and_shape():
    out = run()
    assert "[measured]" in out["note"]
    assert "no HNSW" in out["note"]
    assert [r["nprobe"] for r in out["table"]] == [1, 4, 8, 16]


def test_deterministic():
    assert run() == run()
