# 16 — The Governed Recovery Agent: An Incident, End to End

*The substrate under lab c7 — the 8-step arc from fault to audited recovery.*

```mermaid
flowchart TB
    FAULT{{"fault injected<br/>(service down / hang)"}}
    subgraph ARC["the 8-step recovery arc"]
        T2["2. TELEMETRY<br/>observe(): alerts cascade<br/>transitively (fixpoint)"]
        T3["3. DIAGNOSE (bounded)<br/>hypotheses cheapest-first;<br/>root = argmax explanatory power;<br/>budget bounds the search"]
        T4["4. PROPOSE<br/>action + risk class<br/>read_only→reversible→disruptive→destructive<br/>+ idempotency key"]
        GATE{"5. APPROVE — the gate"}
        T6["6. EXECUTE (guarded)<br/>idempotency ledger kills dupes;<br/>safe stop: conf<0.5 + disruptive = BLOCKED"]
        T7["7. VERIFY<br/>re-observe; success = zero alerts"]
    end
    AUDIT[("8. AUDIT — append-only, sequenced<br/>agent_start · diagnosis · proposal ·<br/>approval · execute · verify")]
    HUMAN["human approver"]
    FAULT --> T2 --> T3 --> T4 --> GATE
    GATE -->|"human-required (disruptive+)"| HUMAN
    HUMAN -->|"approve / deny"| GATE
    GATE -->|"auto (reversible, safe)"| T6
    GATE -->|"deny-all"| AUDIT
    T6 --> T7
    T7 -->|"alerts remain → escalate"| HUMAN
    T2 & T3 & T4 & GATE & T6 & T7 -.->|"every step writes evidence"| AUDIT
```

## What the diagram says

**The arc is a pipeline with two exits.** Every incident flows observe → diagnose → propose → gate; the gate either waits for a human (disruptive+), runs (reversible, safe), or stops (denied). Execution is *doubly guarded* — the ledger makes retries no-ops, and the safe stop refuses to act on a guess. Verification re-observes; remaining alerts escalate rather than loop.

**The dashed edges are the point.** Every box writes to the audit trail *as it happens* — not after. If the process dies between proposal and approval, the trail shows an unanswered proposal: the incident's state is reconstructible from the log alone (C.7's durability, applied to operations).

**Root cause = argmax, not first-loudest.** The diagnosis picks the failure whose dependency subtree explains the most alerts — the diagram's `storage` explains five alerts while the noisy `api` explains one. Correlated failures are a *feature* of the search, not a distraction.

## The failure boundaries to narrate

1. **The gate fails open if risk classes are wrong** — misclassify a destructive action as reversible and autonomy is ungoverned. Risk classification is the security surface.
2. **The ledger only helps if keys are stable** — `action:target` survives retries; `action:target:timestamp` does not. Idempotency keys must name the *intent*, not the attempt.
3. **A starved budget silently becomes a guesser** — unless the safe stop exists. Confidence < 0.5 + disruptive = blocked; the agent escalates instead of acting.
4. **Timeouts ≠ downs.** A hang escalates (network, dependency); a restart can't fix a partition. Treating every alert as "restart it" is how recovery agents cause incidents.

**Say it in an interview:** "My recovery agent is governed end to end: correlated-alert diagnosis by argmax explanatory power, risk-classed actions behind a human approval gate, idempotent execution with a safe stop on low confidence, and an append-only audit trail that can replay any incident as prose."
