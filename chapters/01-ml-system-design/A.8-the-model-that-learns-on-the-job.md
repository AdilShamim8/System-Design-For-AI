---
chapter_id: "A.8"
title: "The Model That Learns on the Job: Continual Learning and Its Limits"
topic: "Retrain, refresh online, or freeze — deciding how your model adapts to a moving world"
track: ml
bloom_stage: ["understand", "apply", "analyze", "evaluate"]
est_read_minutes: 18
prerequisites: ["A.7"]
teaching_goal: "Separate the three adaptation regimes (scheduled retraining, online updates, human-in-the-loop correction), state when each is justified, and explain why online learning is powerful, dangerous, and mostly avoidable for modern ML systems."
primary_diagram: "diagrams/08-eval-loop.md"
status: stable
last_updated: 2026-12-16
---

# A.8 — The Model That Learns on the Job: Continual Learning and Its Limits

[A.7](A.7-the-model-that-rotted.md) ended with the retraining loop: monitor drift, retrain on fresh data, shadow-test, promote. That loop is *batch* continual learning — the default answer in production ML, and the right one for most systems. This chapter covers what the loop does *not*: the regimes where the model adapts **between retrainings** — and the honest reasons most teams shouldn't.

*(Concept lineage: continual learning and test-in-production are ch. 9 of* Designing Machine Learning Systems *(Huyen). The decision framework and failure catalog below are ours.)*

## The three regimes, precisely

| Regime | What changes, how often | Examples | Blast radius of a bad update |
|---|---|---|---|
| **Scheduled retraining** (batch) | Full model, daily→quarterly | churn scoring, demand forecasts, most recommenders | large, but gated by offline eval + shadow |
| **Online learning** (incremental) | Model *weights*, per-batch or per-event | CTR ranking at web scale, fraud, ad bidding, some recommenders | **immediate and compounding** — a bad gradient ships to 100% traffic in minutes |
| **Online correction** (no weight updates) | Heuristics, thresholds, feature recency, retrieval corpus | RAG index refresh, threshold re-fitting, bandit exploration | small and reversible |

The table's last column is the real decision variable. Scheduled retraining is *safe* because a human-shaped gate (offline eval, shadow traffic, promote) sits between a bad model and users. Online learning removes that gate — the model *is* the gate — and everything that made the gate annoying (latency, effort) becomes the thing you now have to rebuild, badly, inside the learning system itself.

## Why online learning is rare (the honest catalog)

**Feedback-loop speed cuts both ways.** [A.2](A.2-the-recommender-echo-chamber.md)'s popularity spiral tightens when the model updates per-impression: the model amplifies what it just showed, users click what was shown, the loop compounds *within hours*. Batch retraining is a natural circuit breaker — the loop still turns, but at human-observable speed.

**Data quality has no editor.** Online updates consume *whatever arrives*: bots, outages, a stuck client double-clicking, an upstream schema change quietly emitting zeros. In batch retraining, the training-data suite (lab a3's leakage checks) filters this; online, a poisoned hour of traffic is a poisoned model. You must build the filters *inline*, under the same latency budget as serving.

**Catastrophic forgetting is real and unsolved in general.** Sequential gradient updates on a narrow distribution (today's hot topic) overwrite yesterday's competence. Research mitigations exist (replay buffers, regularization toward old weights — see our registry); none are free, and none restore the simplicity of "retrain on the union of data."

**Debuggability inverts.** A batch-retrained model has a diff: data, code, hyperparameters, eval — compare vN to vN+1. An online model has a *trajectory*: the bug might be a gradient that landed at 03:14 Tuesday, visible only if you logged every update. Incident response (X.3) becomes archaeology by default.

**You rarely need the speed.** The genuine requirement for online learning is *sub-retraining-cycle drift that matters financially* — ad CTR (each hour of staleness is revenue), high-frequency fraud. Most "our users change fast!" claims are actually retrieval-freshness or feature-freshness problems (the model is fine; its *inputs* are stale — fix the pipeline, not the weights).

## The decision framework (the interview answer)

Before choosing a regime, answer in order:

1. **What actually drifts?** Run A.7's diagnosis. Input distributions (fix: refresh features/retrieval — regime 3), label relationships (regime 1 or 2), or the *world* (a pandemic, a new product line — no learning regime fixes a distribution that jumped; you need humans).
2. **What's the cost of staleness per day?** Multiply the drift rate by the metric value. If staleness costs less than the engineering + risk budget of online learning (which is *large* — see the catalog), batch retraining wins on arithmetic, not ideology.
3. **What's the rollback story for a bad update?** Regime 1: promote the previous registry version — minutes. Regime 2: you must snapshot weights on a schedule and detect degradation from *live* metrics alone, which means your monitoring SLOs are now your safety system. If you can't answer this question crisply, you haven't earned regime 2.
4. **Who audits the learning?** Regulated domains (credit, health) often require explainable *training data provenance* per decision — trivially satisfiable by batch, painful online.

**The modern compromise that keeps winning:** batch-retrain the model (regime 1) + online-update everything *around* it (regime 3): retrieval corpus, trending features, exploration quotas, thresholds, and — in the GenAI stack — [B.6](../02-genai-system-design/B.6-the-fine-tuning-fork-in-the-road.md)'s prompt/cache/routing configs. You get most of the freshness at a fraction of the risk, because everything that changes fast is *inspectable and reversible by configuration*, not by gradient.

## Where this lands in the AI stack

- **RAG is regime 3's masterpiece.** The "model" (generator) is frozen; the *knowledge* updates continuously through the retrieval corpus. This is precisely why RAG beat fine-tuning for freshness in lab b6's numbers — it's continual learning without learning.
- **Recommenders straddle regimes.** Candidate generation: batch (regime 1). Lightweight re-ranking of a small slate: sometimes online (regime 2, at big-tech scale, with the full risk catalog paid). Your course default: batch + a bandit on the final slate (regime 3).
- **Fraud/ad systems are the honest regime-2 residents** — they accept the risk catalog because minutes of staleness cost more than the engineering. They also run [A.7](A.7-the-model-that-rotted.md)'s drift monitors as *update gates*: if live metrics sag, freeze the learner, page a human. The learner is never unattended.
- **Agents** learn almost nothing online today — their adaptation lives in memory (C.4), tools, and prompts. When someone proposes online weight updates for an agent, the catalog above is your review checklist.

## The five questions this chapter should have planted

1. Which regime is each of my models in — and was that chosen deliberately or by default?
2. What is my staleness cost per day, and can I say the number out loud?
3. If today's update is bad, how fast do I know, and what exactly do I revert?
4. Which of my "model drift" complaints are actually input/retrieval staleness wearing a costume?
5. Who is watching the learner when it updates itself — and what gates exist between a bad gradient and my users?

---

**DO** — lab a7's drift dashboard plus [labs/code/recommender](../../labs/code/recommender/run.py)'s feedback-loop test give you the measurement vocabulary; the A.8 exercise (below) is a written regime decision for three real systems.

**PERFORM** — the round-6 bank additions (Q-ML-15, Q-ML-16) grade regime choices for a fraud system, a RAG assistant, and a trending-products ranker — including "defend why *not* online."

**REVIEW** — flashcards [ML decks](../../interview-prep/flashcards/); cheatsheet 18 compresses the decision framework.
