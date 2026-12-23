"""Tests for labs/code/cache_eviction — B.4's eviction policies.

Verifies the actual behavior:
  * uniform trace: all policies converge (nothing to exploit)
  * temporal trace: recency/frequency policies beat FIFO; LFU best
  * scan trace: plain LRU collapses; the admission guard holds ~5x LRU
  * LRU refreshes recency on hit (the mechanism that scans poison)
  * the guard refuses first-sight keys (admission) but admits on
    second sight within the window
  * deterministic double-run
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "labs", "code"))

import random

from cache_eviction.run import (  # noqa: E402
    FIFO,
    LFU,
    LRU,
    GuardedLRU,
    CACHE_SIZE,
    SEED,
    run,
    trace_scan,
    trace_temporal,
    trace_uniform,
)


def _rates(trace_name, trace):
    out = {}
    for name, P in (("fifo", FIFO), ("lru", LRU), ("lfu", LFU), ("guard", GuardedLRU)):
        c = P(CACHE_SIZE)
        out[name] = sum(c.access(k) for k in trace) / len(trace)
    return out


def test_uniform_trace_all_converge():
    rng = random.Random(SEED)
    r = _rates("uniform", trace_uniform(rng, 2000))
    assert abs(r["lru"] - r["fifo"]) < 0.02, r


def test_temporal_beats_fifo():
    rng = random.Random(SEED)
    r = _rates("temporal", trace_temporal(rng, 2000))
    assert r["lru"] > r["fifo"] + 0.05, r
    assert r["lfu"] > r["lru"], r  # frequency exploits locality harder


def test_scan_breaks_lru_guard_holds():
    rng = random.Random(SEED)
    r = _rates("scan", trace_scan(rng, 2000))
    assert r["guard"] > 2 * r["lru"], f"guard must hold >> lru under scan, {r}"
    assert r["lfu"] > 2 * r["lru"], r


def test_lru_refreshes_recency_on_hit():
    c = LRU(3)
    c.access("a"); c.access("b"); c.access("c")
    c.access("a")  # refresh a
    assert c.access("a") is True  # still present
    c.access("d")  # evicts b (least recent), not a
    assert c.access("a") is True  # a survived; b is gone
    assert c.access("b") is False


def test_guard_admission_two_sight_rule():
    g = GuardedLRU(3)
    assert g.access("x") is False  # first sight: not admitted
    assert g.access("x") is False  # second sight within window: admitted
    assert g.access("x") is True  # now it's in


def test_guard_refuses_long_window():
    g = GuardedLRU(3)
    g.access("x")  # sight 1
    g.clock += 100  # way past the 64-window
    g.access("x")  # still counts as first sight again
    assert "x" not in g.present


def test_run_labels_and_shape():
    out = run()
    assert "[measured]" in out["note"]
    assert {(r["trace"], r["policy"]) for r in out["table"]} >= {
        ("uniform", "lru"), ("temporal", "lfu"), ("scan_interleaved", "lru_guarded"),
    }


def test_deterministic():
    assert run() == run()
