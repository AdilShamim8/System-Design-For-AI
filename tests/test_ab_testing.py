"""Tests for labs/code/ab_testing — a8/Q-ML-14's experimentation math.

Verifies the actual behavior:
  * z-quantiles match textbook values (the stdlib-only Acklam inverse-CDF)
  * sample size for the classic 10%->12% case lands near the textbook n
  * peeking at zero true lift produces false-positive inflation
    (the number the whole 'don't peek' lecture stands on)
  * novelty washout: day-7 lift overstated vs day-21
  * deterministic double-run
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "labs", "code"))

from ab_testing.run import (  # noqa: E402
    _norm_cdf,
    _z,
    novelty_washout,
    run,
    simulate_peeking,
    two_proportion_sample_size,
)


def test_z_matches_textbook():
    for p, want in [(0.975, 1.9600), (0.8, 0.8416), (0.99, 2.3263), (0.6, 0.2533)]:
        assert abs(_z(p) - want) < 0.002, (p, _z(p), want)


def test_norm_cdf_roundtrip():
    for p in (0.3, 0.5, 0.7, 0.95):
        assert abs(_norm_cdf(_z(p)) - p) < 0.001, p


def test_sample_size_classic_case():
    """The textbook two-proportion case: 10% baseline, 2pp MDE, 80% power,
    alpha 0.05 lands in the canonical ~3,8-4,0k per-arm range."""
    n = two_proportion_sample_size(0.10, 0.02)
    assert 3500 <= n <= 4300, n


def test_sample_size_grows_quadratically_with_smaller_mde():
    n2 = two_proportion_sample_size(0.10, 0.02)
    n1 = two_proportion_sample_size(0.10, 0.01)
    assert n1 / n2 > 3.5, (n1, n2)  # halving the MDE ~quadruples n


def test_peeking_inflates_false_positives():
    out = simulate_peeking(n_trials=300, true_lift=0.0)
    # fixed-horizon must sit near alpha; peeked must be several multiples
    assert out["fixed_horizon_rate"] < 0.05, out
    assert out["peeked_stop_rate"] > 4 * out["fixed_horizon_rate"], out


def test_novelty_washout_overstates_early():
    rows = novelty_washout()
    day7 = abs(rows[6]["measured_lift"])
    day21 = abs(rows[20]["measured_lift"])
    assert day7 > day21, "novelty must fade: day-7 readout overstates"
    assert day21 < 0.004, f"post-washout residual lift must be ~noise, got {day21}"


def test_run_carries_tags_and_seed():
    out = run()
    assert out["seed"] == 20261222
    assert "[measured]" in out["peeking_verdict"]
    assert "assumption" in out["novelty"]["note"].lower()


def test_deterministic():
    assert run() == run()
