"""Tests for labs/code/capacity_estimator — the back-of-envelope.

Verifies the arithmetic (the lesson is the formulas):
  * chat: QPS, tokens/day, storage arithmetic
  * rag: chunks, embedding bytes, index overhead, RAM story
  * agent: write-throughput and year storage
  * the three shapes DIFFER (each row's binding constraint differs)
  * deterministic double-run
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "labs", "code"))

from capacity_estimator.run import (  # noqa: E402
    SCENARIOS,
    estimate_agent,
    estimate_chat,
    estimate_rag,
    run,
)

DAY = 86_400
GB = 1e9


def test_chat_qps():
    s = SCENARIOS["chat_assistant"]
    r = estimate_chat(s)
    assert abs(r["conv_per_day"] - 1_000_000) < 1
    assert abs(r["mean_qps"] - 1_000_000 / DAY) < 0.1
    assert r["peak_qps"] == round(3 * 1_000_000 / DAY, 1)  # the 3x rule
    assert r["tokens_per_day"] == 2_000_000_000


def test_chat_storage():
    s = SCENARIOS["chat_assistant"]
    r = estimate_chat(s)
    per_day = 1_000_000 * 8_000 * 1.5  # bytes * replication
    assert abs(r["storage_per_day_gb"] - per_day / GB) < 0.1


def test_rag_chunks_and_embeddings():
    s = SCENARIOS["rag_store"]
    r = estimate_rag(s)
    assert r["chunks"] == 30_000_000
    emb = 30_000_000 * 1536 * 4 * 2  # chunks x dim x 4B x replication
    assert abs(r["embedding_storage_gb"] - emb / GB) < 1.0


def test_rag_ram_story():
    r = estimate_rag(SCENARIOS["rag_store"])
    # the design constraint: full index in RAM is sub-TB (stated 1.2x overhead)
    assert 0.3 < r["ram_for_full_index_tb"] < 1.0


def test_agent_write_shape():
    s = SCENARIOS["agent_platform"]
    r = estimate_agent(s)
    assert r["tool_calls_per_day"] == 100_000
    assert abs(r["logs_per_day_gb"] - 100_000 * 10_000 / GB) < 0.1


def test_shapes_differ():
    """The point of the module: three product shapes, three different
    binding constraints — chat QPS-bound, rag RAM-bound, agent
    write-bound."""
    rows = {r["scenario"]: r for r in run()["table"]}
    assert rows["chat_assistant"]["peak_qps"] > 30
    assert rows["rag_store"]["ram_for_full_index_tb"] > 0.3
    assert rows["agent_platform"]["logs_per_day_gb"] >= 1.0


def test_formulas_printed():
    out = run()
    assert all(r.get("formulas") for r in out["table"])


def test_run_labels():
    out = run()
    assert "[measured]" in out["note"]
    assert "STATED specs" in out["note"]


def test_deterministic():
    assert run() == run()
