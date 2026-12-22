"""Tests for labs/code/rate_limiter — the four algorithms, one burst.

Verifies the actual behavior:
  * fixed window's boundary artifact: 2x-rate edge admissions
  * sliding log rejects exactly, no edge artifact
  * token bucket admits up to capacity, refills over time
  * sliding window approximates fairness without per-request memory
  * all four enforce the steady-state rate
  * deterministic double-run
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "labs", "code"))

from rate_limiter.run import (  # noqa: E402
    FixedWindow,
    SlidingLog,
    SlidingWindow,
    TokenBucket,
    run,
    simulate,
)


def test_fixed_window_boundary_artifact():
    """The classic: a burst straddling the window edge gets admitted in
    BOTH windows — 10 edge admissions against a 5/s rate."""
    out = simulate(FixedWindow(5))
    assert out["edge_admissions"] == 10, out
    assert out["admitted"] > 16  # the most permissive of the four


def test_sliding_log_no_edge_artifact():
    out = simulate(SlidingLog(5))
    assert out["edge_admissions"] == 5, out
    assert out["max_per_second"] == 5


def test_token_bucket_bounded_burst():
    out = simulate(TokenBucket(5))
    assert out["edge_admissions"] == 5, out  # capacity, not the full burst
    assert out["admitted"] >= 16  # refills admit the steady stream


def test_sliding_window_approximates_fairness():
    out = simulate(SlidingWindow(5))
    assert out["edge_admissions"] <= 6, out  # near the log's exactness
    assert out["max_per_second"] == 5


def test_all_four_enforce_steady_rate():
    for m in (FixedWindow, SlidingLog, TokenBucket, SlidingWindow):
        out = simulate(m(5))
        assert out["max_per_second"] <= 5, (m.__name__, out)


def test_token_bucket_refill_semantics():
    tb = TokenBucket(rate=2, capacity=2)
    assert tb.allow(0.0) and tb.allow(0.1)  # spend the bucket
    assert not tb.allow(0.2)  # empty
    assert tb.allow(1.1)  # refilled over a second


def test_run_labels_and_shape():
    out = run()
    assert "[measured]" in out["note"]
    names = [r["algorithm"] for r in out["table"]]
    assert names == ["FixedWindow", "SlidingLog", "TokenBucket", "SlidingWindow"]


def test_deterministic():
    assert run() == run()
