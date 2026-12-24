# kv_cache — B.0's prefill/decode asymmetry, measured

B.0 teaches that generation is two-phase; B.2 and the gateway diagram
reference KV caching as the mechanism. The cost model — *why* a cached
prefix makes turn two cheap, in numbers — is the serving table this
module runs.

## What it implements

| Piece | What it answers | Where taught |
|---|---|---|
| **Two-phase forward** | prefill (process the prompt) vs decode (each new token attends over kept context) — the stated cost model: per-token work linear in kept context | B.0's box-that-predicts |
| **No-cache config** | every turn reprocesses the full history | the naive client |
| **Cached config** | prefix hit: only new tokens prefill; prior KV reused | B.2, diagram 03 (LLM gateway) |

## Run

```bash
python -m labs.code.kv_cache.run
python -m pytest tests/test_kv_cache.py -q
```

## Seeded results (2026-12-24) — [measured]

A 3-user/3-assistant conversation (user turns 40/60/30 tokens,
assistant turns 120/200/150):

| Config | Prefill tokens | Attention pairs | Ratio |
|---|---:|---:|---:|
| no_cache | **710** | 863,100 | — |
| cached | 130 | 414,700 | **2.1×** |

**The reading.** Without the cache, each user turn reprocesses the
*entire* history: 40, then 100+60, then 400+30 — 710 prefill tokens
for 130 tokens of *actual new content*, and the attention work
compounds quadratically with conversation length. With the KV cache
the prefix is a hit: each turn prefills only its own tokens and pays
new×(kept) attention — the 2.1× total-work gap *in a 3-turn chat*,
growing with every turn. That is why multi-turn chat is affordable at
all, why context windows are a real cost line (B.2's librarian), and
why providers bill cached-prefix tokens below fresh ones — the
economics behind prompt/prefix caching (B.3's gateway features and
X.4's bill).

Decode cost is *equal* in both configs (the KV of earlier turns exists
by decode time in both — recomputed or cached); the config difference
is prefill, which is the module's point and the reason the honest
ratio is 2.1×, not the 3× my first pass computed with muddled
accounting (fixed, and the commit says so).

## Interview connections

- **B.0** / Q-B1 (the serving bank): "why is the second turn of a
  chat cheaper?" — the 710-vs-130 row.
- **Q-BR-6** (cache bank): prefix caching is the LLM tier of the
  eviction module's policy space.
- **X.4**: the cached-prefix billing line, now with its arithmetic.

## Reproducibility

Deterministic, stdlib only, <1s, no network. The attention cost model
is STATED (per-token linear over kept context) — not a claim about any
transformer; the note says so. Artifact in
`docs/audit/artifacts/kv_cache.json`.
