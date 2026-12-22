"""Tests for labs/code/drift_monitor — A.7's drift detectors, executable.

Verifies the actual behavior:
  * PSI near zero on stable traffic, clearly above watch on shifted
  * variance change is caught too (not just mean shifts)
  * bin edges come from the REFERENCE (live OOB values can't crash it)
  * concept-drift simulation: frozen model degrades after relationship turns
  * deterministic: same seed, same numbers
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "labs", "code"))

import numpy as np

from drift_monitor.run import (  # noqa: E402
    SEED,
    kl_divergence,
    psi,
    rolling_accuracy_drift,
    run,
)


def _stable_pair():
    rng = np.random.default_rng(SEED)
    return rng.normal(0, 1, 4000), rng.normal(0, 1, 1500)


def test_psi_stable_near_zero():
    ref, live = _stable_pair()
    assert psi(ref, live) < 0.05, "stable traffic must read as stable"


def test_psi_flags_mean_shift():
    rng = np.random.default_rng(SEED)
    ref = rng.normal(0, 1, 4000)
    shifted = rng.normal(0.75, 1, 1500)
    value = psi(ref, shifted)
    assert value > 0.25, f"0.75-sigma shift must exceed the act threshold, got {value}"


def test_psi_flags_variance_change():
    rng = np.random.default_rng(SEED)
    ref = rng.normal(0, 1, 4000)
    broadened = rng.normal(0, 2.0, 1500)
    value = psi(ref, broadened)
    assert value > 0.1, f"2x variance must at least hit watch, got {value}"


def test_kl_divergence_directional_and_sensitive():
    ref, live = _stable_pair()
    assert kl_divergence(ref, live) < 0.02
    rng = np.random.default_rng(SEED)
    ref = rng.normal(0, 1, 4000)
    shifted = rng.normal(1.0, 1, 1500)
    assert kl_divergence(ref, shifted) > 0.25


def test_bins_from_reference_only_outofrange_live_ok():
    """Live values outside the reference range land in the open tail bins —
    no crash, and the drift still reads."""
    rng = np.random.default_rng(SEED)
    ref = rng.normal(0, 1, 2000)
    far = rng.normal(25, 1, 500)  # wildly out of range
    value = psi(ref, far)
    assert value > 0.25, "far-away live data must register as drift"
    assert np.isfinite(value)


def test_concept_drift_degrades_frozen_model():
    curve = rolling_accuracy_drift()
    pre = np.mean([r["accuracy"] for r in curve[:30]])
    post = np.mean([r["accuracy"] for r in curve[45:]])
    assert pre > post, "frozen model must degrade after relationship turns"
    assert post < 0.92, f"degradation must be visible, got {post}"


def test_run_returns_measured_with_seed():
    out = run()
    assert out["seed"] == SEED
    assert out["scenarios"]["stable"]["psi"] < out["scenarios"]["mean_shift"]["psi"]
    assert out["scenarios"]["stable"]["psi"] < out["scenarios"]["variance_change"]["psi"]
    assert "note" in out and "[measured]" in out["note"]
    # thresholds labeled heuristic, never presented as measured
    assert "[heuristic]" in out["psi_thresholds"]["class"]


def test_deterministic_double_run():
    assert run() == run()
