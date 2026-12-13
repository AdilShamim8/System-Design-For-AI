#!/usr/bin/env python3
"""labs.code.agent — the lab c1/c2 system, executable.

A deterministic agent loop with the course's core discipline, all of it
testable without any model API:
  - budgets OUTSIDE the model (steps, tokens, wall-clock) with a stop-reason
  - tool registry with the six-item contract (c2), errors as data
  - +1-step error recovery (c1): a tool failure costs one turn, not the episode
The "model" is a scripted policy — the lab's point is the LOOP mechanics, not
the model, so the policy is a list of (decision, payload) steps, replayed.

REPRO: Python 3.12, stdlib only, no seed needed (deterministic script);
runtime <1s; writes docs/audit/artifacts/agent.json.
"""
from __future__ import annotations

import json
import os
import subprocess
import time
from dataclasses import dataclass, field


# ---------------- the tool contract (c2, six items) ----------------
@dataclass
class Tool:
    name: str
    schema: dict                      # (1) inputs/outputs declared
    side_effect: str                  # (2) read | write | money | irreversible
    summary: str                      # (3) one line the model reads
    handler: object                   # (4) callable(data) -> result
    timeout_s: float = 5.0            # (5) per-call timeout
    budget_note: str = ""             # (6) token-consciousness: returns summaries


def make_tools():
    tools = {}

    def _search(query: str, k: int = 3):
        kb = {
            "refund policy": "Full refund within 30 days with receipt; store credit after 30 days.",
            "store hours": "Support hours are 9am-9pm local time, 7 days a week.",
            "invoice": "Invoices are in the billing portal under Account > Billing > History.",
        }
        hits = [(k_, v) for k_, v in kb.items() if k_ in query]
        return {"ok": True, "results": hits[:k] or ["no results"]}

    def _lookup_order(order_id: str):
        orders = {"A-100": {"status": "shipped", "eta": "Dec 15"},
                  "A-999": {"status": "unknown"}}
        if order_id in orders:
            return {"ok": True, **orders[order_id]}
        return {"ok": False, "error": f"order {order_id} not found", "retry_hint": "check the order ID"}

    def _issue_refund(order_id: str, amount: float):
        # deliberately: this tool FAILS the first time (network blip), then succeeds —
        # the +1-step recovery scenario (c1)
        if not hasattr(_issue_refund, "_called"):
            _issue_refund._called = True
            return {"ok": False, "error": "payments service timed out", "retry_hint": "safe to retry; idempotency key attached"}
        return {"ok": True, "refund_id": f"R-{order_id}", "amount": amount}

    tools["search_kb"] = Tool(
        name="search_kb", schema={"query": "str", "k": "int"},
        side_effect="read", summary="Search the support knowledge base.",
        handler=lambda d: _search(**d), timeout_s=2.0,
        budget_note="returns top-k snippets, never whole articles")
    tools["lookup_order"] = Tool(
        name="lookup_order", schema={"order_id": "str"},
        side_effect="read", summary="Fetch order status and ETA.",
        handler=lambda d: _lookup_order(**d), timeout_s=2.0)
    tools["issue_refund"] = Tool(
        name="issue_refund", schema={"order_id": "str", "amount": "float"},
        side_effect="money", summary="Refund an order (MONEY — requires approval).",
        handler=lambda d: _issue_refund(**d), timeout_s=5.0,
        budget_note="amount validated server-side; audit-logged")
    return tools


# ---------------- the loop (c1: budgets live HERE, not in the model) -------
@dataclass
class Budget:
    max_steps: int = 8
    max_tokens: int = 4000
    wall_clock_s: float = 10.0


@dataclass
class AgentState:
    history: list = field(default_factory=list)   # every step, for traces (x3)
    tokens_used: int = 0
    steps: int = 0
    stop_reason: str = ""


class ScriptedPolicy:
    """Stands in for the LLM: a fixed script of decisions. The point is that
    the loop machinery is model-agnostic — swap this for an API call and
    nothing else changes (that IS the c1/c2 architecture)."""

    def __init__(self, script):
        self.script = list(script)
        self.i = 0

    def next_decision(self, state: AgentState):
        # error-as-data handling: if the last tool failed and offers a retry
        # hint, the policy retries ONCE (+1-step recovery, c1)
        if state.history and state.history[-1].get("tool_result", {}).get("ok") is False:
            retry = state.history[-1]["tool_result"].get("retry_hint")
            if retry and "retried" not in state.history[-1]:
                return ("tool", state.history[-1]["tool_name"], state.history[-1]["tool_args"], True)
        if self.i >= len(self.script):
            return ("final", None, None, False)
        d = self.script[self.i]
        self.i += 1
        if len(d) == 3:
            d = (*d, False)
        return d


def run_agent(policy_script, tools, budget: Budget = Budget(), approval_ok=True):
    tools = tools or make_tools()
    policy = ScriptedPolicy(policy_script)
    state = AgentState()
    t0 = time.monotonic()
    while True:
        # ---- the budget checks: OUTSIDE the model, every turn (c1) ----
        if state.steps >= budget.max_steps:
            state.stop_reason = "max_steps"
            break
        if state.tokens_used >= budget.max_tokens:
            state.stop_reason = "max_tokens"
            break
        if time.monotonic() - t0 > budget.wall_clock_s:
            state.stop_reason = "wall_clock"
            break
        kind, name, args, is_retry = policy.next_decision(state)
        state.steps += 1
        state.tokens_used += 120  # illustrative per-turn cost (context + call)
        if kind == "final":
            state.stop_reason = "complete"
            break
        tool = tools[name]
        # ---- the permission gate: money/irreversible needs approval (c2) ----
        if tool.side_effect in ("money", "irreversible") and not approval_ok:
            state.history.append({"tool_name": name, "tool_args": args,
                                  "tool_result": {"ok": False, "error": "denied: no human approval"},
                                  "retried": True})
            continue
        try:
            result = tool.handler(args or {})
        except Exception as e:                       # errors as DATA, never crashes
            result = {"ok": False, "error": f"tool raised: {e}"}
        state.history.append({"tool_name": name, "tool_args": args,
                              "tool_result": result, **({"retried": True} if is_retry else {})})
    return state


DEFAULT_SCRIPT = [
    ("tool", "search_kb", {"query": "refund policy", "k": 2}),
    ("tool", "lookup_order", {"order_id": "A-100"}),
    ("tool", "issue_refund", {"order_id": "A-100", "amount": 49.99}),
    ("final", None, None),
]


def main():
    # scenario 1: happy path with one tool failure + recovery
    ok_state = run_agent(DEFAULT_SCRIPT, make_tools())
    # scenario 2: approval denied — the money gate refuses
    denied = run_agent(DEFAULT_SCRIPT, make_tools(), approval_ok=False)
    # scenario 3: a run-away script vs the step budget
    runaway = run_agent([("tool", "search_kb", {"query": "loop"})] * 50, make_tools())
    payload = {
        "module": "labs.code.agent",
        "measured": {
            "happy_path_steps": ok_state.steps,
            "happy_path_stop": ok_state.stop_reason,
            "first_refund_attempt_ok": ok_state.history[2]["tool_result"]["ok"],
            "retry_attempt_ok": ok_state.history[3]["tool_result"]["ok"],
            "recovery_worked": (ok_state.history[2]["tool_result"]["ok"] is False
                                and ok_state.history[3]["tool_result"]["ok"] is True),
            "denied_gate": denied.history[-1]["tool_result"].get("error"),
            "runaway_steps": runaway.steps,
            "runaway_stop_reason": runaway.stop_reason,
        },
        "note": "[measured] deterministic script, no model API: the +1-step "
                "recovery (refund tool fails once, policy retries via the "
                "retry_hint, succeeds), the money gate refusing without "
                "approval, and the step budget stopping a runaway loop at 8 — "
                "the three c1/c2 mechanics as executable facts.",
    }
    print(json.dumps(payload["measured"], indent=1, default=str))
    out = "docs/audit/artifacts/agent.json"
    os.makedirs(os.path.dirname(out), exist_ok=True)
    try:
        payload["commit"] = subprocess.run(["git", "rev-parse", "--short", "HEAD"],
                                           capture_output=True, text=True).stdout.strip()
        payload["date"] = "2026-12-13"
    except Exception:
        pass
    json.dump(payload, open(out, "w"), indent=1, default=str)
    print("wrote", out)


if __name__ == "__main__":
    main()
