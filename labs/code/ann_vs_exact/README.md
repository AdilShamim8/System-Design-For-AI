# ann_vs_exact — the vector-index trade: recall@k vs scan cost

B.2/B.4 teach hybrid retrieval; the vector index's *own* trade —
approximate nearest neighbors vs exact scan — is the B-track gap this
module runs on real embedding-shaped data (2,000 clustered 64-d
vectors, cosine).

## What it implements

| Piece | What it answers | Where taught |
|---|---|---|
| **Exact scan** | full scan, perfect recall by construction — the baseline every ANN is measured against | B.2's librarian |
| **IVF-style ANN** | 16 cells by seeded centroid assignment; probe the nprobe nearest cells; rank candidates by true cosine | the FAISS pattern simplified to its honest core |
| **The probe dial** | nprobe 1/4/8/16 — the knob that trades recall for cost | one-pager 03's "recall dial" |

## Run

```bash
python -m labs.code.ann_vs_exact.run
python -m pytest tests/test_ann_vs_exact.py -q
```

## Seeded results (2026-12-24, seed 20261224) — [measured]

100 queries, recall@10 vs exact:

| nprobe | Recall@10 | Candidates/query | Fraction scanned |
|---:|---:|---:|---:|
| 1 | 0.421 | 155 | 7.7% |
| 4 | 0.668 | 514 | 25.7% |
| 8 | **0.841** | 992 | **49.6%** |
| 16 (= exact) | 1.000 | 2,000 | 100% |

**The reading.** The dial is nprobe: probing 1 of 16 cells touches 7.7%
of the dataset and misses (recall 0.42); probing all 16 is exact at full
cost. **The knee: nprobe=8 — 84% recall at half the scan** — is the
design decision (production knobs default near such knees, tuned per
recall target). And the honest asymmetry: on *clustered* data a small
probe is already strong because cells ≈ clusters; uniform data needs
more probes for the same recall — the module's note says the data shape
is the reason, and its simplifications are stated (flat cells, no HNSW
graph, no PQ compression: the probe-dial mechanism is the lesson, not
FAISS's exact behavior).

## Interview connections

- **Q-B4/Q-BR-5**: "when do you accept approximate retrieval?" — the
  84%-at-half-cost knee, and what it costs downstream (rerank fixes
  recall, latency budget decides).
- **B.2**: the index's recall dial joins the hybrid-search fusion
  weights as the two knobs of retrieval quality.
- **quantization** (sibling module): PQ compression composes with IVF
  cells — the two halves of FAISS's design, each now measured.

## Reproducibility

Seed fixed (20261224), stdlib only, ~2s, no network. Results carry
`[measured]`; artifact in `docs/audit/artifacts/ann_vs_exact.json`.
