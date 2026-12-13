# Case Study: A Deep-Research Agent

*Multi-minute research episodes: plan → search → read → synthesize, with citations and a visible plan (builds on mock 11's reasoning, adds the platform).*

> **What this layer is:** original educational reference architectures — not claims about any real company's infrastructure. Publicly documented facts (when cited) are separated from proposed designs. Numbers marked **[illustrative]** are derived, not measured; derive your own from your constraints. The interview *walkthrough* of the same system lives in `interview-prep/mock-interviews/`; this page is the **build view**.

## 1. Requirements and assumptions

**Functional:** take an open question → produce a cited report: plan, sub-questions, sources with quotes, synthesis, confidence notes, dead ends. Budget: 5-20 minutes, $1-5/episode [illustrative].
**Non-functional:** every claim cites a source span; no two episodes on one question diverge wildly (temperature + planning discipline); progress streaming to the user.
**Scale [illustrative]:** 10K research requests/day at launch.

## 2. Traffic, latency, and cost budgets

An episode = 30-100 model calls (plan, per-source extraction, synthesis drafts). The context per call stays small by *externalizing state*: a working set of source digests in the episode store, not the whole conversation — the anti-pattern (re-sending everything) makes episodes impossible at this depth (c1's budget math, applied to research).

## 3. Architecture

```mermaid
graph LR
    Q[Question] --> PL[Plan: sub-questions, source strategy]
    PL --> SR[Search rounds: query gen -> fetch -> extract digests]
    SR --> GAP{Coverage check vs plan}
    GAP -->|missing| SR
    GAP -->|enough| SYN[Synthesis: outline, drafts, citations]
    SYN --> REPORT[Cited report + confidence notes]
    SR --> ES[(Episode store: digests, quotes, versions)]

```

The plan is a first-class artifact the user sees and can edit mid-run — research is a conversation about *what to investigate*, not a black box that returns PDFs. The gap-check step is the loop's exit: coverage against the plan, not a step budget (though the step budget still backstops it).

## 4. APIs and data model

```
POST /v1/research  {question, depth: quick|standard|deep} -> {episode_id}
GET  /v1/research/{id}  -> {plan, progress, partial_report, sources[], cost}
POST /v1/research/{id}/steer  {note}  # mid-episode user guidance
```
Source digests keep (url, fetched_at, content_hash, extraction, quotes[]) — citations point at *spans*, so the report is auditable line by line (the enterprise-RAG lesson: citation is a data model, not a sentence suffix).

Episode store + a fetch cache keyed by content hash (60-80% of sources repeat across related questions — the dedupe lesson, now saving money). A robots/respectful-fetch layer: per-domain rate limits, cache-first.

## 5. Model/LLM lifecycle and evaluation

Eval: a human-graded rubric on 30 standing questions (factuality, citation validity, coverage, dead-end honesty) re-run per model change; automated checks run continuously: every claim's citation must resolve to a fetched span (mechanical), faithfulness judge on samples (b8's two-tier).

## 6. Failure handling

A source is gone at cite time → the report marks it 'unavailable at publication' — never silently drops. Fetch storms against one domain → the rate limiter delays, the planner re-routes. Budget breach → synthesize from what exists, honestly labeled partial.

## 7. Deployment and operations

Stateless workers + episode store; sources fetched via the caching layer; long episodes survive worker restarts (the durable-execution pattern — Q-AG-13). Cost dashboards per episode so users see the money (the X.4 habit).

## 8. Engineering trade-offs (the honest list)

(1) **One long-context mega-call vs many small calls:** small calls with external state — cheaper, debuggable, and each extraction is gradeable; mega-calls hide failures in attention. (2) **Full autonomy vs visible plan:** visible plan — deep research's customers pay for *defensible* answers, and defensibility is a UI feature as much as an algorithm. (3) **Cite-everything vs cite-key-claims:** every claim; the 80/20 citation habit is how hallucinations survive audits.
