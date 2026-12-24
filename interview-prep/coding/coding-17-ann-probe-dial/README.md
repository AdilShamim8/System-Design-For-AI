# Coding 17 — Tune the Probe Dial

**Time budget: 40 min.** Open book (docs, not solutions). Narrate your
tradeoffs.

## The scenario

Search-platform screen: "Our vector index team ships IVF with
`nprobe=1` — 92% latency cut, and relevance complaints doubled. The
default was picked for the demo. Build the recall/cost curve, find the
knee, and tell me what the knob costs at each position." 40 minutes.
Stdlib only — the probe dial is the screen, not FAISS.

## Your task

1. Implement exact search (full scan, top-k by cosine) — the baseline
   ANN is judged against.
2. Implement IVF-style: partition vectors into cells by seeded
   centroids; probe the `nprobe` cells nearest the query; rank
   candidates by true cosine. Measure recall@10 vs exact.
3. The dial: nprobe 1/4/8/16 on clustered data. [Expected from the
   REPRO: 0.42 / 0.67 / 0.84 / 1.0 recall at 7.7% / 25.7% / 49.6% /
   100% scanned.]
4. The knee, in one sentence with numbers. [nprobe=8: 84% recall at
   half the scan — the position production knobs default near.]
5. The honesty question (≤4 sentences): why is the small probe so
   strong on THIS data, and what happens to the knee on uniform data
   (cells stop approximating clusters — more probes for the same
   recall)?

## Rules of engagement

- Deterministic seed; clustered 64-d vectors (30 clusters, noise) —
  state the shape as the reason.
- Run it: `python -m labs.code.ann_vs_exact.run` is the REPRO.

## After your attempt

Open [SOLUTION.md](./SOLUTION.md). Grade yourself against the rubric.
