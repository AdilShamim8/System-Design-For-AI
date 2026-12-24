"""Tests for labs/code/tracing — the causal span tree.

Verifies the actual behavior:
  * the critical path is a real root-to-leaf chain through the tree
  * baseline's critical path runs through retrieval (the 24ms scan)
  * the cache retrofit saves exactly the scan's replacement cost and
    the critical path RE-ROUTES through ad_fetch (the lesson)
  * totals match the stated timings arithmetic
  * span counts and structure survive the retrofit
  * deterministic double-run
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "labs", "code"))

from tracing.run import build_trace, critical_path, iter_spans, run  # noqa: E402


def test_baseline_cp_through_retrieval():
    root = build_trace(False)
    cp = critical_path(root)
    assert cp == ["request", "retrieval", "render", "template"]


def test_cache_hit_cp_reroutes():
    root = build_trace(True)
    cp = critical_path(root)
    assert cp == ["request", "ad_fetch", "render", "template"]  # the path MOVED


def test_totals_arithmetic():
    base, cached = build_trace(False), build_trace(True)
    assert base.end == 44  # 9 + max(38, 26) + 6: retrieval owned the wait
    assert cached.end == 32  # 9 + max(14, 26) + 6: ad_fetch owns it now


def test_cache_saves_the_scan():
    out = run()
    assert out["cache_retrofit_saved_ms"] == 12  # 44 - 32


def test_spans_survive_retrofit():
    base, cached = build_trace(False), build_trace(True)
    assert len(list(iter_spans(base))) == 10
    assert len(list(iter_spans(cached))) == 10  # same structure, new timings


def test_dominant_span_moves():
    out = run()
    rows = {r["scenario"]: r for r in out["table"]}
    assert rows["baseline"]["largest_cp_span"] == "retrieval"
    assert rows["cache_hit"]["largest_cp_span"] == "ad_fetch"


def test_run_labels_and_shape():
    out = run()
    assert "[measured]" in out["note"]
    assert "STATED timings" in out["note"]
    assert [r["scenario"] for r in out["table"]] == ["baseline", "cache_hit"]


def test_deterministic():
    assert run() == run()
