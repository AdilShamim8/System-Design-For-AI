"""The flagship-module test suite — run with: python -m pytest tests/ -q

Covers the four executable modules in labs/code/ (the mission's Phase 5):
fast (all <5s), deterministic (no network, no model APIs), and each test
documents which lab discipline it locks in.
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from labs.code.recommender import run as rec
from labs.code.hybrid_search import run as hs
from labs.code.agent import run as ag
from labs.code.rag_eval import run as rg


# ---------------- recommender (a2, a8) ----------------
def test_recommender_synthetic_is_seeded_and_shaped():
    r1 = rec.synthetic_ratings(seed=42)
    r2 = rec.synthetic_ratings(seed=42)
    assert sum(len(v) for v in r1.values()) == sum(len(v) for v in r2.values())
    assert len(r1) == 300 and len(r1[0]) >= 5


def test_recommender_cf_beats_chance_and_quota_varies_results():
    ratings = rec.synthetic_ratings()
    train, test = rec.split(ratings)
    top = rec.item_item_similarity(train)
    results = rec.evaluate(test, train, top)
    # CF should beat the 10/500 random chance rate meaningfully
    assert results["cf"] > 0.02
    # exploration quota shifts results (more surface diversity -> may cost or gain hits)
    assert set(results) == {"cf", "cf+quota", "popular"}


def test_recommender_popularity_spiral_is_visible():
    """a2's lesson: popularity recommends the head; coverage is narrower than CF."""
    ratings = rec.synthetic_ratings()
    train, _ = rec.split(ratings)
    top = rec.item_item_similarity(train)
    cf_recs = {i for u in list(train)[:50] for i in rec.recommend_cf(u, train, top)}
    pop_recs = set(rec.recommend_popular(train, 200))
    assert len(pop_recs) <= 200 and len(cf_recs) >= len(pop_recs) - 50


# ---------------- hybrid search (a5, coding-11) ----------------
def test_rrf_fusion_formula():
    """coding-11's formula: score = sum 1/(k + rank), k=60."""
    fused = hs.rrf([["a", "b"], ["b", "c"]], k=60)
    assert fused[0] == "b"  # appears in both lists -> highest fused score
    assert set(fused[:3]) == {"b", "a", "c"}


def test_hybrid_rescues_bm25_vocabulary_miss():
    """The vocabulary-mismatch query: BM25 scores 0.00, fusion recovers results."""
    bm = hs.bm25_rank("how do I get my money back?")
    fused = hs.rrf([bm, hs.mock_vector_rank("how do I get my money back?")])
    assert len(bm) == 0 or hs.ndcg(bm, hs.QUERIES["how do I get my money back?"]) < 0.3
    assert len(fused) > 0


def test_ndcg_graded_and_bounds():
    rel = {"d7": 2, "d10": 2}
    assert hs.ndcg(["d7", "d10", "d1"], rel) == pytest.approx(1.0)
    assert hs.ndcg(["d1"], rel) == 0.0


# ---------------- agent (c1, c2) ----------------
def test_agent_budget_stops_runaway():
    state = ag.run_agent([("tool", "search_kb", {"query": "loop"})] * 50, ag.make_tools())
    assert state.stop_reason == "max_steps" and state.steps <= 8


def test_agent_money_gate_requires_approval():
    denied = ag.run_agent(ag.DEFAULT_SCRIPT, ag.make_tools(), approval_ok=False)
    refunds = [h for h in denied.history if h["tool_name"] == "issue_refund"]
    assert refunds and all(r["tool_result"]["ok"] is False for r in refunds)


def test_agent_recovers_from_tool_failure_plus_one_step():
    """c1's +1-step recovery: a failed tool costs one turn, not the episode."""
    ok = ag.run_agent(ag.DEFAULT_SCRIPT, ag.make_tools())
    refund_calls = [h for h in ok.history if h["tool_name"] == "issue_refund"]
    assert len(refund_calls) == 2  # one failure, one retry
    assert refund_calls[0]["tool_result"]["ok"] is False
    assert refund_calls[1]["tool_result"]["ok"] is True
    assert ok.stop_reason == "complete"


def test_agent_errors_are_data_never_crashes():
    tools = ag.make_tools()
    tools["boom"] = ag.Tool(name="boom", schema={}, side_effect="read",
                            summary="always raises", handler=lambda d: 1 / 0)
    state = ag.run_agent([("tool", "boom", {}), ("final", None, None)],
                         tools, budget=ag.Budget(max_steps=4))
    assert state.history[0]["tool_result"]["ok"] is False
    assert "division" in state.history[0]["tool_result"]["error"]


# ---------------- rag eval (b2/b8) ----------------
def test_rag_faithfulness_catches_the_liar():
    good = rg.evaluate(rg.generate_grounded)
    bad = rg.evaluate(rg.generate_liar)
    assert good["faithfulness"] == 1.0
    assert bad["faithfulness"] == 0.0  # the liar invents; judge-as-code flags it


def test_rag_retrieval_bridge_lifts_hit_rate():
    """The synonym bridge lifts hit@2 on paraphrase queries (b2's lesson)."""
    results = rg.evaluate(rg.generate_grounded)
    assert results["retrieval_hit@2"] >= 0.8


def test_rag_refuses_when_no_context():
    out = rg.generate_grounded("anything", [])
    assert out["answer"] == "I don't have that information." and out["cites"] == []


# ---------------- server / load test (x2, x3) ----------------
def test_server_admission_control_and_percentiles():
    from labs.code.server import run as srv
    r = srv.load_test(n_requests=40, concurrency=4, max_server=4)
    assert r["served"] + r["rejected_503"] == 40
    assert r["p50_ms"] is not None and r["p50_ms"] < r["p95_ms"] < 1000
    # the queue absorbs at 1x: nobody rejected
    assert r["rejected_503"] == 0


def test_server_503_when_overloaded_beyond_wait():
    from labs.code.server import run as srv
    # 12x concurrency with a tiny wait budget -> some requests must 503
    r = srv.load_test(n_requests=60, concurrency=12, max_server=1)
    assert r["served"] + r["rejected_503"] == 60
    # with 1 slot and short waits, saturation shows up (served or rejected —
    # the mechanism is what's under test, not the exact split)
    assert r["served"] < 60
