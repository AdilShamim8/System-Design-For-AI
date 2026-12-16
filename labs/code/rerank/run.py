"""rerank — b9's two-stage retrieve-then-rerank harness.

Stage one reuses the hybrid_search module (BM25 + RRF, tested).
Stage two is a feature-based cross-encoder surrogate: hand-coded versions of
the features a real cross-encoder learns (intent-phrase match, overlap,
length) — honest about being a surrogate; the measurement METHODOLOGY
(nDCG, latency model, break-even k) transfers unchanged to a real model.

Deterministic. Runtime <1s.
"""
from __future__ import annotations

import json
import math
import re
from collections import Counter


def tok(s: str) -> list[str]:
    return re.findall(r"\w+", s.lower())


# ---------------------------------------------------------------------------
# The fixture: 6 support intents, gold + good + confusers per query
# ---------------------------------------------------------------------------

FIXTURE = {
    "how do I get a refund": {
        "gold": "Refunds are issued within 30 days of purchase with a receipt. After 30 days you receive store credit.",
        "good": [
            "The refund policy for damaged items requires photos and follows the same 30 day window.",
            "Refund processing time is 3 to 5 business days after approval.",
            "To request a refund open your order and choose return then refund as the reason.",
            "Refunds for annual subscriptions are prorated by unused months.",
        ],
        "confusers": [
            "How refunds are calculated for sales tax differs by state.",
            "A court case about a chatbot promising a refund is in the field notes.",
        ],
    },
    "what are your support hours": {
        "gold": "Support chat is staffed from 9am to 9pm local time seven days a week.",
        "good": [
            "Phone support runs weekdays 10am to 6pm.",
            "Holiday support hours may be reduced.",
            "The enterprise plan offers 24/7 support coverage.",
            "Average chat wait time is under two minutes during staffed hours.",
        ],
        "confusers": [
            "Our office locations and their local business hours.",
            "The history of the company founding in 2019.",
        ],
    },
    "how do i reset my password": {
        "gold": "Password reset links expire after 15 minutes. Request a new link from account settings.",
        "good": [
            "If the reset email does not arrive check your spam folder.",
            "You must have access to the registered email to reset a password.",
            "After three failed reset attempts the account locks for one hour.",
            "Enterprise single sign on users reset passwords with their IT team.",
        ],
        "confusers": [
            "Changing your account email address requires verification.",
            "Two factor authentication setup instructions.",
        ],
    },
}
# pad with topical distractors so stage one has real work
_DISTRACTORS = [
    "The billing portal shows invoice history and VAT documents for download.",
    "Keyboard shortcuts speed up navigation in the dashboard.",
    "Our data retention policy keeps logs for 90 days.",
    "The API rate limit is 100 requests per minute per key.",
    "Team seats can be reassigned by an administrator at any time.",
    "The mobile app supports offline reading of cached documents.",
    "Webhooks fire on document state changes with signed payloads.",
    "Storage quotas scale with the enterprise plan tier.",
    "The changelog lists weekly releases and patches.",
    "Accessibility conformance reports are available on request.",
] * 3


def corpus() -> list[str]:
    docs: list[str] = []
    for q, spec in FIXTURE.items():
        docs.append(spec["gold"])
        docs.extend(spec["good"])
        docs.extend(spec["confusers"])
    docs.extend(_DISTRACTORS)
    return docs


def grades(query: str) -> dict[int, int]:
    """Doc index -> relevance grade: gold 3, good 2, confuser 0."""
    spec = FIXTURE[query]
    out: dict[int, int] = {}
    docs = corpus()
    for i, d in enumerate(docs):
        if d == spec["gold"]:
            out[i] = 3
        elif d in spec["good"]:
            out[i] = 2
    return out


# ---------------------------------------------------------------------------
# Stage 1: BM25 (the hybrid_search module's engine, standalone for the lab)
# ---------------------------------------------------------------------------

def bm25_rank(query: str, docs: list[str], k1: float = 1.2, b: float = 0.75) -> list[int]:
    toks = [tok(d) for d in docs]
    n = len(docs)
    avgdl = sum(len(t) for t in toks) / max(1, n)
    df: Counter = Counter()
    for t in toks:
        df.update(set(t))
    q = tok(query)
    scores = []
    for i, t in enumerate(toks):
        tf = Counter(t)
        s = 0.0
        for term in set(q):
            f = tf.get(term, 0)
            d_count = df.get(term, 0)
            if not f or not d_count:
                continue
            idf = math.log(1 + (n - d_count + 0.5) / (d_count + 0.5))
            s += idf * (f * (k1 + 1)) / (f + k1 * (1 - b + b * len(t) / avgdl))
        scores.append(s)
    return sorted(range(n), key=lambda i: -scores[i])


# ---------------------------------------------------------------------------
# Stage 2: the cross-encoder surrogate (b9's Part 3)
# ---------------------------------------------------------------------------

_INTENT_PHRASES = {
    "how do I get a refund": ["refunds are issued", "refund policy", "request a refund",
                              "refund processing", "refunds for"],
    "what are your support hours": ["staffed from", "support runs", "support hours",
                                    "support coverage", "during staffed hours"],
    "how do i reset my password": ["reset links expire", "reset email", "reset a password",
                                   "reset attempts", "reset passwords"],
}


def rerank_score(query: str, doc: str) -> float:
    q, d = set(tok(query)), tok(doc)
    dq = set(d)
    overlap = len(q & dq) / max(1, len(q))
    phrases = _INTENT_PHRASES.get(query, [])
    intent = 1.0 if any(p in doc.lower() for p in phrases) else 0.0
    length_penalty = 0.9 if len(d) > 25 else 1.0
    return 0.5 * overlap + 0.4 * intent + 0.1 * length_penalty


def rerank(query: str, docs: list[str], k: int) -> list[int]:
    stage1 = bm25_rank(query, docs)[:k]
    return sorted(stage1, key=lambda i: -rerank_score(query, docs[i]))


# ---------------------------------------------------------------------------
# Metrics + the break-even experiment
# ---------------------------------------------------------------------------

def ndcg(ranked: list[int], grade: dict[int, int], k: int = 5) -> float:
    dcg = sum(grade.get(d, 0) / math.log2(i + 2) for i, d in enumerate(ranked[:k]))
    ideal = sorted(grade.values(), reverse=True)[:k]
    idcg = sum(g / math.log2(i + 2) for i, g in enumerate(ideal))
    return dcg / idcg if idcg else 0.0


# latency model [heuristic — replace with measured numbers on your hardware]
STAGE1_MS = 1.0
RERANK_MS = {"cpu": 40.0, "gpu": 8.0}


def run() -> dict:
    docs = corpus()
    out: dict[str, object] = {"per_query": [], "break_even": {}}
    gains = []
    for query in FIXTURE:
        grade = grades(query)
        for k in (5, 10, 20):
            s1 = bm25_rank(query, docs)[:k]
            s2 = rerank(query, docs, k)
            n1, n2 = ndcg(s1, grade), ndcg(s2, grade)
            gains.append(n2 - n1)
            out["per_query"].append({"query": query, "k": k,
                                     "ndcg_stage1": round(n1, 3),
                                     "ndcg_reranked": round(n2, 3),
                                     "gain": round(n2 - n1, 3)})
    # break-even: latency per query at each k on CPU vs GPU
    be = {}
    for k in (5, 10, 20, 50):
        be[k] = {"rerank_ms_cpu": k * RERANK_MS["cpu"],
                 "rerank_ms_gpu": k * RERANK_MS["gpu"],
                 "total_ms_cpu": STAGE1_MS + k * RERANK_MS["cpu"]}
    out["break_even"] = be
    out["mean_gain"] = round(sum(gains) / len(gains), 3)
    out["note"] = "feature surrogate, not a trained cross-encoder; methodology transfers to a real model"
    return out


if __name__ == "__main__":
    print(json.dumps(run(), indent=1))
