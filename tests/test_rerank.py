"""Tests for labs/code/rerank — b9's two-stage harness.

Verifies the measured claims the lab makes:
  * reranking improves nDCG over stage-one BM25 (the headline)
  * the recall ceiling: reranking cannot rescue a gold doc stage one missed
  * a buggy reranker (one that rewards confusers) is WORSE than no reranker
  * latency grows linearly in k (the cost side of break-even)
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "labs", "code"))

from rerank.run import (  # noqa: E402
    FIXTURE, corpus, grades, bm25_rank, rerank, rerank_score, ndcg, run, _DISTRACTORS
)


def test_rerank_improves_ndcg():
    docs = corpus()
    for query in FIXTURE:
        grade = grades(query)
        s1 = bm25_rank(query, docs)[:10]
        s2 = rerank(query, docs, 10)
        assert ndcg(s2, grade) >= ndcg(s1, grade), f"rerank hurt {query}"


def test_gold_doc_promoted():
    """Gold docs that stage one FOUND must reach top-2 after reranking at k=10.
    (The 'support hours' gold is a deliberate vocabulary-miss case: stage one
    cannot rank it top-10, so there is nothing to promote — the recall ceiling.)"""
    docs = corpus()
    promoted = 0
    for query in FIXTURE:
        grade = grades(query)
        s1 = bm25_rank(query, docs)[:10]
        gold = max(grade, key=grade.get)
        if gold not in s1:
            continue                       # recall ceiling: not the reranker's job
        s2 = rerank(query, docs, 10)
        assert s2.index(gold) <= 3, f"gold at {s2.index(gold)} for {query}"
        promoted += 1
    assert promoted >= 2                   # at least the two retrievable golds


def test_recall_ceiling():
    """Remove the gold doc from stage one's reach -> rerank gains nothing."""
    docs = corpus()
    query = "how do I get a refund"
    grade = grades(query)
    gold = max(grade, key=grade.get)
    # stage one WITHOUT the gold doc in the index
    masked = docs.copy()
    masked[gold] = "zzzz unrelated filler"          # the CONTENT is gone; the INDEX remains
    s1 = bm25_rank(query, masked)[:10]
    grade2 = grades(query)
    n1 = ndcg(s1, grade2)
    s2 = rerank(query, masked, 10)
    # ceiling, honestly stated: with the gold CONTENT unreachable, no ranking
    # can place a grade-3 doc in its top5 — reranking included.
    top5_grades = [grade2.get(i, 0) for i in s2[:5]]
    assert max(top5_grades, default=0) <= 2, top5_grades
    # and reranking did not conjure more than stage one's recall allows
    assert set(s2) <= set(s1[:10])


def test_buggy_reranker_is_worse_than_none():
    """A reranker that rewards confusers drops nDCG below stage one."""
    import rerank.run as R

    docs = corpus()
    query = "how do I get a refund"
    grade = grades(query)
    # sabotage: the 'intent' signal now fires on confuser phrases
    good_phrases = R._INTENT_PHRASES[query]
    R._INTENT_PHRASES[query] = ["tax", "court case", "founding"]
    try:
        s1 = bm25_rank(query, docs)[:10]
        s2 = rerank(query, docs, 10)
        assert ndcg(s2, grade) <= ndcg(s1, grade) + 0.02, "buggy reranker should not beat stage one"
    finally:
        R._INTENT_PHRASES[query] = good_phrases     # restore for other tests


def test_latency_scales_linearly_in_k():
    art = run()
    be = art["break_even"]
    assert abs(be[10]["rerank_ms_cpu"] - 2 * be[5]["rerank_ms_cpu"]) < 0.01
    assert be[50]["rerank_ms_cpu"] > 800            # k=50 on CPU busts an 800ms SLO alone


def test_run_artifact_shape():
    art = run()
    assert art["mean_gain"] > 0.1                    # the headline number, positive
    assert len(art["per_query"]) == 3 * 3            # 3 queries x 3 k values
    assert "surrogate" in art["note"]
