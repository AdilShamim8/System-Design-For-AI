# Case Study: An LLM Inference Platform

*Serving your own models: batching, quantization tiers, continuous batching, and the GPU economics (builds on x2 + cheatsheet 15).*

> **What this layer is:** original educational reference architectures — not claims about any real company's infrastructure. Publicly documented facts (when cited) are separated from proposed designs. Numbers marked **[illustrative]** are derived, not measured; derive your own from your constraints. The interview *walkthrough* of the same system lives in `interview-prep/mock-interviews/`; this page is the **build view**.

## 1. Requirements and assumptions

**Functional:** serve N in-house + open models behind an OpenAI-compatible API; continuous batching; FP16 + INT8 + INT4 tiers; autoscaling on queue depth.
**Non-functional:** TTFT p95 <400ms for small models, <1.2s for large [heuristic bands]; tokens/sec per GPU tracked as the unit-econ metric; cold pools restash in <60s.
**Scale [illustrative]:** 8 model families, 40 GPUs (A100-class equivalents), 500M tokens/day.

## 2. Traffic, latency, and cost budgets

The unit economics row: tokens/sec/GPU is THE metric (drives both cost/token and capacity math). INT8 doubles throughput vs FP16 at ~equal measured quality on the eval gate (cheatsheet 15's ladder); INT4 puts 7B-class on CPU-capable tiers for the routing tail (b6's traffic). Batching window: 5-20ms — the latency/throughput dial, tuned per tier.

## 3. Architecture

```mermaid
graph LR
    C[Clients] --> LB[LB per model class]
    LB --> GW[Auth + quota + shed]
    GW --> SCHED[Scheduler: continuous batching, queue-depth aware]
    SCHED --> G1[GPU pool FP16: large models]
    SCHED --> G2[GPU pool INT8: default]
    SCHED --> G3[INT4/CPU: routing tail]
    SCHED --> MET[(Tokens/sec/GPU, queue, TTFT)]

```

Continuous batching is the whole throughput story (static batching idles GPUs on stragglers); the scheduler admits requests into in-flight batches whenever KV-cache headroom allows — queue depth, not request rate, drives autoscaling (x3's leading indicator, at GPU scale).

## 4. APIs and data model

OpenAI-compatible: `/v1/completions`, `/v1/chat/completions`, streaming SSE — compatibility IS the feature (every existing client and eval tool works day one). Internal admin: model registry (weights, quant tier, eval-gate status), pool config, per-team budgets.

Model registry (weights + version + quant artifacts with their own eval-gate records); KV-cache sizing per model drives batch headroom math — it's a capacity-planning input, not an implementation detail. Metrics store: tokens/sec/GPU by tier, TTFT by tier, queue depth, preemption counts.

## 5. Model/LLM lifecycle and evaluation

Per-model golden sets gate every new quant tier AND every serving-stack change (batching window, cache policy) — the eval gate is the only referee between 'we improved throughput' and 'we broke quality' (the two can be true simultaneously; only the eval catches it).

## 6. Failure handling

Queue over threshold → shed to the routing-tier pool (smaller model, honest notice) before dropping. GPU wedged (ECC, thermal) → pool auto-drains, alert carries the drain time. Cold pool dry → on-demand cloud burst with the cost-cap config (FinOps guardrail, not a surprise bill).

## 7. Deployment and operations

Pools per tier; images pre-pulled; weights in a warm object-store cache (cold start = download + load, the <60s target). Nightly capacity replay: yesterday's traffic against tonight's config (coding-12's simulator, productionized) prices changes before they ship.

## 8. Engineering trade-offs (the honest list)

(1) **Own the platform vs API-only:** own when volume × price exceeds the ops cost (the fine-tune payback math from Mock 10, for serving); API-first under it. (2) **INT8 everywhere vs per-model tiers:** per-model — the eval gate decides per model, some models' quality genuinely breaks. (3) **Latency-first vs throughput-first pools:** both, routed by use case — chat pools (TTFT-biased) and batch pools (throughput-biased) with different batching windows; one pool compromises both.
