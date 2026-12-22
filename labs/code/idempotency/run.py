"""idempotency — C.7/Q-AG-17's exactly-once effect accounting, from scratch.

The durable-execution chapter's core claim is "replay, not re-execution —
and every side effect carries an idempotency key." This module makes the
claim runnable and MEASURED:

  a deterministic "tool" whose side effects are counted
  a retry storm: 100 episodes x a crash-retry loop, each retry
    re-delivering the same request
  three strategies, one measurement:
    no key        — every retry re-executes (duplicate effects)
    key, in-memory ledger — duplicates suppressed within the process
    key + durable ledger  — duplicates suppressed ACROSS restarts
    (simulated by clearing the in-memory ledger between crash cycles)

Outputs the effect counts per strategy; the gap between rows 1 and 3 is
the exactly-once guarantee, in units of "duplicate sends avoided".

Deterministic (seeded), stdlib only, <1s.
"""
from __future__ import annotations

import json
import random

SEED = 20261222


class EffectLedger:
    """The idempotency mechanism itself: key -> committed effect."""

    def __init__(self) -> None:
        self.seen: set[str] = set()
        self.effects: list[str] = []

    def execute(self, key: str, effect: str) -> bool:
        """Returns True if the effect ACTUALLY landed (first execution);
        False if a duplicate was suppressed."""
        if key in self.seen:
            return False
        self.seen.add(key)
        self.effects.append(effect)
        return True


def simulate(
    strategy: str,
    n_episodes: int = 100,
    retries_per_episode: int = 3,
) -> dict:
    """One policy under a crash-retry storm.

    Episode shape (C.7's "pod restart mid-episode" from Q-AG-17):
    the step attempts delivery; a crash lands somewhere in the retry
    window; retries re-issue the same request with the SAME intent.
    """
    rng = random.Random(SEED)
    durable = EffectLedger()
    memory = EffectLedger()
    effects_landed = 0
    duplicates_suppressed = 0
    duplicate_effects = 0
    crashed = 0

    for ep in range(n_episodes):
        intent = f"episode-{ep}:step-7:send-email"
        attempts = 1 + retries_per_episode  # 1 try + retries after "crash"
        did_crash = rng.random() < 0.5  # ambiguity: did the effect land?
        crashed += did_crash
        for attempt in range(attempts):
            if strategy == "none":
                # no key: every attempt re-executes
                if attempt == 0 or (did_crash and attempt > 0):
                    effects_landed += 1 if attempt == 0 else 0
                    duplicate_effects += 0 if attempt == 0 else 1
            elif strategy == "memory":
                # in-process ledger: suppressed within the process, but a
                # restart (did_crash) wipes it -> the retry re-executes
                if did_crash and attempt == 1:
                    memory = EffectLedger()  # the restart: ledger gone
                if memory.execute(intent, intent):
                    effects_landed += 1
                else:
                    duplicates_suppressed += 1
            elif strategy == "durable":
                # ledger survives the restart: duplicates suppressed
                if durable.execute(intent, intent):
                    effects_landed += 1
                else:
                    duplicates_suppressed += 1
    total_requests = n_episodes * (1 + retries_per_episode)
    return {
        "strategy": strategy,
        "episodes": n_episodes,
        "requests_issued": total_requests,
        "intended_effects": n_episodes,  # one send per episode was wanted
        "effects_landed": effects_landed,
        "duplicate_effects": duplicate_effects,
        "duplicates_suppressed": duplicates_suppressed,
        "net_effects": effects_landed + duplicate_effects,
    }


def run() -> dict:
    rows = [simulate(s) for s in ("none", "memory", "durable")]
    return {
        "seed": SEED,
        "table": rows,
        "reading": (
            "intended = 100 sends; the 'none' row re-executes on retries, "
            "'memory' suppresses within a process but loses the ledger on "
            "restart, 'durable' holds exactly-once EFFECT at the ledger"
        ),
        "note": "[measured] seeded simulation; effect = one counted send",
    }


if __name__ == "__main__":
    from labs.code.artifact_writer import write_artifact

    out = run()
    path = write_artifact("labs.code.idempotency", out)
    print(json.dumps(out, indent=1))
    print(f"artifact: {path}")
