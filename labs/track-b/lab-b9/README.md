# Lab b9 — The Second Look: Cross-Encoder Reranking, Measured

| | |
|---|---|
| **Prerequisites** | Chapters B.5 (hybrid retrieval), B.3 (vector search) · Lab a5 (hybrid search) |
| **You will build** | A two-stage retrieve-then-rerank pipeline where you *measure* the nDCG gain, the latency cost, and the break-even point B.5 only estimated |
| **Est. time** | 2.5 hours |
| **Cost** | $0 (all offline: seeded corpus, feature-based scorers) |
| **Dataset** | The hybrid_search module's fixture corpus (built in); no download |

**The story.** B.5 told you the two-stage pattern: a cheap first stage (BM25 + vectors + RRF) casts a wide net; an expensive second stage (a cross-encoder) re-scores the top-k and fixes the order. The chapter's break-even estimate — "rerank pays when precision@top matters more than latency" — is the kind of claim this course refuses to leave as a sentence. In this lab you build both stages, measure nDCG@5 before and after, measure the latency you paid, and find *your own* break-even k. Then you know the answer for *your* corpus, not a textbook's.

## Part 1 — The fixture corpus with known relevance (45 min)

Reranking experiments die without ground truth. Build a 60-document corpus where relevance is *constructible*: 12 queries, each with 5 relevant documents (one gold, four good) and 50 distractors — and the distractors include the hard case: **topical neighbors that share vocabulary but miss the intent** (the "vocabulary-mismatch rescue" and the "intent confuser" in one fixture).

```python
QUERIES = {
    "how do I get a refund": {
        "gold":   "Refunds are issued within 30 days with a receipt; after 30 days you receive store credit.",
        "good":   ["The refund policy for damaged items ...", "Refund processing time is 3-5 business days ...", ...],
        "confusers": ["how refunds are calculated for taxes", "the refund that got reversed in court (a field note)"],
    },
    ...  # 11 more, one per support-intent
}
```

The relevance grades are the labels: gold = 3, good = 2, confusers = 0, random = 0. **This is the part of the lab that makes the measurement honest** — you built the truth, so you can grade any ranking.

## Part 2 — Stage one, the wide net (30 min)

Reuse `labs/code/hybrid_search` (BM25 + RRF, tested): retrieve the top-k for k ∈ {5, 10, 20, 50}. Record nDCG@5 for each k — the recall/precision shape of stage one alone. (Expected: bigger k helps recall, hurts nothing — and costs rerank time later. You'll see why in Part 4.)

```python
def ndcg(ranked: list[str], grades: dict[str, int], k: int = 5) -> float:
    import math
    dcg = sum(grades.get(d, 0) / math.log2(i + 2) for i, d in enumerate(ranked[:k]))
    ideal = sorted(grades.values(), reverse=True)[:k]
    idcg = sum(g / math.log2(i + 2) for i, g in enumerate(ideal))
    return dcg / idcg if idcg else 0.0
```

## Part 3 — Stage two, the second look (45 min)

A real cross-encoder (a transformer scoring `(query, doc)` jointly) is out of scope offline — so build a **feature-based surrogate** that captures *why* cross-encoders win: they see query and document **together**, so they can grade intent-fit, not just term overlap:

```python
def rerank_score(query: str, doc: str) -> float:
    q, d = set(tok(query)), set(tok(doc))
    overlap = len(q & d) / max(1, len(q))
    # the cross-encoder's unfair advantage, as a feature: phrase-level intent match
    intent_bonus = 1.0 if any(ph in doc.lower() for ph in INTENT_PHRASES[query]) else 0.0
    length_penalty = 0.9 if len(d.split()) > 120 else 1.0      # long docs pad their overlap
    return 0.5 * overlap + 0.4 * intent_bonus + 0.1 * length_penalty
```

(The surrogate's honesty note — label it in your write-up: a real cross-encoder learns these features from data; we hand-code them. The *measurement methodology* — nDCG before/after, latency, break-even — transfers unchanged to a real model. That's the lab's claim; the model swap is a drop-in.)

Rerank: `final = sorted(stage1[:k], key=lambda d: -rerank_score(query, d))`.

**The headline experiment:** for each k, record `nDCG@5(stage1)` vs `nDCG@5(reranked)`. Write the table. On the fixture you should see the pattern B.5 promised: reranking's gain shrinks as k grows past the point where the gold doc falls out of stage one entirely (recall ceiling) — **the reranker cannot fix what retrieval never fetched**. That sentence, with your numbers, is the interview answer.

## Part 4 — The break-even, measured three ways (45 min)

Now the cost side. Assign realistic per-doc costs `[heuristic — replace with your own measured numbers]`:

| Stage | Latency per doc | Latency per query (k docs) |
|---|---|---|
| BM25 + vector + RRF | ~1 ms (in-process) | ~1 ms + k×0.02 ms |
| Cross-encoder | ~8 ms (GPU) / ~40 ms (CPU) | k × that |

For k ∈ {5, 10, 20, 50}, compute total query latency and nDCG@5. Plot or table the frontier. **Find your break-even**: the k where an extra nDCG point costs more latency than your SLO allows. For a chat SLO of 800 ms `[illustrative]`, you'll find k=10–20 is the sweet spot on this fixture — and the number for *your* corpus is why you ran the lab instead of reciting the chapter.

**The money experiment (stretch):** replace the feature surrogate with a real cross-encoder (any small reranker model, CPU is fine) and re-measure. The methodology is identical; only the latency column changes. Log both tables — this is the "I measured it, twice, with different scorers" STAR story.

## Part 5 — The failure modes (30 min)

Three drills that produce numbers, not vibes:

1. **The reranker disagrees with truth:** hand your confusers a high `intent_bonus` (a buggy cross-encoder). Watch nDCG drop *below* stage one. Lesson: a bad reranker is worse than none — and it hides inside "we added a reranker, precision felt better."
2. **The recall ceiling:** delete the gold doc from stage one's index. No reranker recovers it. Record nDCG=0 for all k. Lesson: measure stage-one recall *before* buying a reranker.
3. **Latency tail at k=50:** with the CPU cost model, p50 might be fine and p99 terrible (50 × 40 ms = 2 s). Measure the tail, not the mean — 0.4's lesson, reranker edition.

## What you must be able to say afterward

1. "Two-stage retrieval: stage one recalls (k=__), stage two reorders. On my fixture, reranking moved nDCG@5 from __ to __ at k=__."
2. "The reranker's ceiling is stage-one recall — when the gold doc fell out at k=5, reranking gained nothing."
3. "My break-even is k=__ for an 800 ms SLO; beyond that, latency grows linearly and nDCG has already flattened."
4. "A buggy reranker is worse than none — I measured nDCG going *down* when the scorer rewarded confusers."

## Failure injection checklist

- [ ] stage-one nDCG@5 at k = 5/10/20/50 recorded
- [ ] reranked nDCG@5 at each k recorded
- [ ] recall-ceiling drill (gold missing → rerank gains 0)
- [ ] bad-reranker drill (nDCG below stage one)
- [ ] latency tail at k=50 measured

## System-design question

Your enterprise search serves 3,000 queries/hour with an 800 ms SLO. BM25+RRF retrieves k=50; the cross-encoder costs 12 ms/doc on your GPUs and you have two of them. Do you rerank all 50? All 20? Batch? Cache? Show the arithmetic that decides — including what happens at 3× traffic — and name the metric you'd alert on to know your choice is going wrong.

---

**SOLUTION:** this lab extends `labs/code/hybrid_search` (stage one is that module, unchanged); the reference rerank harness lives in `labs/code/rerank/run.py` with tests in `tests/test_rerank.py` — methodology identical to a production reranker eval.
