# Case Study: A Coding Agent

*A PR-writing coding agent: sandboxed execution, scoped credentials, and the human as merge gate (builds on cap3 + the sandboxing deep-dive).*

> **What this layer is:** original educational reference architectures — not claims about any real company's infrastructure. Publicly documented facts (when cited) are separated from proposed designs. Numbers marked **[illustrative]** are derived, not measured; derive your own from your constraints. The interview *walkthrough* of the same system lives in `interview-prep/mock-interviews/`; this page is the **build view**.

## 1. Requirements and assumptions

**Functional:** take a GitHub issue → find relevant code → propose a branch with tests passing → open a draft PR with a plan and diff summary. Respond to review comments on its own PRs.
**Non-functional:** the agent never holds merge rights; every run is container-isolated; secrets never enter the model context; cost per episode budgeted (~$0.50 [illustrative]).
**Scale [illustrative]:** 2K engineers' org, ~300 issues/week triaged to the agent, ~40% produce mergeable PRs (human-judged).

## 2. Traffic, latency, and cost budgets

Context: repo map + retrieved files (hybrid over the codebase) ≈ 20-60K tokens/episode; execution adds tool outputs — the context-truncation budget from c1 applies or the episode bill triples. Sandbox: fresh container per run, 10-min wall clock, egress allowlist (package registry yes, arbitrary webhooks no).

## 3. Architecture

```mermaid
graph LR
    I[Issue] --> PLAN[Plan: retrieve, read, break down]
    PLAN --> LOOP[Act: edit + run tests in sandbox]
    LOOP -->|fail| LOOP
    LOOP -->|green| PR[Draft PR: plan, diff summary, test evidence]
    PR --> H[Human review: the ONLY merge path]
    H -->|comments| LOOP
    H -->|merge| DONE

```

The loop is bounded: max 15 steps, per-tool timeouts, and a 'tests must pass twice' rule (flaky-pass ≠ pass). The agent writes its plan BEFORE editing — plan-in-PR is both a review aid and the trajectory's structured form (x3's trace discipline, in product).

## 4. APIs and data model

```
POST /v1/agent/episodes       {issue_url} -> {episode_id}
GET  /v1/agent/episodes/{id}   -> {status, steps[], cost, sandbox_metrics}
POST /v1/agent/episodes/{id}/comment {text} -> {queued_action}
```
Episode records keep: every step (tool, input digest, output digest), the model version, the container image hash — 'why did the AI write this' is answerable forever.

Episode store (steps + digests) + sandbox logs; credentials are *injected into the container at runtime* and never serialized — the token scope is one repo, one branch, 12h TTL; the diff cache (hash → past episode) prevents paying twice for the same exploration.

## 5. Model/LLM lifecycle and evaluation

Eval = the trajectory suite (c5): N benchmark issues, pass@merge-quality graded by humans on a rubric; regression-gated on every model or prompt change. The suite includes adversarial repos (tests that pass for wrong reasons) — the agent's immune system.

## 6. Failure handling

Sandbox escape attempts and egress hits are logged and alerted (they're rare, but 'rare' must be measured, not assumed). Model wedged → episode dies at wall clock, partial diff saved, issue re-triaged. A run that edits lockfiles or adds egress rules auto-flags for review — the anomaly checks the agent can't talk its way past.

## 7. Deployment and operations

Pool of pre-warmed containers; per-repo caches of the dependency install; episodes isolated per run. Rollback = close the PR + revert the branch — the agent's blast radius ends at draft-PR by construction.

## 8. Engineering trade-offs (the honest list)

(1) **Autonomous merge (with tests green) vs human gate:** human gate, always at v1 — the trust ladder (shadow → draft PR → suggested-merge) is earned per team, not granted platform-wide. (2) **Monorepo-wide context vs retrieval:** retrieval; whole-repo context bills 100x and dilutes attention — the same 70-80%-irrelevant lesson. (3) **Fine-tuned edit model vs prompted frontier:** prompted first; fine-tune only when the eval suite shows a stable, specific gap (Mock 10's ladder).
