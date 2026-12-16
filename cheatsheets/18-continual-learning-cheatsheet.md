# 18 — Continual Learning (A.8 in one page)

## The three regimes

| Regime | What changes | Blast radius of a bad update | Examples |
|---|---|---|---|
| **Scheduled retrain** (batch) | full model, daily→quarterly | large but GATED by eval+shadow | churn, forecasts, most recommenders |
| **Online learning** (incremental) | weights, per-event | immediate + compounding: a bad gradient hits 100% traffic in minutes | CTR, ads, high-frequency fraud |
| **Online correction** (no weights) | thresholds, features, retrieval corpus, prompts | small + reversible | RAG refresh, bandits, trending |

## Why online learning is rare (the honest catalog)

1. **Feedback loops tighten** — the popularity spiral compounds within hours (A.2).
2. **No data editor** — bots/outages/schema bugs become gradients; filters must run inline under the serving budget.
3. **Catastrophic forgetting** — today's hot topic overwrites yesterday's competence.
4. **Debuggability inverts** — a batch model has a diff; an online model has a trajectory (the bug landed at 03:14 Tuesday).
5. **You rarely need the speed** — most "fast users!" claims are stale FEATURES, not stale weights.

## The decision framework (ask in order)

1. What actually drifts — inputs, labels, or the world?
2. Staleness cost per day, in money. If it's < the engineering+risk budget of online, batch wins on arithmetic.
3. Rollback story for a bad update? (Batch: promote the old registry version, minutes. Online: snapshot weights + detect from live metrics — if you can't say this crisply, you haven't earned regime 2.)
4. Who audits the training data? (Regulated domains: batch is explainable; online is pain.)

## The modern compromise (the default answer)

**Batch-retrain the model + online-update everything AROUND it:** retrieval corpus, features, thresholds, prompts, routing, caches. Most of the freshness at a fraction of the risk — everything fast-changing is inspectable config, not gradients. RAG is this compromise's masterpiece: frozen model, living knowledge.

## The one-liners

- "Regime choice is a blast-radius decision, not a sophistication contest."
- "My staleness cost is $__ per day; online learning's risk budget is bigger — so batch."
- "RAG = continual learning without learning: the knowledge updates, the weights don't."

Cross-links: A.7 (drift) · A.8 (the chapter) · B.6 (fine-tune vs RAG) · lab a7.
