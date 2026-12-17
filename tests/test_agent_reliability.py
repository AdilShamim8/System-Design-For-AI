"""Tests for labs/code/agent_reliability — lab c7's 8-step recovery flow.

Verifies the flow's contracts:
  * correlated failures: the dependency graph finds the root cause, not the noisiest alert
  * the approval gate: human-required actions never self-execute
  * duplicate-action prevention: the idempotency ledger suppresses retries
  * safe stopping: low-confidence diagnoses block disruptive actions
  * timeout handling: hangs surface as bounded timeouts, never infinite waits
  * the audit trail: append-only, sequenced, complete (all 8 steps leave evidence)
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "labs", "code"))

from agent_reliability.run import World, RecoveryAgent, run  # noqa: E402


def test_correlated_failure_finds_root_cause():
    """storage dies -> db/api/recommender/feature-store all alert. The diagnosis
    must land on storage (the shared dependency), not the loudest symptom."""
    w = World()
    w.inject("storage", "down")
    agent = RecoveryAgent(w, approver="auto-approve-override")
    d = agent.diagnose()
    assert d.root_cause == "storage", f"root was {d.root_cause}"
    assert d.confidence >= 0.9
    assert set(d.failing) == {"api", "db", "feature-store", "recommender", "storage"}


def test_recovery_resolves_the_cascade():
    """Restarting the root heals the dependents (they were never themselves broken)."""
    w = World()
    w.inject("storage", "down")
    agent = RecoveryAgent(w, approver="auto-approve-override")
    r = agent.run_incident()
    assert r["resolved"] is True
    assert all(s.healthy for s in w.services.values())


def test_approval_gate_holds_human_required_actions():
    """restart-service is disruptive: without a human, the agent proposes,
    logs, and WAITS. It must not execute."""
    w = World()
    w.inject("db", "down")
    agent = RecoveryAgent(w, approver="human")
    r = agent.run_incident()
    assert r["decision"] == "awaiting-human"
    assert r["resolved"] is False
    assert w.services["db"].healthy is False          # untouched — the gate held
    # ...and the audit trail proves the agent asked
    decisions = [a for a in w.audit if a["t"] == "approval"]
    assert decisions and decisions[0]["decision"] == "awaiting-human"


def test_deny_all_blocks_everything():
    w = World()
    w.inject("storage", "down")
    agent = RecoveryAgent(w, approver="deny-all")
    r = agent.run_incident()
    assert r["decision"] == "denied"
    assert w.services["storage"].healthy is False


def test_duplicate_actions_suppressed():
    """The retry storm: the same action executes once; the retry is a no-op."""
    w = World()
    w.inject("db", "down")
    agent = RecoveryAgent(w, approver="auto-approve-override")
    d = agent.diagnose()
    p = agent.propose(d)
    first = agent.execute(p["proposal"])
    second = agent.execute(p["proposal"])             # the duplicate
    assert first["outcome"] == "executed"
    assert second["outcome"] == "duplicate-suppressed"
    dupes = [a for a in w.audit if a.get("outcome") == "duplicate-suppressed"]
    assert len(dupes) == 1


def test_safe_stop_blocks_low_confidence_disruptive_action():
    """A starved diagnosis (budget exhausted) proposes on a hunch — and the
    executor refuses: disruptive + low confidence = blocked, escalate instead."""
    w = World()
    w.inject("db", "down")
    agent = RecoveryAgent(w, approver="auto-approve-override", max_hypotheses=0)
    d = agent.diagnose()
    assert d.confidence < 0.5
    p = agent.propose(d)
    out = agent.execute(p["proposal"])
    assert out["outcome"] == "blocked-low-confidence"
    assert w.services["db"].healthy is False          # nothing was touched


def test_hangs_surface_as_bounded_timeouts():
    """A hanging service returns a timeout error, never an infinite wait."""
    w = World()
    w.inject("cache", "hang")
    r = w.call("cache", timeout_s=2.0)
    assert r["ok"] is False and r["error"] == "timeout"


def test_audit_trail_is_complete_and_sequenced():
    """Every step leaves evidence: agent_start, diagnosis, proposal, approval,
    execute, verify — append-only with sequence numbers."""
    w = World()
    w.inject("storage", "down")
    agent = RecoveryAgent(w, approver="auto-approve-override")
    agent.run_incident()
    kinds = [a["t"] for a in w.audit]
    for expected in ("agent_start", "diagnosis", "proposal", "approval", "execute", "verify"):
        assert expected in kinds, f"missing audit entry: {expected}"
    seqs = [a["seq"] for a in w.audit]
    assert seqs == sorted(seqs) and len(set(seqs)) == len(seqs)


def test_run_artifact_shape():
    art = run()
    for section in ("correlated_incident", "timeout_incident", "governed_incident",
                    "idempotent_incident", "safe_stop_incident", "audit_shape"):
        assert section in art
    assert art["correlated_incident"]["resolved"] is True
    assert art["governed_incident"]["decision"] == "awaiting-human"
    assert art["idempotent_incident"]["first"] == "executed"
    assert art["idempotent_incident"]["second"] == "duplicate-suppressed"
    assert art["safe_stop_incident"]["outcome"] == "blocked-low-confidence"
