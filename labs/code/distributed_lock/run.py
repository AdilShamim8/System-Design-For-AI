"""distributed_lock — D-track's mutual exclusion, measured.

Lab d2 and the D.4 log chapter reference distributed locks; the
mechanisms usually get a paragraph. This module runs them:

  a lease lock with expiry: acquire -> hold until TTL or release
  the split-brain scenario: a holder stalls past its TTL; another
    node acquires the lease; BOTH now believe they own it (the
    fencing-token lesson)
  fencing tokens: monotonic token attached to each grant; the
    downstream (a write-through store) REJECTS stale tokens — the
    standard fix, measured as: split-brain writes blocked

  measurements: acquisitions, releases, expired leases,
    split-brain windows, double-writes attempted, double-writes
    blocked (with fencing) vs committed (without).

Deterministic (seeded), stdlib only, <1s. The lock semantics here are
the TTL-lease model (Redis/etcd-style), stated as the chosen model.
"""
from __future__ import annotations

import json
import random

SEED = 20261223
TTL = 10  # ticks


class LeaseLock:
    """TTL lease lock with fencing tokens."""

    def __init__(self) -> None:
        self.holder: str | None = None
        self.expires = 0
        self.fence = 0  # last issued token

    def acquire(self, node: str, now: int) -> int | None:
        """Returns the fencing token, or None if held."""
        if self.holder is None or now >= self.expires:
            self.fence += 1
            self.holder = node
            self.expires = now + TTL
            return self.fence
        return None

    def release(self, node: str, now: int) -> bool:
        if self.holder == node and now < self.expires:
            self.holder = None
            return True
        return False


class FencedStore:
    """A downstream store that validates fencing tokens."""

    def __init__(self) -> None:
        self.last_token = 0
        self.committed: list[tuple[int, int]] = []  # (token, value)

    def write(self, token: int, value: int) -> bool:
        if token < self.last_token:
            return False  # STALE: rejected
        self.last_token = token
        self.committed.append((token, value))
        return True


def simulate(use_fencing: bool) -> dict:
    rng = random.Random(SEED)
    lock = LeaseLock()
    store = FencedStore()
    now = 0
    acquisitions = 0
    split_brain_windows = 0
    double_writes = 0
    blocked = 0
    stale_holds = 0

    node_a_token = None
    node_b_token = None

    for episode in range(40):
        # node A acquires
        t = lock.acquire("A", now)
        if t is not None:
            node_a_token = t
            acquisitions += 1
        # A works, then stalls (seeded: sometimes longer than TTL)
        stall = rng.choice((6, 8, 15, 18))  # the longer half exceeds TTL=10
        if stall > TTL:
            stale_holds += 1
        work_end = now + stall
        # node B tries at TTL exactly: whenever stall > TTL, A's lease
        # has silently expired while A is still mid-work — the overlap
        # that creates split-brain
        b_try = now + TTL
        tb = lock.acquire("B", b_try)
        if tb is not None:
            node_b_token = tb
            acquisitions += 1
            if lock.holder == "B" and node_a_token is not None and b_try < work_end:
                # A still BELIEVES it holds the lock (its stall isn't done)
                split_brain_windows += 1
                # both write — B first (it acquired, wrote promptly),
                # then A wakes from its stall and writes LATE with its
                # stale claim: the fencing check happens downstream
                for token, value in ((node_b_token, episode * 2 + 1),
                                     (node_a_token, episode * 2)):
                    if token is None:
                        continue
                    double_writes += 1
                    if use_fencing:
                        if store.write(token, value):
                            pass
                        else:
                            blocked += 1  # stale token REJECTED downstream
                    else:
                        store.committed.append((token, value))  # corruption in
        now = work_end + 1
        # release attempt by A (likely stale by now — the honest path)
        if lock.holder == "A" and lock.release("A", now):
            pass
        node_a_token = node_b_token = None

    return {
        "mode": "fenced" if use_fencing else "unfenced",
        "episodes": 40,
        "acquisitions": acquisitions,
        "stale_holds": stale_holds,
        "split_brain_windows": split_brain_windows,
        "double_writes": double_writes,
        "blocked_by_fencing": blocked,
        "committed_writes": len(store.committed),
    }


def run() -> dict:
    unfenced = simulate(False)
    fenced = simulate(True)
    return {
        "seed": SEED,
        "ttl": TTL,
        "table": [unfenced, fenced],
        "reading": (
            "TTL leases alone admit split-brain: the stalled holder still "
            "believes it owns the lock and writes with a stale claim; "
            "fencing tokens move the defense downstream — the store "
            "rejects the stale token, and the blocked count is the "
            "corruption that never happened"
        ),
        "note": "[measured] seeded discrete-event lock simulation; TTL-lease model stated",
    }


if __name__ == "__main__":
    from labs.code.artifact_writer import write_artifact

    out = run()
    path = write_artifact("labs.code.distributed_lock", out)
    print(json.dumps(out, indent=1))
    print(f"artifact: {path}")
