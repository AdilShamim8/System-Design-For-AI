# tracing — the causal span tree and the critical path

Observability is taught as metrics/logging prose; the *trace* — the
causal span tree whose **critical path** owns the latency budget — is
the debugging instrument this module runs, including the surprise that
makes engineers love traces.

## What it implements

| Piece | What it answers | Where taught |
|---|---|---|
| **Span tree** | 4-service pipeline (gateway → auth → retrieval → render) with a **parallel branch** (ad_fetch racing retrieval) — the structure dashboards flatten | X.2 prose |
| **Critical-path walk** | the longest dependency chain: the path that sets total latency | the profiler's path |
| **Cache-hit retrofit** | retrieval served from cache: the trace shrinks *and the path re-routes* | the optimization that "did nothing" |

## Run

```bash
python -m labs.code.tracing.run
python -m pytest tests/test_tracing.py -q
```

## Seeded results (2026-12-24) — [measured]

Synthetic trace, stated timings (ms); 10 spans each scenario:

| Scenario | Total | Critical path | Dominant CP span |
|---|---:|---|---|
| baseline | 44 | request → **retrieval** → render → template | retrieval 29 |
| cache_hit | 32 | request → **ad_fetch** → render → template | ad_fetch 17 |

**The reading.** Baseline's latency budget is owned by retrieval (the
24ms vector scan, 29ms with rerank). The cache retrofit saves exactly
its 12ms — and then does *nothing more*, because the critical path
**re-routes through ad_fetch** (the 17ms parallel branch that was
always there, invisible while retrieval dominated). Every number the
trace computes would have been invisible in a service-level latency
dashboard: the 24ms scan looked like "retrieval p95 high," and the
post-optimization plateau looks like "cache isn't helping" — both
wrong, both readable from the tree in one look. That re-routing is the
reason the module exists: it's the debugging story (an optimization
whose win is masked by the path moving) that only a trace tells.

Timings are stated parameters; the span structure and the
critical-path walk are the lesson (the note says both).

## Interview connections

- **Q-BR-7** (observability bank): "how do you find the latency
  owner?" — the two critical-path rows are the answer.
- **X.2**'s prose on observability: this is the runnable instrument.
- **OpenTelemetry lineage** (REFERENCES.md): span trees, context
  propagation, sampling — this module is the mental model under the
  API.

## Reproducibility

Deterministic, stdlib only, <1s, no network. Results carry `[measured]`
with STATED timings; artifact in `docs/audit/artifacts/tracing.json`.
