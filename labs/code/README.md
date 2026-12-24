# labs/code/ — The Runnable Flagship Modules

The course's labs are Markdown-guided (README + DATA + SOLUTION). This directory adds the **executable core** (37 modules): small, dependency-light Python modules that make the flagship systems *runnable and testable* — the "testable evidence" layer the mission's Phase 5 asked for. Each module is:

- **Self-contained** — stdlib + numpy/pandas/sklearn only (all pinned in `labs/requirements.txt`); no network, no paid APIs, seeds fixed.
- **Tested** — `tests/` (repo root) runs the suite in CI and locally: `python -m pytest tests/ -q`.
- **Honest** — results print with the `[measured]`/`[illustrative]` tags per `docs/STYLING.md`, and each module's docstring carries a mini-REPRO (versions, seed, what a run produces).

## The modules

| Module | Lab it makes runnable | What it does |
|---|---|---|
| [`recommender/`](./recommender/) | a2, a8 | Item-item CF + popularity baseline + the exploration quota, on synthetic (seeded, Zipf-shaped) ratings |
| [`hybrid_search/`](./hybrid_search/) | a5, coding-11 | BM25 + a mock-vector ranker + RRF fusion + NDCG@10 eval — the hybrid-beats-single demonstration on a fixture corpus |
| [`rag_eval/`](./rag_eval/) | b2/b8 | A deterministic mock-RAG pipeline (retrieve → grounded-generate stub → faithfulness/groundedness checks) with a 20-question golden set |
| [`agent/`](./agent/) | c1, c2 | The agent loop: budgets outside the model, tool registry with the six-item contract, errors-as-data, +1-step recovery |
| [`server/`](./server/) | a1, x2 | The model-serving FastAPI app (fake model, real contract) + the load-test driver that produces the SLO table |
| [`drift_monitor/`](./drift_monitor/) | a7, x1 | PSI + KL drift detectors and the concept-drift degradation curve, seeded and measured |
| [`ab_testing/`](./ab_testing/) | a8, Q-ML-14 | sample-size math, the peeking-inflation simulation (20.75% vs 0.25% false winners at zero lift), novelty washout |
| [`semantic_cache/`](./semantic_cache/) | b4, Q-BR-6 | exact vs semantic cache with the false-serve trap demonstrated (tau cannot defend a cosine-1.0 intent flip) |
| [`idempotency/`](./idempotency/) | c7, Q-AG-17 | exactly-once effect accounting: none 238 vs memory 146 vs durable 100 effects under a crash-retry storm |
| [`circuit_breaker/`](./circuit_breaker/) | x2, Q-CC-12 | the three-state machine; measured: 20 user failures cut to 6 with 28 fast refusals |
| [`backpressure/`](./backpressure/) | x3, Q-BR-2 | drop-tail vs drop-oldest under a burst: same completions, whose-loss trade, halved survivor wait |
| [`embeddings/`](./embeddings/) | b3, b5 | collision-free surface embedding + cosine retrieval + OOV noise + chunk-size sweep (honest toy labels) |
| [`rate_limiter/`](./rate_limiter/) | 0.4, x2 | fixed/sliding-log/token-bucket/sliding-window measured on a window-edge burst (10 vs 5 edge admissions) |
| [`timeout_retry/`](./timeout_retry/) | x2, Q-CC-11 | backoff-without-jitter still synchronizes (40 vs 9 in the recovery slot); jitter trades tail latency |
| [`mcp_tools/`](./mcp_tools/) | c6b, Q-AG-4 | MCP-shaped protocol with the production obligations tested: version skew, bounded responses, injection refusal |
| [`context_engineering/`](./context_engineering/) | b0, x4, b6 | budget packing (naive/greedy/summary: cost-per-fact 185→90) + the U-shape lost-in-the-middle toy |
| [`tokenizer/`](./tokenizer/) | b9 | BPE subword tokenization from scratch: merges, encoding, the cost/token-budget primitive |
| [`rerank/`](./rerank/) | b9 | cross-encoder reranking from scratch on the hybrid_search fixtures: the measured lift |
| [`agent_reliability/`](./agent_reliability/) | c5, c7 | the failure-mode battery: loop detection, budget exhaustion, invalid tool responses |
| [`durable_agent/`](./durable_agent/) | c6 | checkpoint, crash, resume — the event-log replay with no duplicate sends |
| [`distkv/`](./distkv/) | d1, d2 | ring-sharded KV with quorum reads/writes and the R+W>N freshness math |
| [`cache_eviction/`](./cache_eviction/) | b4, Q-BR-6 | FIFO/LRU/LFU + admission-guard hit rates on three traces; scan breaks plain LRU (0.0075 vs guarded 0.0370) |
| [`leaky_bucket/`](./leaky_bucket/) | 0.4, x2 | traffic SHAPING vs admission: consumer burst 12→2 at the honest cost of 106/158 dropped |
| [`delivery_semantics/`](./delivery_semantics/) | d4, Q-BR-2 | at-least-once + dedupe = exactly-once EFFECT, counted: naive 117 effects vs idempotent 91; losses unfixable by consumers |
| [`dynamic_batching/`](./dynamic_batching/) | a4, B.1 | unbatched/static/dynamic: throughput +22%, dynamic keeps static's throughput at 1/4 the latency (window knob) |
| [`model_routing/`](./model_routing/) | x4, coding-12 | tiered routing: $480→$105.92 for −6.2 quality points; cascade==gating with visible difficulty (stated) |
| [`load_balancer/`](./load_balancer/) | 0.4, Q-BR-3 | heterogeneous cluster: round-robin 45-deep vs least-conn 3-deep (15×); rendezvous vs modulo on failure (13 vs 27 moved) |
| [`distributed_lock/`](./distributed_lock/) | d2, D.4 | TTL leases + fencing: split-brain double-writes 4 committed (unfenced) vs 2 blocked (fenced) — the token is the contract |
| [`leader_election/`](./leader_election/) | D.3, Q-BR-8 | runnable Raft: leader dies → void → split vote → up-to-date-log successor; stale candidates never win |
| [`quantization/`](./quantization/) | B.0, X.4, lab b1 | fp16/int8/int4 + clip-p99: bytes halve, cos 0.9987 but tau 0.663 — eval gates, not cosine |
| [`message_queue/`](./message_queue/) | Q-BR-2, b7/b8 | poison/retry/DLQ: no-DLQ never drains (213 redeliveries); DLQ-3 full recall 13/13, zero false positives |
| [`db_index/`](./db_index/) | Q-BR-1, a4 | real B-tree vs scan: point lookup 3 nodes vs 10,000 rows; 40% selectivity → advantage collapses to 2.5× |
| [`kv_cache/`](./kv_cache/) | B.0, B.2, X.4 | prefill/decode: no-cache reprocesses 710 tokens for 130 new; 2.1× work gap in a 3-turn chat |
| [`event_ordering/`](./event_ordering/) | D.4, Q-BR-2 | Lamport vs vector clocks: false-causal 150 = concurrent pairs (the theorem); vectors exact 0/0 |
| [`tracing/`](./tracing/) | X.2, Q-BR-7 | critical path re-routes after cache retrofit — the optimization "that did nothing" because the path moved |
| [`capacity_estimator/`](./capacity_estimator/) | every bank's step 4 | three shapes bind differently: chat QPS, RAG RAM (0.59 TB index), agents write-throughput |
| [`ann_vs_exact/`](./ann_vs_exact/) | B.2, Q-B4 | recall dial: nprobe 8 = 84% recall at half the scan — the knee; cells ≈ clusters on clustered data |

Each subdirectory has a `README.md` (how it maps to the lab chapters), the module(s), and a fixtures file if needed. The `SOLUTION.md` labs still teach the *reasoning*; these modules let you run, break, and test the systems for real.

## Run them

```bash
python -m venv .venv && source .venv/bin/activate   # once
pip install -r labs/requirements.txt               # pinned
python -m labs.code.recommender.run     # prints measured results + writes artifacts/json
python -m labs.code.hybrid_search.run
python -m labs.code.rag_eval.run
python -m labs.code.agent.run
python -m labs.code.server.run          # starts :8100; then run load_test in another shell
python -m pytest tests/ -q              # the full suite
```

All entry points are seed-fixed and finish in seconds on a laptop CPU. Outputs land in `docs/audit/artifacts/` (JSON) with the git SHA of the run when available.
