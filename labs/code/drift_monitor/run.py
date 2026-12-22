"""drift_monitor — A.7/X.1's data & concept drift, from scratch, measurable.

Implements the three detectors an ML system actually ships:
  PSI (Population Stability Index): bin the reference distribution, compare
    live counts per bin — the feature-drift workhorse.
  KL divergence (with smoothing): same bins, the information-theoretic view.
  Concept drift proxy: label/feature correlation shift via a simple
    accuracy-degradation simulation over a sliding window.

Everything is deterministic (seeded), stdlib+numpy only, <2s.
Evidence rule: printed results carry [measured] with this module as the
REPRO (seeded, versioned by git SHA recorded at artifact-write time).
"""
from __future__ import annotations

import json
import numpy as np

SEED = 20261222


def _bin_edges(reference: np.ndarray, n_bins: int = 10) -> np.ndarray:
    """Quantile-based bin edges from the REFERENCE (never the live data —
    a common production bug: edges moving with the data they monitor)."""
    return np.quantile(reference, np.linspace(0, 1, n_bins + 1))


def psi(reference: np.ndarray, live: np.ndarray, n_bins: int = 10) -> float:
    """Population Stability Index over fixed quantile bins.

    Industry thresholds [heuristic]: <0.1 stable, 0.1-0.25 watch, >0.25 act.
    """
    edges = _bin_edges(reference, n_bins)
    edges[0], edges[-1] = -np.inf, np.inf  # open tails: no OOB bin
    ref_idx = np.clip(np.searchsorted(edges[1:-1], reference, side="right"), 0, n_bins - 1)
    live_idx = np.clip(np.searchsorted(edges[1:-1], live, side="right"), 0, n_bins - 1)
    ref_counts = np.bincount(ref_idx, minlength=n_bins) / len(reference)
    live_counts = np.bincount(live_idx, minlength=n_bins) / len(live)
    eps = 1e-6
    return float(np.sum((live_counts - ref_counts) * np.log((live_counts + eps) / (ref_counts + eps))))


def kl_divergence(reference: np.ndarray, live: np.ndarray, n_bins: int = 10) -> float:
    """KL(live || reference) over the same fixed bins (smoothed)."""
    edges = _bin_edges(reference, n_bins)
    edges[0], edges[-1] = -np.inf, np.inf
    ref_idx = np.clip(np.searchsorted(edges[1:-1], reference, side="right"), 0, n_bins - 1)
    live_idx = np.clip(np.searchsorted(edges[1:-1], live, side="right"), 0, n_bins - 1)
    p = (np.bincount(ref_idx, minlength=n_bins) + 1) / (len(reference) + n_bins)
    q = (np.bincount(live_idx, minlength=n_bins) + 1) / (len(live) + n_bins)
    return float(np.sum(p * np.log(p / q)))


def rolling_accuracy_drift(
    n_days: int = 60,
    drift_start: int = 35,
    drift_rate: float = 0.010,
) -> list[dict]:
    """Concept-drift proxy: a model trained on day-0 truth, scored on a
    stream whose label relationship ROTATES after drift_start.

    Simulated ground truth: y = f(x) with f changing at drift_start.
    The model never retrains — exactly the production default. The
    accuracy curve IS the drift signal an ops dashboard would show.
    """
    rng = np.random.default_rng(SEED)
    rows = []
    for day in range(n_days):
        x = rng.normal(0, 1, 500)
        # relationship: positive before drift, weakening after
        strength = 1.0 if day < drift_start else max(0.0, 1.0 - (day - drift_start) * drift_rate)
        y = 1 * (x * strength + 0.3 * rng.normal(0, 1, 500) > 0)
        # the frozen model: trained at full strength
        y_hat = 1 * (x > 0)
        acc = float(np.mean(y == y_hat))
        rows.append({"day": day, "accuracy": round(acc, 3),
                     "relationship_strength": round(strength, 3)})
    return rows


def run() -> dict:
    rng = np.random.default_rng(SEED)
    reference = rng.normal(0, 1, 5000)

    scenarios = {}
    # 1) stable live traffic
    live_stable = rng.normal(0, 1, 2000)
    # 2) mean shift (upstream change)
    live_shift = rng.normal(0.5, 1, 2000)
    # 3) variance change (population broadening)
    live_var = rng.normal(0, 1.5, 2000)

    for name, live in [("stable", live_stable), ("mean_shift", live_shift), ("variance_change", live_var)]:
        scenarios[name] = {
            "psi": round(psi(reference, live), 4),
            "kl": round(kl_divergence(reference, live), 4),
        }

    curve = rolling_accuracy_drift()
    pre = [r["accuracy"] for r in curve[:30]]
    post = [r["accuracy"] for r in curve[45:]]
    return {
        "seed": SEED,
        "scenarios": scenarios,
        "psi_thresholds": {"watch": 0.1, "act": 0.25, "class": "[heuristic] industry rule of thumb"},
        "concept_drift": {
            "accuracy_first_30d": round(float(np.mean(pre)), 3),
            "accuracy_last_15d": round(float(np.mean(post)), 3),
            "drift_start_day": 35,
        },
        "note": "[measured] seeded run of this module; thresholds heuristic",
    }


if __name__ == "__main__":
    from labs.code.artifact_writer import write_artifact

    out = run()
    path = write_artifact("labs.code.drift_monitor", out)
    print(json.dumps(out, indent=1))
    print(f"artifact: {path}")
