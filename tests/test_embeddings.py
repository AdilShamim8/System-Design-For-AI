"""Tests for labs/code/embeddings — B.3's vector-retrieval core.

Verifies the actual behavior:
  * collision-free vocabulary (content tokens own unique slots)
  * semantic neighbors retrieve: refund query -> refund doc; password
    query -> password doc
  * OOV content retrieves on function words only: near-zero similarity
  * chunk-size sweep runs and reports per-size fact recall
  * deterministic double-run
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "labs", "code"))

from embeddings.run import (  # noqa: E402
    CORPUS_DOCS,
    _VOCAB,
    chunk,
    embed,
    retrieve,
    run,
)


def test_vocab_collision_free_for_content_tokens():
    """Every content (non-stopword) token in the corpus owns a unique slot."""
    content = {t for d in CORPUS_DOCS for t in d.lower().split() if len(t) > 3}
    slots = [_VOCAB.get(t) for t in content]
    slots = [s for s in slots if s is not None]
    assert len(slots) == len(set(slots)), "content tokens must not share slots"


def test_refund_query_retrieves_refund_doc():
    hits = retrieve("how do refunds work", CORPUS_DOCS, 1)
    assert hits[0][0] in (0, 1), hits  # the two refund docs


def test_password_query_retrieves_password_doc():
    hits = retrieve("password help", CORPUS_DOCS, 1)
    assert hits[0][0] == 4, hits  # the password-reset doc


def test_shipping_query_retrieves_shipping_doc():
    hits = retrieve("delivery options", CORPUS_DOCS, 1)
    assert hits[0][0] in (2, 3), hits  # the two delivery docs


def test_oov_content_is_near_noise():
    hits = retrieve("RMA process for damaged goods", CORPUS_DOCS, 1)
    sim = hits[0][1]
    assert sim < 0.1, f"OOV query should not score real signal, got {sim}"


def test_embedded_vectors_unit_norm():
    for d in CORPUS_DOCS:
        v = embed(d)
        import math

        assert abs(math.sqrt(sum(x * x for x in v)) - 1.0) < 1e-9


def test_chunk_sizes_produce_different_chunk_counts():
    c1, c3, c5 = chunk(CORPUS_DOCS, 1), chunk(CORPUS_DOCS, 3), chunk(CORPUS_DOCS, 5)
    assert len(c1) > len(c3) > len(c5)
    assert all(len(c) > 0 for c in (c1, c3, c5))


def test_run_reports_chunking_and_oov():
    out = run()
    assert set(out["chunking_effect"]) == {"chunk_size_1", "chunk_size_3", "chunk_size_5"}
    assert "limitation" in out["oov_behavior"]["note"]
    assert "[measured]" in out["note"]


def test_deterministic():
    assert run() == run()
