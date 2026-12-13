# Case Study: A Multi-Tenant AI Platform

*The internal platform version: model gateway, eval service, tenant isolation, and chargeback (builds on mock 12 with the build details filled in).*

> **What this layer is:** original educational reference architectures — not claims about any real company's infrastructure. Publicly documented facts (when cited) are separated from proposed designs. Numbers marked **[illustrative]** are derived, not measured; derive your own from your constraints. The interview *walkthrough* of the same system lives in `interview-prep/mock-interviews/`; this page is the **build view**.

## 1. Requirements and assumptions

**Functional:** internal teams get: a model gateway (routing, caching, budgets), an eval service (golden sets, judges, gates), tenant admin (keys, quotas, dashboards), and chargeback reporting.
**Non-functional:** one team's spike never degrades another (noisy-neighbor caps); adding a model = config, not code; platform team < 6 engineers — leverage is the design constraint.
**Scale [illustrative]:** 15 product teams, 40 models behind the gateway, 300M requests/month, $400K/month inference [illustrative].

## 2. Traffic, latency, and cost budgets

The gateway must be boring: <20ms added p50, 99.99% availability (it's the shared dependency — its SLA is every team's floor). Per-tenant token-bucket + concurrency caps; the chargeback ledger aggregates per (team, model, day) — cost attribution is a first-class data flow, not a monthly spreadsheet.

## 3. Architecture

```mermaid
graph LR
    T1[Team A svc] --> GW[Gateway: auth, route, budget, cache]
    T2[Team B svc] --> GW
    T3[Team C svc] --> GW
    GW --> P1[Provider pool 1: frontier]
    GW --> P2[Provider pool 2: mid-tier]
    GW --> EVAL[Eval service: golden sets, gates]
    GW --> LEDGER[(Usage ledger: team, model, tokens, cost)]
    LEDGER --> CB[Chargeback dashboards]

```

Routing is config-as-data: model tier rules, fallback chains, budget classes — teams see and propose changes to the same config the gateway runs (the policy-as-data pattern, platform-size). The eval service is the gate: a team's golden set must pass before their prompt/model change rolls — CI for AI (Lab b2's harness, offered as a service).

## 4. APIs and data model

```
POST /v1/gateway/{team}/complete  {model_class, prompt, budget} -> completion
POST /v1/platform/eval/runs        {team, change_id} -> {gate: pass|fail, report}
GET  /v1/platform/cost/{team}?month=2026-11 -> {by_model, by_day, unit_econ}
```
Idempotency keys on every write path; 429s carry per-team retry hints — the platform's honest errors are the org's debugging surface.

Tenant registry (teams, keys, quota classes) + usage ledger (append-only, aggregated nightly) + eval store (golden sets per team, versioned). The ledger is billing-grade: it reconciles against provider invoices monthly — the finance team trusts it because discrepancies get root-caused, not rounded away.

## 5. Model/LLM lifecycle and evaluation

The platform's own eval: golden-set regression on every gateway release; synthetic multi-tenant load (one tenant at 10x traffic, assert others' p99 unmoved — the noisy-neighbor test, automated per release).

## 6. Failure handling

Provider down → fallback chain per team config; cache layer serves stale-allowed reads with staleness marks. The gateway itself degrades to last-known routing config — config drift between gateway and dashboard is a page-worthy anomaly.

## 7. Deployment and operations

Stateless gateway pods + config store (versioned, 2-phase deploy); eval runs on a small dedicated cluster (the 2-central-engineers leverage argument from Q-CC-12); everything emits the standard trace tags so teams see the platform in their own dashboards.

## 8. Engineering trade-offs (the honest list)

(1) **Build the platform vs let teams DIY:** platform when 3+ teams repeat the same work — the 15-team math is decisive; at 3 teams, a shared library wins. (2) **Central eval vs per-team:** central service, per-team sets — the tooling is shared, the truth stays local. (3) **Chargeback vs central budget:** chargeback — spend follows decisions, and decisions get reviewed when their cost is visible (X.4's culture, made financial).
