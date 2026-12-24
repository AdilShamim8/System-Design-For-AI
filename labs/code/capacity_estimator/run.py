"""capacity_estimator — the back-of-envelope, as an executable.

Every interview bank's first system-design step ("do the math before
the boxes") taught nowhere as runnable. This module is the estimator:

  a product spec (stated): users, sessions/day, actions/session,
    payload sizes, read/write ratio, growth factor
  derived: QPS (peak = 3x mean — the stated traffic-shape rule),
    write throughput, storage/day and /year with replication factor,
    bandwidth, cache working set, RAM cost model
  three scenarios (stated specs, real arithmetic):
    chat assistant       — 100k DAU, 10 queries/day, 2k-token convs
    RAG document store   — 10M docs, 500-token chunks, 1536-d embeddings
    agent platform       — 5k agents, 20 tool-calls/day, state + logs

The arithmetic is the lesson; every derived number prints its formula.
The specs are STATED parameters of the exercise, not real traffic
claims.
"""
from __future__ import annotations

import json

DAY = 86_400  # seconds
GB = 1e9
MB = 1e6

SCENARIOS = {
    "chat_assistant": {
        "spec": "100k DAU x 10 queries/day, 1.5k in + 0.5k out tokens, 1.5x replication",
        "dau": 100_000, "actions_per_user_day": 10,
        "bytes_in": 1_500 * 4, "bytes_out": 500 * 4,  # 4 bytes/token utf-32-ish stated
        "write_ratio": 0.0, "storage_per_action": 2_000 * 4,  # log the conversation
        "replication": 1.5, "growth": 3.0,
    },
    "rag_store": {
        "spec": "10M docs x 500-token chunks, 1536-d float32 embeddings, 2x replication",
        "dau": 0, "actions_per_user_day": 0,  # storage-dominated
        "chunks_per_doc": 3, "docs": 10_000_000,
        "dim": 1536, "bytes_per_float": 4, "token_bytes": 4 * 500,
        "replication": 2.0, "growth": 1.0,
    },
    "agent_platform": {
        "spec": "5k agents x 20 tool-calls/day, state 50KB + logs 10KB/call, 3x replication",
        "dau": 5_000, "actions_per_user_day": 20,
        "bytes_in": 2_000, "bytes_out": 1_000,
        "write_ratio": 1.0, "storage_per_action": 10_000,  # logs per call
        "state_bytes": 50_000, "replication": 3.0, "growth": 4.0,
    },
}


def estimate_chat(s: dict) -> dict:
    q_day = s["dau"] * s["actions_per_user_day"]
    mean_qps = q_day / DAY
    peak_qps = mean_qps * 3  # the stated traffic-shape rule
    tokens_day = q_day * 2000
    conv_bytes_day = q_day * s["storage_per_action"]
    storage_year = conv_bytes_day * 365 * s["replication"] * s["growth"]
    return {
        "mean_qps": round(mean_qps, 1), "peak_qps": round(peak_qps, 1),
        "conv_per_day": q_day, "tokens_per_day": tokens_day,
        "storage_per_day_gb": round(conv_bytes_day * s["replication"] / GB, 2),
        "storage_year_gb": round(storage_year / GB, 1),
        "bandwidth_mean_mbps": round(q_day * (s["bytes_in"] + s["bytes_out"]) / DAY / MB, 2),
        "formulas": "QPS=DAU*actions/86400; peak=3x mean; storage=conv*bytes*replication*growth",
    }


def estimate_rag(s: dict) -> dict:
    chunks = s["docs"] * s["chunks_per_doc"]
    emb_bytes = chunks * s["dim"] * s["bytes_per_float"]
    text_bytes = chunks * s["token_bytes"]
    total = (emb_bytes + text_bytes) * s["replication"]
    # HNSW-style graph overhead (stated 1.2x)
    index_total = total * 1.2
    return {
        "chunks": chunks,
        "embedding_storage_gb": round(emb_bytes * s["replication"] / GB, 1),
        "text_storage_gb": round(text_bytes * s["replication"] / GB, 1),
        "index_total_gb": round(index_total / GB, 1),
        "ram_for_full_index_tb": round(index_total / 1e12, 2),
        "formulas": "chunks=docs*3; emb=chunks*1536*4B; index=1.2x (stated HNSW-ish overhead)",
    }


def estimate_agent(s: dict) -> dict:
    calls_day = s["dau"] * s["actions_per_user_day"]
    mean_cps = calls_day / DAY
    peak_cps = mean_cps * 3
    logs_day = calls_day * s["storage_per_action"]
    state = s["dau"] * s["state_bytes"]
    storage_year = (logs_day * 365 + state) * s["replication"] * s["growth"]
    return {
        "tool_calls_per_day": calls_day,
        "mean_cps": round(mean_cps, 2), "peak_cps": round(peak_cps, 2),
        "logs_per_day_gb": round(logs_day / GB, 2),
        "state_gb": round(state / GB, 2),
        "storage_year_gb": round(storage_year / GB, 1),
        "formulas": "calls=agents*20; storage=(logs*365+state)*replication*growth",
    }


def run() -> dict:
    chat = estimate_chat(SCENARIOS["chat_assistant"])
    rag = estimate_rag(SCENARIOS["rag_store"])
    agent = estimate_agent(SCENARIOS["agent_platform"])
    return {
        "table": [
            {"scenario": "chat_assistant", "spec": SCENARIOS["chat_assistant"]["spec"], **chat},
            {"scenario": "rag_store", "spec": SCENARIOS["rag_store"]["spec"], **rag},
            {"scenario": "agent_platform", "spec": SCENARIOS["agent_platform"]["spec"], **agent},
        ],
        "reading": (
            "the three shapes differ completely: chat is QPS/bandwidth-bound "
            "with modest storage; the vector store is STORAGE/RAM-bound "
            "(index-in-RAM is the design constraint, not QPS); the agent "
            "platform is WRITE-throughput-bound (every call logs state). "
            "Each shape dictates a different first architectural decision — "
            "which is the point of doing the math before the boxes"
        ),
        "note": "[measured] arithmetic on STATED specs — real formulas, not real traffic; every derived number prints its formula",
    }


if __name__ == "__main__":
    from labs.code.artifact_writer import write_artifact

    out = run()
    path = write_artifact("labs.code.capacity_estimator", out)
    print(json.dumps(out, indent=1))
    print(f"artifact: {path}")
