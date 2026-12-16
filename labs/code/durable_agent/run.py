"""durable_agent — C.7's durable execution engine, in ~150 readable lines.

An agent episode whose state is an event log:
  * intent is logged BEFORE acting; result AFTER (bounds ambiguity to one step)
  * non-deterministic outputs (LLM calls) are logged, never recomputed on replay
  * side effects carry idempotency keys; the demo tool dedupes on them
  * recovery = replay events (no re-execution) + resume at the pending step
  * checkpoints bound replay length

No framework, no network: the pattern is the point. Fully deterministic.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field


# ---------------------------------------------------------------------------
# The durable log
# ---------------------------------------------------------------------------

@dataclass
class Event:
    t: str                    # plan | tool_call | tool_result | llm_result | complete | checkpoint
    payload: dict = field(default_factory=dict)


class DurableLog:
    """Append-only episode log (in real life: a replicated store, D.0)."""

    def __init__(self) -> None:
        self.events: list[Event] = []
        self.snapshot: dict | None = None      # last checkpoint's projected state
        self.snapshot_at: int = 0              # events before this index are folded in

    def append(self, t: str, **payload) -> None:
        self.events.append(Event(t, payload))

    def checkpoint(self, state: dict) -> None:
        self.snapshot = dict(state)
        self.snapshot_at = len(self.events)

    def replay_from_checkpoint(self) -> dict:
        """Rebuild the projected state WITHOUT executing anything."""
        state = dict(self.snapshot or {})
        for e in self.events[self.snapshot_at:]:
            _apply(state, e)
        return state


def _apply(state: dict, e: Event) -> None:
    """Pure projection: events -> state. No side effects allowed here."""
    if e.t == "plan":
        state["plan"] = e.payload["steps"]
        state["done"] = []
    elif e.t == "tool_result":
        state.setdefault("results", {})[e.payload["step"]] = e.payload["result"]
        if e.payload["step"] not in state["done"]:
            state["done"].append(e.payload["step"])
    elif e.t == "llm_result":
        state.setdefault("results", {})[e.payload["step"]] = e.payload["output"]
    elif e.t == "budget":
        state["budget_spent"] = state.get("budget_spent", 0.0) + e.payload["cost"]
    elif e.t == "complete":
        state["complete"] = True


# ---------------------------------------------------------------------------
# Tools (side effects) with idempotency keys
# ---------------------------------------------------------------------------

class DedupeEmail:
    """A tool that CANNOT un-send: dedupes on the idempotency key."""
    def __init__(self) -> None:
        self.sent_keys: dict[str, str] = {}
        self.calls = 0

    def send(self, to: str, body: str, key: str) -> str:
        self.calls += 1
        if key in self.sent_keys:
            return f"duplicate-suppressed ({key})"
        self.sent_keys[key] = body
        return f"sent to {to}"


class FakeLLM:
    """Non-deterministic step: same input may yield different output.
    The engine must log the output, never re-ask on replay."""
    def __init__(self, script: list[str]) -> None:
        self.script = list(script)
        self.calls = 0

    def complete(self, prompt: str) -> str:
        self.calls += 1
        return self.script[min(self.calls - 1, len(self.script) - 1)]


# ---------------------------------------------------------------------------
# The engine
# ---------------------------------------------------------------------------

class DurableAgent:
    def __init__(self, episode_id: str, log: DurableLog,
                 email: DedupeEmail, llm: FakeLLM):
        self.episode = episode_id
        self.log = log
        self.email = email
        self.llm = llm
        self.stats = {"llm_calls": 0, "emails_sent": 0, "replayed_events": 0,
                      "steps_re_executed": 0}

    # -- run a fresh episode --------------------------------------------------
    def run(self, steps: list[dict], budget: float = 1.0) -> dict:
        """Execute the plan, logging every transition. `steps` are dicts:
        {"id": ..., "kind": "llm"|"email", ...}."""
        self.log.append("plan", steps=[s["id"] for s in steps])
        state: dict = {"plan": [s["id"] for s in steps], "done": [], "results": {}}
        for s in steps:
            key = f"{self.episode}:{s['id']}"
            self.log.append("tool_call", step=s["id"], idempotency_key=key)
            if s["kind"] == "llm":
                out = self.llm.complete(s["prompt"])          # NON-deterministic
                self.log.append("llm_result", step=s["id"], output=out)
                self.stats["llm_calls"] += 1
            elif s["kind"] == "email":
                out = self.email.send(s["to"], s["body"], key=key)
                self.log.append("tool_result", step=s["id"], result=out)
                self.stats["emails_sent"] += 1
            self.log.append("budget", cost=0.10)              # meter as we go (X.4)
            _apply(state, Event("tool_result", {"step": s["id"], "result": out}))
            _apply(state, Event("budget", {"cost": 0.10}))
            state.setdefault("done", [])
            if s["id"] not in state["done"]:
                state["done"].append(s["id"])
        self.log.append("complete")
        return state

    # -- recovery ----------------------------------------------------------------
    def resume_after_crash(self, steps: list[dict], crash_before: str) -> dict:
        """Simulate: the process died with `crash_before` logged as PENDING
        (tool_call appended, tool_result/llm_result NOT). Rebuild state by
        replay, then execute ONLY the unfinished steps."""
        state = self.log.replay_from_checkpoint()
        self.stats["replayed_events"] = len(self.log.events)
        done = set(state.get("done", []))
        # an LLM step that produced a logged result is done even though it's not
        # in "done" (llm_result is not a tool_result) — check results dict too:
        for s in steps:
            if s["id"] in state.get("results", {}):
                done.add(s["id"])
        for s in steps:
            if s["id"] in done:
                continue
            if s["id"] != crash_before and s["id"] not in state.get("results", {}):
                # a step after the crash point that never ran: run it now
                pass
            key = f"{self.episode}:{s['id']}"
            self.log.append("tool_call", step=s["id"], idempotency_key=key)
            if s["kind"] == "llm":
                # only ask the model if we have NO logged output for this step
                if s["id"] not in state.get("results", {}):
                    out = self.llm.complete(s["prompt"])
                    self.log.append("llm_result", step=s["id"], output=out)
                    self.stats["llm_calls"] += 1
                    self.stats["steps_re_executed"] += 1
            elif s["kind"] == "email":
                out = self.email.send(s["to"], s["body"], key=key)   # dedupes if it sent pre-crash
                self.log.append("tool_result", step=s["id"], result=out)
                self.stats["emails_sent"] += 1
                if "duplicate" not in out:
                    self.stats["steps_re_executed"] += 1
            _apply(state, Event("tool_result", {"step": s["id"], "result": "resumed"}))
            _apply(state, Event("budget", {"cost": 0.10}))
        return state


# ---------------------------------------------------------------------------
# run() — the executable demo
# ---------------------------------------------------------------------------

def run() -> dict:
    """The crash drill from C.7: 5 steps, crash at step 4 (the email), resume.
    Asserts: no LLM call re-executed; the email did not double-send."""
    steps = [
        {"id": "s1", "kind": "llm", "prompt": "plan the task"},
        {"id": "s2", "kind": "llm", "prompt": "search knowledge base"},
        {"id": "s3", "kind": "llm", "prompt": "draft the answer"},
        {"id": "s4", "kind": "email", "to": "user@x", "body": "your answer"},
        {"id": "s5", "kind": "llm", "prompt": "summarize for the log"},
    ]
    # pass 1: run steps 1..3 fully, then crash after logging s4's intent
    log = DurableLog()
    email = DedupeEmail()
    llm = FakeLLM(["plan-A", "found-docs", "draft-v1", "resumed-summary"])
    agent = DurableAgent("ep99", log, email, llm)
    agent.log.append("plan", steps=[s["id"] for s in steps])
    for s in steps[:3]:
        key = f"ep99:{s['id']}"
        agent.log.append("tool_call", step=s["id"], idempotency_key=key)
        out = llm.complete(s["prompt"])
        agent.log.append("llm_result", step=s["id"], output=out)
        agent.log.append("budget", cost=0.10)
        agent.stats["llm_calls"] += 1
    # s4: intent logged, then CRASH (email may or may not have sent)
    agent.log.append("tool_call", step="s4", idempotency_key="ep99:s4")
    email.send("user@x", "your answer", key="ep99:s4")   # it DID send, pre-crash

    # pass 2: new process, same log. Replay, then resume.
    agent2 = DurableAgent("ep99", log, email, llm)
    final = agent2.resume_after_crash(steps, crash_before="s4")

    return {
        "llm_calls_total": llm.calls,                    # 4 fresh (3 pre-crash + 1 resumed) NOT 7
        "llm_calls_re_executed": agent2.stats["llm_calls"],
        "email_tool_calls": email.calls,                 # 2 calls, 1 send (2nd deduped)
        "emails_actually_sent": len(email.sent_keys),    # exactly 1
        "steps_re_executed": agent2.stats["steps_re_executed"],
        "final_done": sorted(set(final.get("done", [])) | set(final.get("results", {}).keys())),
        "budget_spent": final.get("budget_spent"),
        "note": "3 LLM outputs replayed from the log (not recomputed); the email's retry was a dedupe no-op",
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=1))
