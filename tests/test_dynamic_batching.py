"""Tests for labs/code/dynamic_batching — the throughput/latency trade.

Verifies the actual behavior:
  * batching raises throughput vs unbatched (the parallelism effect)
  * both batched policies cut latency vs unbatched
  * dynamic keeps throughput at static's level WITHOUT waiting for
    stragglers (fill mean far below batch size)
  * batch cost saturates (bigger batches beyond parallelism don't help)
  * deterministic double-run
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "labs", "code"))

from dynamic_batching.run import batch_cost, run, simulate  # noqa: E402


def test_batching_raises_throughput():
    un = simulate("unbatched")
    for p in ("static", "dynamic"):
        b = simulate(p)
        assert b["throughput_per_tick"] > un["throughput_per_tick"] + 0.05, (p, b)


def test_batching_cuts_latency():
    un = simulate("unbatched")
    for p in ("static", "dynamic"):
        b = simulate(p)
        assert b["mean_latency"] < un["mean_latency"] / 3, (p, b)


def test_dynamic_fill_is_window_capped():
    d = simulate("dynamic")
    s = simulate("static")
    assert d["batch_fill_mean"] < s["batch_fill_mean"] - 3
    assert d["batch_fill_mean"] < 4  # the window closes before filling 8


def test_throughput_dynamic_equals_static():
    d, s = simulate("dynamic"), simulate("static")
    assert abs(d["throughput_per_tick"] - s["throughput_per_tick"]) < 0.1


def test_batch_cost_saturates_beyond_parallelism():
    """The parallelism model: fully flat to 8-way (cost constant at
    1.4 for b=1..8 — the accelerator absorbs them all), then linear
    growth (c16 = c8 + 1.0): the per-item share stops shrinking."""
    assert batch_cost(1) == batch_cost(8) == 1.4
    assert abs(batch_cost(16) - (batch_cost(8) + 1.0)) < 1e-9
    assert abs(batch_cost(32) - (batch_cost(8) + 3.0)) < 1e-9


def test_batch_cost_overhead_exists():
    assert batch_cost(1) > batch_cost(0)
    assert batch_cost(1) > 1.0  # overhead + work


def test_run_labels_and_shape():
    out = run()
    assert "[measured]" in out["note"]
    assert "stated model" in out["note"]
    assert [r["policy"] for r in out["table"]] == ["unbatched", "static", "dynamic"]


def test_deterministic():
    assert run() == run()
