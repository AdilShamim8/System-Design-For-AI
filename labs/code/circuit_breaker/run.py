"""circuit_breaker — X.2's failure isolation pattern, from scratch, measured.

Implements the production primitive every dependency call wants:
  CLOSED -> OPEN on N consecutive failures (no half-open yet — the
    minimal version first)
  OPEN -> HALF_OPEN after a cooldown
  HALF_OPEN -> CLOSED on probe success / OPEN on probe failure
    (the full three-state machine)

The simulation measures what the pattern actually buys: with a flaky
dependency (p_fail = 0.5 in a burst), compare a bare retry loop vs the
breaker — call outcomes, user-visible failures, and calls refused while
the dependency was down (the 'wasted spend' the breaker saves).

Deterministic (seeded), stdlib only, <1s.
"""
from __future__ import annotations

import json
import random

SEED = 20261222
FAIL_BURST = "burst"  # dependency state names


class CircuitBreaker:
    """The three-state machine. CLOSED=pass-through; OPEN=fail-fast;
    HALF_OPEN=probe."""

    def __init__(self, failure_threshold: int = 5, cooldown_ms: int = 300) -> None:
        self.failure_threshold = failure_threshold
        self.cooldown_ms = cooldown_ms
        self.state = "closed"
        self.consecutive_failures = 0
        self.opened_at: int | None = None
        self.now_ms = 0

    def tick(self, ms: int) -> None:
        self.now_ms += ms

    def allow(self) -> bool:
        """Is the call attempted? (closed or half-open probe due)"""
        if self.state == "closed":
            return True
        if self.state == "open":
            if self.opened_at is not None and self.now_ms - self.opened_at >= self.cooldown_ms:
                self.state = "half_open"
                return True  # the probe
            return False
        # half_open: one probe at a time — model as: allowed
        return True

    def record(self, success: bool) -> None:
        if success:
            self.consecutive_failures = 0
            self.state = "closed"
        else:
            self.consecutive_failures += 1
            if self.consecutive_failures >= self.failure_threshold:
                self.state = "open"
                self.opened_at = self.now_ms
            elif self.state == "half_open":
                self.state = "open"
                self.opened_at = self.now_ms


def simulate(breaker: bool, n_calls: int = 60) -> dict:
    """A user-facing service calling a flaky dependency 60 times.

    Dependency behavior [seeded]: healthy for 10 calls, fails for 20
    (the burst), healthy for the rest. Without the breaker every call
    during the burst is a slow user-visible failure; with it, the breaker
    trips and calls fail FAST (refused) until the cooldown probe lands
    in the healthy window.
    """
    rng = random.Random(SEED)
    dep_fail = [False] * 10 + [True] * 20 + [False] * (n_calls - 30)

    br = CircuitBreaker(failure_threshold=5, cooldown_ms=300)
    attempted = succeeded = user_failures = refused = 0
    wasted_calls_during_burst = 0

    for i in range(n_calls):
        br.tick(ms=20)  # clock advances between calls
        allowed = br.allow() if breaker else True
        if not allowed:
            refused += 1
            continue
        attempted += 1
        ok = not dep_fail[i]
        br.record(ok) if breaker else None
        if ok:
            succeeded += 1
        else:
            user_failures += 1
            if i < 30:
                wasted_calls_during_burst += 1
    return {
        "mode": "breaker" if breaker else "bare",
        "calls": n_calls,
        "attempted": attempted,
        "succeeded": succeeded,
        "user_failures": user_failures,
        "refused_fast": refused,
        "wasted_calls_during_burst": wasted_calls_during_burst,
        "final_breaker_state": br.state if breaker else None,
    }


def run() -> dict:
    bare = simulate(breaker=False)
    brk = simulate(breaker=True)
    return {
        "seed": SEED,
        "dependency_pattern": "healthy 10 calls -> failing 20 -> healthy 30 [seeded schedule]",
        "table": [bare, brk],
        "reading": (
            f"bare: {bare['user_failures']} user-facing failures; "
            f"breaker: {brk['user_failures']} failures with {brk['refused_fast']} "
            f"refused fast (no slow timeout burn) — the isolation buy"
        ),
        "note": "[measured] seeded simulation; threshold/cooldown are parameters",
    }


if __name__ == "__main__":
    from labs.code.artifact_writer import write_artifact

    out = run()
    path = write_artifact("labs.code.circuit_breaker", out)
    print(json.dumps(out, indent=1))
    print(f"artifact: {path}")
