"""timeout_retry — X.2's retry discipline, measured: jitter is not optional.

The production chapters teach "retry with exponential backoff AND
jitter"; the *why* is thundering-herd sync. This module measures it:

  a flaky dependency recovers at a known moment; N concurrent clients
  that all started together retry until success
  policy A: fixed immediate retry (no backoff) — synchronized pile-ons
  policy B: exponential backoff, NO jitter — still synchronized (the
    1-2-4-8 ladder aligns)
  policy C: exponential + FULL jitter (each delay uniform in [0, 2^k])
    — desynchronized

  measurements: total attempts, dependency load peaks per time-slot,
  time-to-recovery for the LAST client (the tail), and the synchronized
  pile-on count (attempts landing in the same slot).

Deterministic (seeded), stdlib only, <1s.
"""
from __future__ import annotations

import json
import random

SEED = 20261222
N_CLIENTS = 40
DEP_DOWN_UNTIL = 3  # the dependency recovers at slot 3


def simulate(policy: str, n_clients: int = N_CLIENTS, max_attempts: int = 8) -> dict:
    """Each client retries until the dependency answers. The dependency
    fails every attempt before slot DEP_DOWN_UNTIL."""
    rng = random.Random(SEED)
    attempts_per_client = []
    load_per_slot: dict[int, int] = {}
    success_slot: list[int] = []
    for c in range(n_clients):
        delay = 0.0
        for attempt in range(max_attempts):
            slot = int(delay)
            load_per_slot[slot] = load_per_slot.get(slot, 0) + 1
            if slot >= DEP_DOWN_UNTIL:
                success_slot.append(slot)
                attempts_per_client.append(attempt + 1)
                break
            # schedule the retry
            if policy == "fixed":
                delay += 1.0  # immediate-ish fixed retry
            elif policy == "backoff":
                delay += min(2 ** attempt, 32)
            else:  # full jitter
                delay += rng.uniform(0, min(2 ** attempt, 32))
        else:
            success_slot.append(-1)
            attempts_per_client.append(max_attempts)

    piled_on = 0
    for slot, count in load_per_slot.items():
        if slot >= DEP_DOWN_UNTIL and count > 1:
            piled_on += count - 1  # clients hitting a recovered dep together
    tail = max(s for s in success_slot if s >= 0)
    return {
        "policy": policy,
        "clients": n_clients,
        "total_attempts": sum(attempts_per_client),
        "load_per_slot": {str(k): v for k, v in sorted(load_per_slot.items())},
        "max_load_slot": max(load_per_slot.values()),
        "synchronized_pile_ons": piled_on,
        "last_client_success_slot": tail,
        "never_succeeded": success_slot.count(-1),
    }


def run() -> dict:
    rows = [simulate(p) for p in ("fixed", "backoff", "backoff_jitter")]
    return {
        "seed": SEED,
        "setup": f"{N_CLIENTS} clients retry a dependency that recovers at slot {DEP_DOWN_UNTIL}",
        "table": rows,
        "reading": (
            "no-jitter backoff still synchronizes (aligned 1-2-4-8 ladders hit the "
            "recovered dependency in the same slot); full jitter spreads first-success "
            "across slots — the measured case for 'jitter is not optional'"
        ),
        "note": "[measured] seeded discrete-event retry simulation",
    }


if __name__ == "__main__":
    from labs.code.artifact_writer import write_artifact

    out = run()
    path = write_artifact("labs.code.timeout_retry", out)
    print(json.dumps(out, indent=1))
    print(f"artifact: {path}")
