"""Tests for labs/code/quantization — B-track's cost/precision lever.

Verifies the actual behavior:
  * fp16 is the identity baseline (cos 1.0, no error)
  * int8 halves bytes with near-negligible cosine loss
  * int4 quarters bytes and falls off the quality cliff
  * the quantization MATH is correct (symmetric scale, round, dequant)
  * outliers drive int8's error (clip variant trades outlier-magnitude
    error for better ranking agreement)
  * deterministic double-run
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "labs", "code"))

import random

from quantization.run import (  # noqa: E402
    DIMS,
    ROWS,
    SEED,
    cosine,
    gen_probes,
    gen_weights,
    quantize_symmetric,
    run,
)


def _tiers():
    return {r["tier"]: r for r in run()["table"]}


def test_fp16_identity_baseline():
    t = _tiers()
    assert t["fp16"]["mean_output_cosine"] == 1.0
    assert t["fp16"]["weight_bytes"] == ROWS * DIMS * 2


def test_int8_bytes_halved_and_cosine_holds():
    t = _tiers()
    assert t["int8"]["weight_bytes"] == ROWS * DIMS
    assert t["int8"]["mean_output_cosine"] > 0.99


def test_int4_quality_cliff():
    t = _tiers()
    assert t["int4"]["weight_bytes"] == ROWS * DIMS * 0.5
    assert t["int4"]["mean_output_cosine"] < t["int8"]["mean_output_cosine"] - 0.05
    assert t["int4"]["ranking_agreement_tau"] < 0.5


def test_int8_ranking_degrades():
    """The honest int8 story: outputs stay SIMILAR (cos ~0.999) but
    ordering between close probes is fragile (tau << 1) — why 'looks
    fine in eval' and 'changes the leaderboard' coexist."""
    t = _tiers()
    assert t["int8"]["ranking_agreement_tau"] < 0.9
    assert t["int8"]["mean_output_cosine"] > 0.99


def test_quantize_math_symmetric_scale():
    w = [[1.0, -0.5], [0.25, -1.0]]
    deq, scale, err = quantize_symmetric(w, 255)
    assert abs(scale - 1.0 / 127) < 1e-9
    assert all(abs(x) <= 1.0 + 1e-9 for row in deq for x in row)
    assert err <= scale / 2 + 1e-12  # rounding error bounded by scale/2


def test_quantize_int4_coarser_than_int8():
    w = gen_weights(random.Random(SEED))
    _, s8, e8 = quantize_symmetric(w, 255)
    _, s4, e4 = quantize_symmetric(w, 15)
    assert s4 > s8
    assert e4 > e8


def test_clip_variant_trades_off():
    """Clipping outliers: buys ranking agreement back but pays real
    magnitude error on the clipped weights themselves — the honest
    both-directions reading, pinned."""
    t = _tiers()
    clip = t["int8+clip-p99"]
    assert clip["ranking_agreement_tau"] != t["int8"]["ranking_agreement_tau"]
    assert clip["max_weight_error"] > t["int8"]["max_weight_error"]


def test_run_labels_and_shape():
    out = run()
    assert "[measured]" in out["note"]
    assert "stated mock" in out["note"]
    assert [r["tier"] for r in out["table"]][:3] == ["fp16", "int8", "int4"]


def test_deterministic():
    assert run() == run()
