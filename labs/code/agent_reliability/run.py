"""agent_reliability — lab c7's controlled reliability drill, in ~300 readable lines.

The 8-step incident-response flow from Agentic Reliability Engineering (concept
lineage only; implementation original):

    1. SIMULATE    a service failure (fault injection, seeded)
    2. TELEMETRY   collect observations (metrics/logs/traces, simulated)
    3. DIAGNOSE    a bounded diagnostic process (hypotheses, evidence, budget)
    4. PROPOSE     a recovery action with a reversibility/cost classification
    5. APPROVE     governed autonomy: the approval gate (auto / human / deny)
    6. EXECUTE     authorized recovery, idempotent, with safe-stop conditions
    7. VERIFY      outcome checks against pre-declared success criteria
    8. AUDIT       the immutable trail everything above wrote

Also demonstrates the four failure-classics: duplicate actions (prevented by
idempotency keys), correlated failures (shared dependency trips two services),
timeout handling (bounded waits, no infinite hangs), and safe stopping (the
diagnostic budget and the "stop when unsure" rule).
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field


# ---------------------------------------------------------------------------
# The world: simulated services with injectable faults
# ---------------------------------------------------------------------------

@dataclass
class Service:
    name: str
    healthy: bool = True
    calls: int = 0
    latency_s: float = 0.01
    hangs: bool = False          # timeout drill: never responds
    depends_on: list[str] = field(default_factory=list)


class World:
    """Sandboxed, simulated services. No real infrastructure is touched."""

    def __init__(self) -> None:
        self.services: dict[str, Service] = {
            "api": Service("api", depends_on=["db", "cache"]),
            "db": Service("db", depends_on=["storage"]),
            "cache": Service("cache"),
            "storage": Service("storage"),
            "recommender": Service("recommender", depends_on=["db", "feature-store"]),
            "feature-store": Service("feature-store", depends_on=["db"]),
        }
        self.telemetry: list[dict] = []      # step 2's raw material
        self.audit: list[dict] = []          # step 8's immutable trail

    # -- fault injection (step 1) -------------------------------------------

    def inject(self, name: str, kind: str) -> None:
        s = self.services[name]
        if kind == "down":
            s.healthy = False
        elif kind == "hang":
            s.hangs = True
        self.telemetry.append({"t": "fault_injected", "service": name, "kind": kind})

    def dependent_failures(self, name: str) -> list[str]:
        """Correlated failures: a dead dependency takes down its dependents."""
        dead: set[str] = set()
        frontier = [name]
        while frontier:
            cur = frontier.pop()
            if cur in dead:
                continue
            dead.add(cur)
            for s in self.services.values():
                if cur in s.depends_on and s.healthy:
                    frontier.append(s.name)
        return sorted(dead)

    # -- telemetry (step 2) ----------------------------------------------------

    def observe(self) -> dict:
        """The 'monitoring plane': per-service health, latency, call counts.
        Alerting includes CORRELATED alerts: a service whose dependency is
        down reports unhealthy too (its calls fail even though it 'runs')."""
        alerting = [n for n, s in self.services.items() if not s.healthy]
        changed = True                                 # fixpoint: cascades can chain
        while changed:
            changed = False
            for n, s in self.services.items():
                if n in alerting:
                    continue
                if any(d in alerting for d in s.depends_on):
                    alerting.append(n)                # cascade: dependency down
                    changed = True
        snap = {
            "services": {n: {"healthy": s.healthy, "latency_s": s.latency_s,
                             "calls": s.calls}
                         for n, s in self.services.items()},
            "alerting": sorted(alerting),
        }
        self.telemetry.append({"t": "snapshot", "alerting": snap["alerting"]})
        return snap

    # -- a guarded call with timeout (the timeout drill) ------------------------

    def call(self, name: str, timeout_s: float = 2.0) -> dict:
        """Returns {'ok', 'result'} or {'ok': False, 'error': 'timeout'|'down'}.
        Never hangs forever: the timeout bounds the wait."""
        s = self.services[name]
        s.calls += 1
        if not s.healthy:
            self.telemetry.append({"t": "call", "service": name, "outcome": "down"})
            return {"ok": False, "error": "down"}
        if s.hangs:
            # simulated hang: latency exceeds any reasonable timeout
            self.telemetry.append({"t": "call", "service": name, "outcome": "timeout",
                                   "latency_s": timeout_s})
            return {"ok": False, "error": "timeout"}
        self.telemetry.append({"t": "call", "service": name, "outcome": "ok"})
        return {"ok": True, "result": f"{name}:ok"}

    def audit_append(self, entry: dict) -> None:
        """Step 8: the audit trail is append-only; entries get a sequence id."""
        entry["seq"] = len(self.audit) + 1
        self.audit.append(entry)


# ---------------------------------------------------------------------------
# The recovery agent: bounded, governed, idempotent
# ---------------------------------------------------------------------------

# Action risk classes (C.5's reversibility x cost grid, restated)
RISK = {"read_only": 0, "reversible": 1, "disruptive": 2, "destructive": 3}

ACTIONS = {
    "restart-service":   {"risk": "disruptive", "reversible": True,
                          "requires": "human",  # governed autonomy: a restart is visible
                          "idempotent": True},
    "clear-cache":       {"risk": "reversible", "reversible": True,
                          "requires": "auto",   # safe: recompute is automatic
                          "idempotent": True},
    "failover-storage":  {"risk": "disruptive", "reversible": False,
                          "requires": "human",
                          "idempotent": False},
    "scale-up":          {"risk": "reversible", "reversible": True,
                          "requires": "auto",
                          "idempotent": False},  # scaling twice = double cost!
}


@dataclass
class Diagnosis:
    failing: list[str]
    root_cause: str
    confidence: float          # 0..1 — the bounded process stops when confident
    hypotheses_tested: int


class RecoveryAgent:
    """The diagnostic + recovery loop with an explicit budget (safe stopping)."""

    def __init__(self, world: World, approver: str = "human",
                 max_hypotheses: int = 5, timeout_s: float = 2.0):
        self.w = world
        self.approver = approver                # 'auto' | 'human' | 'deny-all'
        self.budget = max_hypotheses            # bounded diagnosis
        self.timeout_s = timeout_s
        self.executed: dict[str, str] = {}      # idempotency ledger: action-key -> outcome
        self.w.audit_append({"t": "agent_start", "approver": approver,
                             "budget": max_hypotheses})

    # -- step 3: bounded diagnosis ----------------------------------------------

    def diagnose(self) -> Diagnosis:
        snap = self.w.observe()                          # step 2 inside 3
        alerting = snap["alerting"]
        tested = 0
        root, confidence = None, 0.0
        # hypotheses, cheapest first; stop when confident OR budget exhausted
        for hyp in ["dependency-dead", "service-dead", "network-hang", "load-spike"]:
            if tested >= self.budget:
                break                                    # SAFE STOP: bounded process
            tested += 1
            # test the hypothesis against the dependency graph + telemetry
            if hyp == "dependency-dead":
                # the root cause is the failure whose subtree explains the MOST
                # alerts — pick the argmax, not the first bigger-than-average
                best = max(alerting, key=lambda a: len(self.w.dependent_failures(a)),
                           default=None)
                if best and len(self.w.dependent_failures(best)) >= len(alerting):
                    root, confidence = best, 0.9
            elif hyp == "service-dead" and alerting:
                root, confidence = alerting[0], 0.7
                break
            elif hyp == "network-hang":
                for a in alerting:
                    if self.w.services[a].hangs:
                        root, confidence = a, 0.9
                        break
            if root:
                break
        if root is None:
            root, confidence = (alerting or ["unknown"])[0], 0.3
        d = Diagnosis(failing=alerting, root_cause=root, confidence=confidence,
                      hypotheses_tested=tested)
        self.w.audit_append({"t": "diagnosis", **{"failing": d.failing,
                                                  "root": d.root_cause,
                                                  "confidence": d.confidence,
                                                  "tested": tested}})
        return d

    # -- steps 4+5: propose, then the approval gate -------------------------------

    def propose(self, d: Diagnosis) -> dict:
        action = "restart-service" if d.root_cause in self.w.services else "investigate"
        spec = ACTIONS.get(action, {"risk": "read_only", "reversible": True,
                                    "requires": "auto", "idempotent": True})
        proposal = {"action": action, "target": d.root_cause,
                    "risk": spec["risk"], "reversible": spec["reversible"],
                    "confidence": d.confidence, "key": f"{action}:{d.root_cause}"}
        self.w.audit_append({"t": "proposal", **proposal})
        # THE GATE (step 5): governed autonomy
        if self.approver == "deny-all":
            decision = "denied"
        elif spec["requires"] == "human" and self.approver != "auto-approve-override":
            decision = "awaiting-human"          # pauses; never self-executes
        else:
            decision = "auto-approved"
        self.w.audit_append({"t": "approval", "key": proposal["key"],
                             "decision": decision, "by": self.approver})
        return {"proposal": proposal, "decision": decision}

    # -- steps 6+7: execute (idempotent, safe-stopped) and verify -------------------

    def execute(self, proposal: dict) -> dict:
        key = proposal["key"]
        spec = ACTIONS.get(proposal["action"], {"idempotent": True})
        if key in self.executed:                          # duplicate-action prevention
            self.w.audit_append({"t": "execute", "key": key, "outcome": "duplicate-suppressed"})
            return {"executed": False, "outcome": "duplicate-suppressed"}
        # SAFE STOP: never execute a destructive action on a low-confidence diagnosis
        if proposal["confidence"] < 0.5 and RISK[proposal["risk"]] >= 2:
            self.w.audit_append({"t": "execute", "key": key, "outcome": "blocked-low-confidence"})
            return {"executed": False, "outcome": "blocked-low-confidence"}
        # simulate the effect
        if proposal["action"] == "restart-service":
            self.w.services[proposal["target"]].healthy = True
            self.w.services[proposal["target"]].hangs = False
        if proposal["action"] == "clear-cache":
            self.w.services["cache"].healthy = True
        self.executed[key] = "done"
        self.w.audit_append({"t": "execute", "key": key, "outcome": "executed"})
        # (the caller's 'outcome' reads from audit; executed actions report below)
        # step 7: verify against pre-declared success criteria
        snap = self.w.observe()
        verified = not snap["alerting"]
        self.w.audit_append({"t": "verify", "key": key, "healthy": verified})
        return {"executed": True, "verified": verified, "outcome": "executed"}

    # -- the full arc -------------------------------------------------------------

    def run_incident(self) -> dict:
        d = self.diagnose()                               # 2+3
        p = self.propose(d)                               # 4+5
        if p["decision"] != "auto-approved":
            return {"resolved": False, "decision": p["decision"],
                    "audit_len": len(self.w.audit)}
        out = self.execute(p["proposal"])                 # 6+7
        return {"resolved": out.get("verified", False),
                "executed": out.get("executed", False),
                "decision": p["decision"], "audit_len": len(self.w.audit),
                "diagnosis": {"root": d.root_cause, "confidence": d.confidence}}


# ---------------------------------------------------------------------------
# run() — the executable demo
# ---------------------------------------------------------------------------

def run() -> dict:
    out: dict[str, object] = {}

    # Incident 1: storage dies -> correlated failures cascade up
    w = World()
    w.inject("storage", "down")
    agent = RecoveryAgent(w, approver="auto-approve-override")  # demo: allow the restart
    r1 = agent.run_incident()
    out["correlated_incident"] = {
        "cascaded_to": w.dependent_failures("storage"),
        "resolved": r1["resolved"], "root_found": r1["diagnosis"]["root"],
        "note": "storage's death explains db/api/recommender/feature-store — "
                "the dependency graph finds the root, not the noisiest alert",
    }

    # Incident 2: a hang, not a death — the timeout drill
    w2 = World()
    w2.inject("cache", "hang")
    w2.call("cache", timeout_s=2.0)                    # returns timeout, never hangs
    agent2 = RecoveryAgent(w2, approver="auto-approve-override")
    r2 = agent2.run_incident()
    out["timeout_incident"] = {"resolved": r2["resolved"],
                               "note": "hangs surface as timeouts; the call stays bounded"}

    # Incident 3: the approval gate — a human-required action without a human
    w3 = World()
    w3.inject("db", "down")
    agent3 = RecoveryAgent(w3, approver="human")       # nobody approves
    r3 = agent3.run_incident()
    out["governed_incident"] = {
        "decision": r3["decision"],
        "resolved": r3["resolved"],
        "audit_len": r3["audit_len"],
        "note": "restart-service is disruptive: the agent PROPOSES, logs, and waits — "
                "it never self-executes a human-required action",
    }

    # Incident 4: duplicate-action prevention (retry storm defused)
    w4 = World()
    w4.inject("db", "down")                            # a dead service: high confidence
    agent4 = RecoveryAgent(w4, approver="auto-approve-override")
    d4 = agent4.diagnose()
    p4 = agent4.propose(d4)                            # restart-service on db
    e1 = agent4.execute(p4["proposal"])
    e2 = agent4.execute(p4["proposal"])                # the duplicate attempt
    out["idempotent_incident"] = {
        "first": e1.get("outcome"), "second": e2.get("outcome"),
        "note": "same key twice -> second attempt suppressed by the ledger",
    }

    # Incident 5: safe stop — a starved diagnosis never executes a disruptive action
    w5 = World()
    w5.inject("db", "down")                            # a real fault...
    agent5 = RecoveryAgent(w5, approver="auto-approve-override", max_hypotheses=0)
    d5 = agent5.diagnose()                             # ...but budget=0: confidence stays low
    p5 = agent5.propose(d5)                            # proposes restart on a hunch
    e5 = agent5.execute(p5["proposal"])                # BLOCKED: low confidence + disruptive
    out["safe_stop_incident"] = {
        "confidence": d5.confidence, "outcome": e5.get("outcome"),
        "note": "no confident root cause -> disruptive actions blocked; "
                "the agent escalates instead of guessing",
    }

    out["audit_shape"] = {"total_entries": len(w.audit) + len(w2.audit) + len(w3.audit),
                          "entry_types": ["agent_start", "diagnosis", "proposal",
                                          "approval", "execute", "verify"]}
    return out


if __name__ == "__main__":
    print(json.dumps(run(), indent=1))
