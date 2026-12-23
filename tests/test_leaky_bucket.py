"""Tests for labs/code/leaky_bucket — shaping vs admission.

Verifies the actual behavior:
  * passthrough transmits the burst at full amplitude
  * the shaper clamps output at the drain rate (max burst == drain)
  * overflow is dropped, never queued past capacity
  * the queue drains at the constant rate between arrivals
  * shaping trades throughput for smoothness (dropped > 0 under burst)
  * deterministic double-run
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "labs", "code"))

import random

from leaky_bucket.run import (  # noqa: E402
    SEED,
    LeakyBucket,
    arrival_stream,
    run,
    simulate,
)


def test_passthrough_full_amplitude():
    rng = random.Random(SEED)
    arrivals = arrival_stream(rng)
    out = simulate(None, arrivals)
    assert out["max_burst_at_consumer"] == max(arrivals)
    assert out["dropped_total"] == 0


def test_shaper_clamps_at_drain_rate():
    rng = random.Random(SEED)
    arrivals = arrival_stream(rng)
    out = simulate(LeakyBucket(capacity=6, drain_per_tick=2.0), arrivals)
    assert out["max_burst_at_consumer"] == 2
    assert out["emitted_total"] < out["arrivals_total"]  # smoothing = loss


def test_overflow_dropped_not_queued():
    lb = LeakyBucket(capacity=3, drain_per_tick=0)
    r = lb.offer(5)  # 5 into capacity 3
    assert r["admitted"] == 3 and r["dropped"] == 2
    assert lb.queue == 3


def test_constant_drain_between_arrivals():
    """Each offer() drains min(queue, rate): the leak ticks on every
    call, whether or not anything arrives — the smoothing mechanism."""
    lb = LeakyBucket(capacity=4, drain_per_tick=1.0)
    r0 = lb.offer(4)  # admits 4, drains 1 -> depth 3
    assert r0["admitted"] == 4 and r0["queue_depth"] == 3.0
    r1 = lb.offer(0)  # nothing arrives; still drains -> depth 2
    assert r1["emitted"] == 1.0 and r1["queue_depth"] == 2.0
    r2 = lb.offer(0)  # -> depth 1
    assert r2["emitted"] == 1.0 and r2["queue_depth"] == 1.0


def test_shape_smoothing_direction():
    """The honest trade: smoothing costs throughput under overload."""
    rng = random.Random(SEED)
    arrivals = arrival_stream(rng)
    shaped = simulate(LeakyBucket(capacity=6, drain_per_tick=2.0), arrivals)
    assert shaped["dropped_total"] > 50  # substantial loss under the burst
    assert shaped["max_burst_at_consumer"] == 2


def test_run_labels_and_shape():
    out = run()
    assert "[measured]" in out["note"]
    assert [r["mode"] for r in out["table"]] == ["passthrough", "shaped"]


def test_deterministic():
    assert run() == run()
