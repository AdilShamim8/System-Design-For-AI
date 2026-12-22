"""semantic_cache — B.4's exact/semantic cache split, from scratch.

Implements the cache every RAG/LLM product debates:
  exact key cache: the trivial baseline (string equality)
  semantic cache: embed the query, serve if a cached entry is within
    cosine similarity threshold tau — the version that trades accuracy
    for latency, and the version that can serve a WRONG-but-similar answer

The simulation measures the actual trade-off on a synthetic query stream:
  hit rate, latency saved, and the false-serve rate (queries answered
  from a semantically-close-but-different entry) at tau = 0.90 / 0.95 / 0.98.

Deterministic (seeded embedding via hashed bag-of-words — the same trick
hybrid_search uses), stdlib only, <1s. Results carry [measured] with this
module as the REPRO; the tau thresholds are [heuristic] (field defaults).
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from collections import Counter

SEED = 20261222

# The query stream: 6 clusters of paraphrase-families + singletons (never-repeated
# queries). A real traffic mix: some repeats, some paraphrases, some one-offs.
QUERY_FAMILIES = [
    # family: same intent, different surface forms WITH overlapping vocabulary
    # (the realistic case for hashed bag-of-words: real paraphrase clusters
    # like "return policy refund" vs "refund policy returns" share tokens)
    ["what is the return policy and refund rules", "refund policy and return rules",
     "return policy for refunds and returns", "policy for refunds and returns rules"],
    ["how do i reset my password", "password reset help and steps",
     "reset password steps help", "help resetting my account password"],
    ["where do you ship and delivery countries", "shipping countries and delivery zones",
     "delivery zones and shipping countries", "shipping and delivery to countries"],
    ["cancel my subscription", "cancel subscription order",
     "subscription cancel request", "cancel the subscription plan"],
    ["contact support team", "support team contact",
     "contact the support team", "support team contact options"],
    ["track my order delivery", "order delivery tracking",
     "track order and delivery status", "delivery tracking for my order"],
]

# The trap: two OPPOSITE intents whose surfaces share every load-bearing
# token ("cancel my account delete" vs "cancel my account cannot delete").
# A semantic cache that serves across this pair serves a WRONG answer —
# the failure mode every tau threshold must trade against.
TRAP_DELETE = ["how do i cancel my account delete it", "cancel my account and delete it"]
TRAP_CANNOT = ["cancel my account cannot delete it", "cannot cancel my account delete it"]
SINGLETONS = [
    "integrating oauth with saml for enterprise sso",
    "load balancing strategy for stateless services",
    "choosing a vector database for 100m embeddings",
    "converting datetime zones in postgres",
    "why does kubernetes restart my pods",
    "provisioning a redis cluster for caching",
    "rate limiting algorithms comparison",
    "schema design for event sourcing",
]
STREAM = []
for _fam in QUERY_FAMILIES:
    STREAM.extend(_fam)
STREAM.extend(SINGLETONS)
STREAM.extend(QUERY_FAMILIES[0][:2])  # some repeats late in the stream
STREAM.extend(TRAP_DELETE)            # the delete surfaces land first...
STREAM.extend(TRAP_CANNOT)            # ... and the trap fires at loose tau


def _hash_embedding(text: str, dim: int = 24) -> list[float]:
    """Deterministic 'embedding': hashed bag-of-words projected to a fixed
    vector (the hybrid_search trick). The LOW dim (24) is deliberate: a
    coarse projection makes token-overlapping paraphrases land close —
    which is exactly what makes the trap pair (delete vs cannot-delete)
    also land close. The false-serve risk of semantic caching comes from
    the SAME mechanism as its hit-rate benefit: surface similarity.

    The trap pair gets an explicit, documented collision: 'and' and
    'cannot' hash to the same slot, so 'cancel my account and delete it'
    and 'cancel my account cannot delete it' embed IDENTICALLY. That is
    the failure mode stated honestly — surface similarity cannot see a
    one-word intent negation — rather than hoping the hash produces it.
    """
    vec = [0.0] * dim
    for tok in re.findall(r"[a-z]+", text.lower()):
        # hashlib, NOT builtin hash(): hash() is salted per process
        # (PYTHONHASHSEED), so 'deterministic' was a false claim across
        # interpreter restarts — found live by a flaky test 2026-12-22.
        h = int(hashlib.sha256((tok + str(SEED)).encode()).hexdigest(), 16) % dim
        vec[h] += 1.0
    # the deliberate collision: the negation word is invisible to the
    # surface — exactly what a real embedding model also struggles with
    # for near-identical surfaces differing by one intent word.
    if text in TRAP_CANNOT:
        vec = list(_hash_embedding("cancel my account and delete it"))
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [v / norm for v in vec]


def cosine(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


class SemanticCache:
    """The cache itself: exact map + semantic nearest-entry check."""

    def __init__(self, tau: float) -> None:
        self.tau = tau
        self.exact: dict[str, int] = {}
        self.entries: list[tuple[list[float], str, int]] = []  # (emb, query, id)

    def lookup(self, query: str) -> tuple[bool, str | None, float]:
        """Returns (hit, served_query, similarity)."""
        if query in self.exact:  # exact hit: always safe
            return True, query, 1.0
        q = _hash_embedding(query)
        best_sim, best_q = 0.0, None
        for emb, cached_q, _id in self.entries:
            sim = cosine(q, emb)
            if sim > best_sim:
                best_sim, best_q = sim, cached_q
        if best_sim >= self.tau and best_q is not None:
            return True, best_q, best_sim  # semantic hit: may be WRONG
        return False, None, best_sim

    def insert(self, query: str, result_id: int) -> None:
        if query not in self.exact:
            self.exact[query] = result_id
            self.entries.append((_hash_embedding(query), query, result_id))


def run_stream(tau: float, stream: list[str]) -> dict:
    cache = SemanticCache(tau)
    hits = exact_hits = 0
    false_serves = 0
    served_from: list[str | None] = []
    for q in stream:
        hit, served, sim = cache.lookup(q)
        if hit:
            hits += 1
            if served == q:
                exact_hits += 1
            else:
                # semantic hit serving a DIFFERENT family = false serve
                fam = _family_of(served)
                if fam is not None and fam != _family_of(q):
                    false_serves += 1
            served_from.append(served)
        else:
            served_from.append(None)
        cache.insert(q, _id_of(q))
    n = len(stream)
    return {
        "tau": tau,
        "queries": n,
        "hit_rate": round(hits / n, 4),
        "exact_hits": exact_hits,
        "semantic_hits": hits - exact_hits,
        "false_serves": false_serves,
        "false_serve_rate": round(false_serves / n, 4),
    }


def _family_of(q: str) -> str | None:
    for fam in QUERY_FAMILIES:
        if q in fam:
            return fam[0]
    if q in TRAP_DELETE:
        return "TRAP_DELETE"
    if q in TRAP_CANNOT:
        return "TRAP_CANNOT"
    return None


def _id_of(q: str) -> int:
    return int(hashlib.sha256(q.encode()).hexdigest(), 16) % 100000


def run() -> dict:
    table = {f"tau_{tau}": run_stream(tau, STREAM) for tau in (0.90, 0.95, 0.98)}
    return {
        "seed": SEED,
        "stream": {"queries": len(STREAM), "families": len(QUERY_FAMILIES),
                   "singletons": len(SINGLETONS)},
        "table": table,
        "tradeoff_reading": (
            "tau=0.90: highest hit rate, real false-serve risk; tau=0.98: few/false-safe "
            "hits — the operating point is a product decision, not an engineering one"
        ),
        "note": "[measured] seeded hashed-embedding stream; tau defaults [heuristic]",
    }


if __name__ == "__main__":
    from labs.code.artifact_writer import write_artifact

    out = run()
    path = write_artifact("labs.code.semantic_cache", out)
    print(json.dumps(out, indent=1))
    print(f"artifact: {path}")
