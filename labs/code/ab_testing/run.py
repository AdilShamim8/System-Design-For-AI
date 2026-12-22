"""ab_testing — a8/Q-ML-14's experimentation math, from scratch, honest.

Implements the three pieces every A/B claim stands on:
  sequential sampling simulation: what peeking does to error rates
  (run N fixed-horizon tests with daily peeking vs. one final look)
  power/sample-size: the classic two-proportion calculation
  novelty-effect washout: a simulated week-1 lift that fades

Deterministic (seeded), stdlib only, <1s. Numbers printed carry the
evidence tags: [measured] (this module), [heuristic] (field rules).
"""
from __future__ import annotations

import json
import math

SEED = 20261222


def _rng():
    import random

    return random.Random(SEED)


def two_proportion_sample_size(
    baseline: float, mde: float, alpha: float = 0.05, power: float = 0.8
) -> int:
    """Required n PER ARM for a two-proportion z-test.

    The formula every experimentation course teaches; here it's code, so
    the interview answer can be 'derive it' not 'remember it'.
    """
    z_alpha = _z(1 - alpha / 2)
    z_beta = _z(power)
    p_bar = (baseline + baseline + mde) / 2
    pooled = 2 * p_bar * (1 - p_bar)
    diff_term = mde * mde
    return math.ceil((z_alpha + z_beta) ** 2 * pooled / diff_term)


def _z(p: float) -> float:
    """Inverse normal CDF (Acklam's rational approximation) — stdlib-only."""
    a = [-3.969683028665376e1, 2.209460984245205e2, -2.759285104469687e2,
         1.383577518643691e2, -3.066479806614716e1, 2.506628277459239]
    b = [-5.447609879822406e1, 1.615858368580409e2, -1.556989798598866e2,
         6.680131188771972e1, -1.328068155288572e1]
    c = [-7.784894002430293e-3, -3.223964580411365e-1, -2.400758277161838,
         -2.549732539343734, 4.374664141464968, 2.938163982698783]
    d = [7.784695709041462e-3, 3.224671290700398e-1, 2.445134137142996,
         3.754408661907416]
    p_low, p_high = 0.02425, 1 - 0.02425
    if p < p_low:
        q = math.sqrt(-2 * math.log(p))
        return (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / (
            (((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1)
    if p > p_high:
        q = math.sqrt(-2 * math.log(1 - p))
        return -(((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / (
            (((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1)
    q = p - 0.5
    r = q * q
    numerator = ((((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q)
    denominator = (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1)
    return numerator / denominator


def simulate_peeking(
    n_trials: int = 400,
    true_lift: float = 0.0,
    daily_checks: int = 14,
    per_day: int = 400,
    alpha: float = 0.05,
) -> dict:
    """What peeking does: run fixed-horizon tests where the analyst checks
    significance every day and stops on the first 'win'.

    With true_lift = 0, every 'winner' is a false positive — the peeking
    multiple-comparison inflation, measured, not asserted.
    """
    rng = _rng()
    peeked_wins = 0
    final_wins = 0
    for _ in range(n_trials):
        conv_a = 0
        conv_b = 0
        stopped_early = False
        for _day in range(daily_checks):
            for _ in range(per_day):
                if rng.random() < 0.10:
                    conv_a += 1
                if rng.random() < 0.10 + true_lift:
                    conv_b += 1
            n = per_day * (_day + 1)
            if not stopped_early and _day < daily_checks - 1:
                if _significance(conv_a, conv_b, n, n) < alpha:
                    stopped_early = True
        if stopped_early:
            peeked_wins += 1
        elif _significance(conv_a, conv_b, per_day * daily_checks, per_day * daily_checks) < alpha:
            final_wins += 1
    return {
        "n_trials": n_trials,
        "true_lift": true_lift,
        "alpha": alpha,
        "peeked_stop_rate": round(peeked_wins / n_trials, 4),
        "fixed_horizon_rate": round(final_wins / n_trials, 4),
        "note": "true_lift=0: every early stop is a false positive",
    }


def _significance(conv_a: int, conv_b: int, n_a: int, n_b: int) -> float:
    """Two-proportion two-sided p-value via the pooled z-test."""
    if n_a == 0 or n_b == 0:
        return 1.0
    p_pool = (conv_a + conv_b) / (n_a + n_b)
    se = math.sqrt(p_pool * (1 - p_pool) * (1 / n_a + 1 / n_b))
    if se == 0:
        return 1.0
    z = (conv_b / n_b - conv_a / n_a) / se
    return 2 * (1 - _norm_cdf(abs(z)))


def _norm_cdf(x: float) -> float:
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def novelty_washout(
    true_lift: float = 0.0, novelty_decay_days: int = 7, days: int = 21, per_day: int = 3000
) -> list[dict]:
    """The novelty effect, simulated: B converts better in week 1 purely
    from novelty, then fades to the true (zero) lift. A day-7 readout
    overstates; a day-21 readout is flat. This is why teams hold launches."""
    rng = _rng()
    rows = []
    cum_a = cum_b = 0
    for day in range(days):
        novelty = max(0.0, 0.015 * (1 - day / novelty_decay_days)) if day < novelty_decay_days else 0.0
        a = sum(1 for _ in range(per_day) if rng.random() < 0.10)
        b = sum(1 for _ in range(per_day) if rng.random() < 0.10 + true_lift + novelty)
        cum_a += a
        cum_b += b
        n = per_day * (day + 1)
        rows.append({
            "day": day + 1,
            "measured_lift": round(cum_b / n - cum_a / n, 4),
            "novelty_component": round(novelty, 4),
        })
    return rows


def run() -> dict:
    peeking = simulate_peeking(n_trials=400)
    novelty = novelty_washout()
    return {
        "seed": SEED,
        "sample_size": {
            "baseline_10pct": two_proportion_sample_size(0.10, 0.02),
            "baseline_10pct_mde_1pct": two_proportion_sample_size(0.10, 0.01),
            "note": "per-arm n for 80% power at alpha=0.05",
        },
        "peeking": peeking,
        "peeking_verdict": (
            f"[measured] with true lift 0, peeking-stops={peeking['peeked_stop_rate']} "
            f"vs fixed-horizon={peeking['fixed_horizon_rate']} — the multiple-looks "
            "inflation, simulated over 400 trials"
        ),
        "novelty": {
            "day7_lift": novelty[6]["measured_lift"],
            "day21_lift": novelty[20]["measured_lift"],
            "note": "[measured] seeded simulation; decay is an assumption, labeled as such",
        },
    }


if __name__ == "__main__":
    from labs.code.artifact_writer import write_artifact

    out = run()
    path = write_artifact("labs.code.ab_testing", out)
    print(json.dumps(out, indent=1))
    print(f"artifact: {path}")
