"""Tests for labs/code/durable_agent — C.7's durable execution engine.

The three rules under test:
  1. intent-before-acting / result-after-acting bounds ambiguity to one step
  2. non-deterministic (LLM) outputs replay from the log, never recompute
  3. side effects dedupe on idempotency keys — a retried email does not double-send
Plus: checkpoints bound replay, and budget state survives the crash.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "labs", "code"))

from durable_agent.run import DurableLog, DurableAgent, DedupeEmail, FakeLLM, run  # noqa: E402


STEPS = [
    {"id": "s1", "kind": "llm", "prompt": "plan"},
    {"id": "s2", "kind": "llm", "prompt": "search"},
    {"id": "s3", "kind": "email", "to": "u@x", "body": "hi"},
    {"id": "s4", "kind": "llm", "prompt": "summary"},
]


def _run_until_crash(steps, crash_after):
    """Fresh episode: execute steps fully UP TO crash_after (exclusive),
    then log crash_after's intent and die."""
    log = DurableLog()
    email = DedupeEmail()
    llm = FakeLLM(["a", "b", "c", "d", "e"])
    agent = DurableAgent("ep1", log, email, llm)
    agent.log.append("plan", steps=[s["id"] for s in steps])
    for s in steps:
        if s["id"] == crash_after:
            agent.log.append("tool_call", step=s["id"],
                             idempotency_key=f"ep1:{s['id']}")
            if s["kind"] == "email":      # the ambiguous case: it sent
                email.send(s["to"], s["body"], key=f"ep1:{s['id']}")
            break
        key = f"ep1:{s['id']}"
        agent.log.append("tool_call", step=s["id"], idempotency_key=key)
        if s["kind"] == "llm":
            out = llm.complete(s["prompt"])
            agent.log.append("llm_result", step=s["id"], output=out)
            agent.log.append("budget", cost=0.1)
        else:
            out = email.send(s["to"], s["body"], key=key)
            agent.log.append("tool_result", step=s["id"], result=out)
            agent.log.append("budget", cost=0.1)
    return log, email, llm


def test_crash_at_email_resume_no_duplicate_send():
    """Crash at the email step, having already sent. Resume: the retry is a
    dedupe no-op — exactly one email in the world."""
    log, email, llm = _run_until_crash(STEPS, "s3")
    llm2 = FakeLLM(["a", "b", "d"])   # a fresh process's model
    agent2 = DurableAgent("ep1", log, email, llm2)
    final = agent2.resume_after_crash(STEPS, crash_before="s3")
    assert len(email.sent_keys) == 1, "email double-sent on resume!"
    assert email.calls == 2           # retried (correct) but deduped
    assert final is not None


def test_llm_outputs_not_recomputed_on_replay():
    """Crash at s4. s1/s2's outputs must come from the log: the resumed
    process makes NO llm call for them (FakeLLM would return different text)."""
    log, email, llm = _run_until_crash(STEPS, "s4")
    assert llm.calls == 2             # s1, s2 ran pre-crash
    agent2 = DurableAgent("ep1", log, email, llm)
    state = log.replay_from_checkpoint()
    assert state["results"]["s1"] == "a" and state["results"]["s2"] == "b"
    before_calls = llm.calls
    agent2.resume_after_crash(STEPS, crash_before="s4")
    # s4 had no logged output -> it IS executed; s1/s2 are NOT
    assert llm.calls == before_calls + 1


def test_ambiguity_bounded_to_pending_step():
    """Replay state marks exactly the interrupted step as pending: steps before
    it are complete, steps after it never ran."""
    log, email, llm = _run_until_crash(STEPS, "s3")
    state = log.replay_from_checkpoint()
    done = set(state.get("done", [])) | set(state.get("results", {}).keys())
    assert {"s1", "s2"} <= done       # finished before the crash
    assert "s4" not in done           # never started
    # s3: tool_call logged but no tool_result — the ambiguity window


def test_budget_survives_the_crash():
    """X.4 integration: budget spent pre-crash is part of durable state."""
    log, email, llm = _run_until_crash(STEPS, "s3")
    state = log.replay_from_checkpoint()
    assert state.get("budget_spent") == 0.2   # s1 + s2


def test_checkpoint_bounds_replay():
    """A checkpoint taken after s1 means replay only needs events after it,
    and both sources (snapshot + post-snapshot events) project correctly."""
    log = DurableLog()
    # s1 fully logged
    log.append("plan", steps=["s1", "s2", "s3", "s4"])
    log.append("tool_call", step="s1", idempotency_key="ep1:s1")
    log.append("llm_result", step="s1", output="a")
    log.append("budget", cost=0.1)
    log.checkpoint({"plan": ["s1", "s2", "s3", "s4"], "done": ["s1"],
                    "results": {"s1": "a"}, "budget_spent": 0.1})
    # s2 after the checkpoint
    log.append("tool_call", step="s2", idempotency_key="ep1:s2")
    log.append("llm_result", step="s2", output="b")
    log.append("budget", cost=0.1)
    state = log.replay_from_checkpoint()
    assert state["results"]["s1"] == "a"    # from the snapshot
    assert state["results"]["s2"] == "b"    # replayed from post-snapshot events
    assert state["budget_spent"] == 0.2     # 0.1 snapshot + 0.1 event


def test_run_artifact_shape():
    art = run()
    assert art["llm_calls_total"] == 4          # not 7: replay is not re-execution
    assert art["emails_actually_sent"] == 1     # the dedupe no-op
    assert sorted(set(art["final_done"])) == ["s1", "s2", "s3", "s4", "s5"]
    assert art["budget_spent"] == 0.5
