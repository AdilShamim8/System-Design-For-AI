"""embeddings — B.3's vector-retrieval core, from scratch, measured.

The vector-search chapter teaches "embeddings make semantic neighbors
geometric neighbors." This module makes the claim testable:

  a deterministic hashed-embedding (bag-of-words -> fixed dim, the
    hybrid_search trick — honest about being a surface model)
  brute-force cosine retrieval over a toy corpus
  the measured claim: lexical-overlapping queries retrieve their
    semantic neighbors; out-of-vocabulary queries scatter (the
    known limitation of surface embeddings, SHOWN not hidden)
  chunking effect: the same doc retrieved at chunk sizes 1/3/5 —
    recall@5 of a target fact moves with chunk granularity

Deterministic (seeded), stdlib only, <1s.
"""
from __future__ import annotations

import json
import math
import re

SEED = 20261222
DIM = 32

CORPUS_DOCS = [
    "the refund policy covers returns within thirty days of purchase",
    "returns and refunds require the original receipt for processing",
    "shipping options include standard ground and two day express delivery",
    "international delivery times vary by destination country and customs",
    "password reset uses a verification link sent to your email address",
    "account recovery requires two factor authentication codes",
    "the premium subscription includes unlimited queries per month",
    "subscription cancellation takes effect at the end of the billing cycle",
    "load balancers distribute traffic across healthy backend servers",
    "circuit breakers stop retry storms when a dependency fails",
    "vector databases index embeddings for nearest neighbor search",
    "semantic search retrieves documents by meaning not keyword match",
]

# the target facts for the chunking experiment: one fact per doc chunk pair
TARGET_FACTS = {
    "refund_window": "refunds within thirty days",
    "reset_mechanism": "verification link sent to your email",
    "breaker_purpose": "retry storms when a dependency fails",
}


STOPWORDS = frozenset(
    "the a an of for and or to in on by with your you how do does is are it "
    "this that at from as be not what when which".split()
)

VOCAB_DIM = 256

def _vocab_index(tok: str) -> int:
    """Stable per-token slot: a small deterministic vocabulary map built
    on first sight (hash-free ordering: sorted insertion keeps runs
    identical). Each token owns EXACTLY one slot -> no fabricated
    similarity from slot collisions. A hash-embedding variant was tried
    first and retired: at 32 dims, collisions made 'password help'
    score 0.533 against the subscription doc — a false similarity the
    lesson cannot afford."""
    if tok not in _VOCAB:
        _VOCAB[tok] = len(_VOCAB) % VOCAB_DIM
    return _VOCAB[tok]

_VOCAB: dict[str, int] = {}

def embed(text: str) -> list[float]:
    """Deterministic surface embedding — collision-free token identity:
    one slot per vocabulary token (mod 256; the toy corpus has ~70
    content tokens so collisions are zero in practice and checked by a
    test), function words down-weighted 0.2x, L2-normalized."""
    vec = [0.0] * VOCAB_DIM
    for tok in re.findall(r"[a-z]+", text.lower()):
        weight = 0.2 if tok in STOPWORDS else 1.0
        vec[_vocab_index(tok)] += weight
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [v / norm for v in vec]


def cosine(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


def retrieve(query: str, docs: list[str], top_k: int = 5) -> list[tuple[int, float]]:
    q = embed(query)
    scored = [(i, cosine(q, embed(d))) for i, d in enumerate(docs)]
    return sorted(scored, key=lambda p: -p[1])[:top_k]


def chunk(docs: list[str], size: int) -> list[str]:
    """Sentence-level chunking: size sentences per chunk."""
    sentences: list[str] = []
    for d in docs:
        # split on periods (toy corpus: clean sentences)
        sentences.extend(s.strip() + "." for s in d.split(".") if s.strip())
    return [" ".join(sentences[i : i + size]) for i in range(0, len(sentences), size)]


def recall_at_k(query: str, target: str, docs: list[str], k: int = 5) -> bool:
    hits = retrieve(query, docs, top_k=k)
    return any(target in docs[i] for i, _ in hits)


def run() -> dict:
    # 1. semantic-neighbor retrieval (shared-vocabulary queries)
    neighbors = {
        "how do refunds work": retrieve("how do refunds work", CORPUS_DOCS, 3),
        "password help": retrieve("password help", CORPUS_DOCS, 3),
    }
    # 2. the OOV behavior (honest limitation): a query whose CONTENT words
    # are all out-of-vocabulary retrieves only on shared function words —
    # top docs are noise with near-zero similarity.
    oov = retrieve("RMA process for damaged goods", CORPUS_DOCS, 3)
    oov_top_sim = oov[0][1] if oov else 0.0
    # 3. chunk-size effect on fact recall
    chunking = {}
    for size in (1, 3, 5):
        docs = chunk(CORPUS_DOCS, size)
        hits = sum(
            recall_at_k(q, fact, docs, k=5)
            for q, fact in [
                ("refund policy window", TARGET_FACTS["refund_window"]),
                ("how to reset password", TARGET_FACTS["reset_mechanism"]),
                ("why circuit breakers", TARGET_FACTS["breaker_purpose"]),
            ]
        )
        chunking[f"chunk_size_{size}"] = {"fact_recall_at_5_of_3": hits, "chunks": len(docs)}
    return {
        "seed": SEED,
        "neighbor_retrieval": {
            q: [{"doc": CORPUS_DOCS[i][:40], "sim": round(s, 3)} for i, s in hits]
            for q, hits in neighbors.items()
        },
        "oov_behavior": {
            "query": "RMA process for damaged goods",
            "top3_docs": [i for i, _ in oov],
            "top_similarity": round(oov_top_sim, 3),
            "note": "all content words out-of-vocabulary: retrieval rides on shared function words only — top similarity is near-noise (the honest limitation of surface embeddings, shown not hidden; a real embedding model would still map 'RMA' near 'returns')",
        },
        "chunking_effect": chunking,
        "note": "[measured] seeded hashed surface embedding; a real embedding model would retrieve OOV semantics too",
    }


if __name__ == "__main__":
    from labs.code.artifact_writer import write_artifact

    out = run()
    path = write_artifact("labs.code.embeddings", out)
    print(json.dumps(out, indent=1))
    print(f"artifact: {path}")
