# Case Study: A ChatGPT-Style Assistant

*An end-to-end conversational assistant — the reference design for 'chatbot with memory, tools, and a streaming UI.'*

> **What this layer is:** original educational reference architectures — not claims about any real company's infrastructure. Publicly documented facts (when cited) are separated from proposed designs. Numbers marked **[illustrative]** are derived, not measured; derive your own from your constraints. The interview *walkthrough* of the same system lives in `interview-prep/mock-interviews/`; this page is the **build view**.

## 1. Requirements and assumptions

**Functional:** multi-turn chat with streaming; optional tool use (web search, code execution); conversation history; model-tier routing (small for casual chat, frontier for hard asks); usage metering.
**Non-functional:** p95 first-token < 1.5s on stable networks [heuristic — the industry SLO band]; 99.9% availability; per-user rate and token budgets; conversations deletable on request (GDPR).
**Scale assumptions [illustrative]:** 50K concurrent sessions, ~2 messages/min active, mean prompt ~800 tokens, mean generation ~350 tokens.

## 2. Traffic, latency, and cost budgets

At 50K concurrent × 1 msg/30s ≈ 1.7K req/s peak. Frontier blended at $15/M tokens, mean 1,150 in+out: ≈ $0.017/msg → ≈ $2.5K/day frontier-only; routing 70% down-tier at $3/M cuts the blended bill ~4x (Lab b6's measured 70% at parity). Latency budget: gateway 50ms + retrieval 150ms + TTFT 400-900ms + stream 30ms/chunk.

## 3. Architecture

```mermaid
graph LR
    U[User] --> GW[Gateway: auth, budgets, cache]
    GW --> RT{Router: tier by intent}
    RT -->|simple| M1[Small model]
    RT -->|hard| M2[Frontier model]
    GW --> CTX[Context service: history, memory]
    M2 --> TOOLS[Tool runtime: search, code]
    M2 --> STREAM[Stream out via SSE]
    GW --> LOG[(Traces + usage metering)]

```

The **context service** owns history assembly (truncation, summarization, the memory tiers from Chapter C.4); models stay stateless. The router classifies on the first user turn (cheap classifier) and re-routes mid-conversation on refusal/complexity signals. Tools return summaries with pagination refs — the contract's item 6.

## 4. APIs and data model

```
POST /v1/chat            {messages[], tools?, stream:true} -> SSE
   200 text/event-stream   data: {delta}|{tool_call}|{done,usage}
POST /v1/chat/{id}/title  {} -> {title}          # lazy, small model
DELETE /v1/chat/{id}      -> 204                 # GDPR cascade
GET  /v1/usage            -> {tokens_in, tokens_out, cost_month}
```
Errors follow the honesty rule: 429 carries `retry_after` + remaining quota; mid-stream failures emit `{error}` as a final SSE event, never a silent cut.

Conversations table (id, user_id, title, created, deleted_at nullable) + messages table (conv_id, role, content, tokens, model_version) — append-only rows; the deletion writes `deleted_at` and a nightly job purges blobs. Usage ledger: (user_id, day, tier, tokens_in, tokens_out) — the billing-grade aggregate, precomputed for the metering endpoint.

## 5. Model/LLM lifecycle and evaluation

Model versions pin per release (Chapter X.2): shadow new versions on 1% of traffic for a week, gate on the golden set (faithfulness + refusal correctness + latency), then ramp 1→10→100%. Prompts are versioned artifacts in the repo, not strings in code — the prompt-diff shows up in review. The eval set grows from production traces monthly (sampled, consented, deduped).

## 6. Failure handling

Degradation ladder: frontier throttled → route everything down-tier with a UI notice (capability drops before availability does) → retrieval down → cached popular answers → static maintenance page (last resort). A wedged model provider trips the circuit breaker per provider-model and traffic shifts to the fallback tier (Lab x3's pattern, applied to providers).

## 7. Deployment and operations

Containerized stateless services; models behind an inference gateway (one pool per tier class); Postgres for conversations, Redis for hot session cache, object storage for large tool outputs. Autoscale on queue depth, not CPU (queue depth is the leading indicator — Lab x3's lesson). Deploy: blue/green the gateway; the model pool drains old connections.

## 8. Engineering trade-offs (the honest list)

(1) **Frontier-everything vs routing:** routing saves 4x but adds a classifier that's wrong sometimes — accept ~2% mis-routes, they cost quality pennies, not dollars. (2) **Server-side history vs client-resent context:** server-side enables caching + abuse control, costs a hot-path dependency — the right trade at this scale. (3) **Postgres for messages vs a wide-column store:** at 50K concurrent, Postgres with good indexes holds; the migration to Scylla/Cassandra is a scale-later problem — don't pay it early.
