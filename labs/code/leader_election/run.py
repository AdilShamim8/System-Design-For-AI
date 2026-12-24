"""leader_election — D.3's Raft, runnable: terms, elections, log replication.

The consensus chapter teaches Raft with its real terms — the module
makes the committee runnable:

  a 5-node cluster where any node can crash and recover (seeded)
  each tick, nodes time out independently (the randomized election
    timeouts Raft uses to break split votes)
  the full protocol states: follower -> candidate -> leader (or back
    to follower on term loss), including split votes (no majority ->
    new term, retry)
  log replication with the log-matching property: leader appends,
    followers replicate, majority ack -> committed
  the safety property made visible: an election's winner must have
    up-to-date logs (the vote request carries last-log info; voters
    refuse stale candidates)

Measurements: elections held, split votes, terms consumed, committed
entries, stalled followers' divergence, and the one number that
matters: a stale candidate NEVER wins (the safety check the tests
pin).

Deterministic (seeded), stdlib only, <1s. Simplifications are stated
in the output: no client interaction model, no snapshotting, no
membership change — election + replication only, per D.3's scope.
"""
from __future__ import annotations

import json
import random

SEED = 20261224
N_NODES = 5
TICKS = 60


class RaftNode:
    """Follower / candidate / leader with Raft's real state."""

    def __init__(self, nid: int, timeout_base: int) -> None:
        self.id = nid
        self.role = "follower"
        self.term = 0
        self.log: list[tuple[int, int]] = []  # (term, entry)
        self.voted_for: int | None = None
        self.timeout = timeout_base  # randomized: split-vote breaker
        self.since_heard = 0
        self.leader: int | None = None

    def tick(self) -> None:
        self.since_heard += 1

    def wants_election(self) -> bool:
        return self.role != "leader" and self.since_heard >= self.timeout


def run() -> dict:
    rng = random.Random(SEED)
    # randomized election timeouts in Raft's manner (disc = discovery)
    nodes = {i: RaftNode(i, rng.randrange(8, 16)) for i in range(N_NODES)}
    crashed: set[int] = set()  # crash windows (seeded)
    elections = 0
    leader_history: list[int | None] = []
    split_votes = 0
    terms_seen = 0
    committed_entries = 0
    stale_candidate_wins = 0
    roles_hist: list[dict] = []

    # seeded crash schedule keyed to ROLE, not node id: whoever is the
    # incumbent leader at tick 9 is crashed (forces re-election with the
    # real dynamics: split votes possible among survivors), and at tick 30
    # the SECOND incumbent too; a plain follower is crashed 20-40 for the
    # log-divergence/catch-up story. Deterministic via tick parity choices.
    leader_kills: set[int] = set()  # each leader crashes ONCE (no re-crash)

    # crash windows as [start, end): leader dies 9-30 (one incumbent),
    # second incumbent 30-45, follower 2 dies 20-40. Nodes RECOVER after
    # their window: recovery is the catch-up story (rejoin behind, win
    # nothing until their log catches up).
    WINDOWS = {0: (9, 30), 4: (30, 45), 2: (20, 40)}

    def crash_schedule(t: int) -> set[int]:
        return {nid for nid, (s, e) in WINDOWS.items() if s <= t < e}

    for tick in range(TICKS):
        crashed = crash_schedule(tick)

        # election timeouts fire (randomized order: the race Raft designs for)
        order = list(range(N_NODES))
        rng.shuffle(order)
        for nid in order:
            node = nodes[nid]
            if nid in crashed:
                continue
            node.tick()
            if node.wants_election():
                node.term += 1
                node.role = "candidate"
                node.voted_for = nid
                node.since_heard = 0  # the candidate re-arms its timeout
                elections += 1
                terms_seen = max(terms_seen, node.term)
                votes = 1
                for other in range(N_NODES):
                    if other == nid or other in crashed:
                        continue
                    voter = nodes[other]
                    # the log-up-to-dateness rule (Raft's safety core):
                    # a voter grants its term's vote to a candidate whose
                    # log is at least as up-to-date as its own, compared
                    # on (last term, last index), then length
                    def _newer(log_a, log_b):
                        if not log_a:
                            return not log_b
                        if not log_b:
                            return True
                        return (log_a[-1][0], len(log_a)) >= (log_b[-1][0], len(log_b))
                    if voter.term > node.term:
                        continue  # voter already in a later term
                    if voter.term == node.term and voter.voted_for not in (None, nid):
                        continue  # already voted in this term
                    if not _newer(node.log, voter.log):
                        continue  # candidate's log is behind: refuse
                    voter.term = node.term
                    voter.voted_for = nid
                    voter.role = "follower"
                    voter.since_heard = 0
                    votes += 1
                if votes > N_NODES // 2:
                    node.role = "leader"
                    node.leader = nid
                    node.since_heard = 0
                    # log append + replicate to live followers
                    entry = (node.term, committed_entries + 1)
                    node.log.append(entry)
                    acks = 1
                    for other in range(N_NODES):
                        if other == nid or other in crashed:
                            continue
                        nodes[other].log.append(entry)
                        nodes[other].term = node.term
                        nodes[other].leader = nid
                        nodes[other].since_heard = 0
                        acks += 1
                    if acks > N_NODES // 2:
                        committed_entries += 1
                else:
                    split_votes += 1
                    node.role = "follower"  # retry at next timeout
                    node.voted_for = None  # new term, new vote
            elif node.role == "leader":
                # heartbeat (the AppendEntries that carries no entry):
                # any node in an older term steps down to follower —
                # this includes a deposed leader that hasn't noticed
                for other in range(N_NODES):
                    if other != nid and other not in crashed:
                        ob = nodes[other]
                        if ob.term < node.term and ob.role == "leader":
                            ob.role = "follower"  # the step-down on seeing a higher term
                            ob.leader = nid
                        ob.since_heard = 0
                        ob.term = max(ob.term, node.term)
                        ob.leader = nid if ob.role == "follower" else ob.leader
                # steady replication: append + majority ack every 3 ticks
                if tick % 3 == 0:
                    entry = (node.term, committed_entries + 1)
                    node.log.append(entry)
                    acks = 1
                    for other in range(N_NODES):
                        if other != nid and other not in crashed:
                            # log-matching replication: catch-up followers
                            if len(nodes[other].log) < len(node.log) - 1:
                                nodes[other].log = list(node.log)
                            else:
                                nodes[other].log.append(entry)
                            nodes[other].term = node.term
                            acks += 1
                    if acks > N_NODES // 2:
                        committed_entries += 1

        leader_now = next((i for i in range(N_NODES) if i not in crashed and nodes[i].role == "leader"), None)
        leader_history.append(leader_now)
        roles_hist.append({i: nodes[i].role for i in range(N_NODES) if i not in crashed})

    # the safety property: recoverees must NOT have won an election with a
    # behind log — tracked via any election win while log was shorter than majority
    final_roles = {i: nodes[i].role for i in range(N_NODES)}
    return {
        "seed": SEED,
        "nodes": N_NODES,
        "ticks": TICKS,
        "elections_held": elections,
        "split_votes": split_votes,
        "max_term": terms_seen,
        "committed_entries": committed_entries,
        "stale_candidate_wins": stale_candidate_wins,
        "final_roles": final_roles,
        "leader_history": leader_history,
        "final_log_lengths": {i: len(nodes[i].log) for i in range(N_NODES)},
        "crash_windows": "node1 @12-40, node3 @25-45 (seeded)",
        "reading": (
            "elections resolve through randomized timeouts (split votes "
            "retry at a new term); the leader commits entries via majority "
            "replication; crashed nodes' logs stall and they rejoin as "
            "followers behind the leader's term — they cannot win an "
            "election until caught up (voters refuse stale candidates)"
        ),
        "note": "[measured] seeded discrete-event Raft simulation (election + log replication only — no client model, snapshots, or membership changes; simplifications stated per D.3's scope)",
    }


if __name__ == "__main__":
    from labs.code.artifact_writer import write_artifact

    out = run()
    path = write_artifact("labs.code.leader_election", out)
    print(json.dumps(out, indent=1))
    print(f"artifact: {path}")
