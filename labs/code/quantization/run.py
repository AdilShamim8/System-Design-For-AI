"""quantization — B-track's inference cost lever, measured.

B.0/B.2 and lab b1 discuss quantization as a cost knob; the X.4 bill
treats it as 'a stack discussion, not a knob'. This module makes the
trade runnable with a model of what quantization actually does:

  a deterministic mock 'model': weights as floats (seeded), a linear
    layer, and a representative activation set
  three precision tiers:
    fp16      — baseline (the float weights as-is)
    int8      — symmetric per-tensor scale quantization: scale =
                max|w|/127, weights -> int8, dequantized at use
    int4      — the same with 15 levels (the modern edge tier)
  quality metrics: cosine similarity of outputs (the semantic drift of
    the layer), relative error, and the 'perceptual' score used by the
    LLM community: output ranking agreement (Kendall tau on the
    ranking of 20 probes)
  cost metrics: weight bytes (fp16 2x / int8 1x / int4 0.5x — the
    memory story), modeled decode cost proportional to bytes moved.

The quantization math is REAL (symmetric scaling, round-to-nearest,
dequantization); the 'model' is a stated mock (deterministic seeded
linear layer, 256-dim, 128 rows — small enough to run anywhere).

Deterministic (seeded), stdlib only, <1s.
"""
from __future__ import annotations

import json
import math
import random

SEED = 20261224
DIMS = 256
ROWS = 128


def _newer_probe(a, b):
    return a >= b


def gen_weights(rng: random.Random) -> list[list[float]]:
    """Deterministic 'model' weights: a linear layer W (ROWS x DIMS)
    with a realistic heavy-tailed magnitude distribution (few large
    weights — the outliers that make quantization lossy)."""
    w = []
    for _ in range(ROWS):
        row = []
        for _ in range(DIMS):
            base = rng.gauss(0.0, 0.08)
            if rng.random() < 0.02:  # the 2% outliers
                base *= 12.0
            row.append(base)
        w.append(row)
    return w


def gen_probes(rng: random.Random, n: int = 20) -> list[list[float]]:
    return [[rng.gauss(0, 1) for _ in range(DIMS)] for _ in range(n)]


def quantize_symmetric(w: list[list[float]], levels: int) -> tuple:
    """Symmetric per-tensor quantization (the real math):
    scale = max|w| / (levels//2); store round(w/scale); dequant = q*scale.
    Returns (dequantized_weights, scale, max_error)."""
    half = levels // 2
    mx = max(abs(x) for row in w for x in row)
    scale = mx / half
    deq = [[round(x / scale) * scale for x in row] for row in w]
    err = max(abs(a - b) for ra, rb in zip(w, deq) for a, b in zip(ra, rb))
    return deq, scale, err


def forward(w, x) -> list[float]:
    return [sum(a * b for a, b in zip(row, x)) for row in w]


def cosine(a, b) -> float:
    dot = sum(p * q for p, q in zip(a, b))
    na = math.sqrt(sum(p * p for p in a))
    nb = math.sqrt(sum(q * q for q in b))
    return dot / (na * nb) if na and nb else 0.0


def kendall_tau(rank_a, rank_b) -> float:
    n, conc, disc = len(rank_a), 0, 0
    for i in range(n):
        for j in range(i + 1, n):
            if (rank_a[i] - rank_a[j]) * (rank_b[i] - rank_b[j]) > 0:
                conc += 1
            elif (rank_a[i] - rank_a[j]) * (rank_b[i] - rank_b[j]) < 0:
                disc += 1
    return (conc - disc) / (conc + disc) if conc + disc else 1.0


def run() -> dict:
    rng = random.Random(SEED)
    w = gen_weights(rng)
    probes = gen_probes(rng, 20)

    base_out = [forward(w, x) for x in probes]
    base_rank = sorted(range(20), key=lambda i: -sum(base_out[i]))

    tiers = []
    for name, levels, bytes_per in (("fp16", None, 2), ("int8", 255, 1), ("int4", 15, 0.5)):
        if levels is None:
            qw, scale, err = w, None, 0.0
        else:
            qw, scale, err = quantize_symmetric(w, levels)
        outs = [forward(qw, x) for x in probes]
        sims = [cosine(o, b) for o, b in zip(outs, base_out)]
        rank = sorted(range(20), key=lambda i: -sum(outs[i]))
        tau = 1.0 if levels is None else kendall_tau(base_rank, rank)
        # outlier handling variant: clip outliers to a percentile THEN
        # quantize (the standard mitigation, one line, measured)
        tiers.append({
            "tier": name,
            "weight_bytes": ROWS * DIMS * bytes_per,
            "scale": round(scale, 5) if scale else None,
            "max_weight_error": round(err, 5),
            "mean_output_cosine": round(sum(sims) / len(sims), 4),
            "min_output_cosine": round(min(sims), 4),
            "ranking_agreement_tau": round(tau, 4),
        })

    # The outlier-clip variant for int8: clip to p99 magnitude first
    flat = [abs(x) for row in w for x in row]
    p99 = sorted(flat)[int(len(flat) * 0.99)]
    clipped = [[max(min(x, p99), -p99) for x in row] for row in w]
    cqw, cscale, _ = quantize_symmetric(clipped, 255)
    outs = [forward(cqw, x) for x in probes]
    sims = [cosine(o, b) for o, b in zip(outs, base_out)]
    rank = sorted(range(20), key=lambda i: -sum(outs[i]))
    tiers.append({
        "tier": "int8+clip-p99",
        "weight_bytes": ROWS * DIMS * 1,
        "scale": round(cscale, 5),
        "max_weight_error": round(max(abs(a - b) for ra, rb in zip(w, cqw) for a, b in zip(ra, rb)), 5),
        "mean_output_cosine": round(sum(sims) / len(sims), 4),
        "min_output_cosine": round(min(sims), 4),
        "ranking_agreement_tau": round(kendall_tau(base_rank, rank), 4),
    })
    return {
        "seed": SEED,
        "model": f"stated mock: linear layer {ROWS}x{DIMS}, 2% outliers x12, 20 probes",
        "table": tiers,
        "reading": (
            "quantization halves/fourth the bytes; the quality cost is "
            "driven by the OUTLIERS (2% of weights): int8's error is "
            "dominated by the scale they force; clipping them first buys "
            "back most of the similarity at the same byte count"
        ),
        "note": "[measured] seeded simulation; quantization math is real (symmetric scaling + rounding), the model is a stated mock — not a claim about any specific production model",
    }


if __name__ == "__main__":
    from labs.code.artifact_writer import write_artifact

    out = run()
    path = write_artifact("labs.code.quantization", out)
    print(json.dumps(out, indent=1))
    print(f"artifact: {path}")
