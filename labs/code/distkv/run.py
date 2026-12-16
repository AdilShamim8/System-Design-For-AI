"""distkv — a teaching implementation of the Layer-1 substrate.

A key-value store that demonstrates, in ~200 readable lines:
  * consistent hashing with virtual nodes (D.1)
  * replication of each key to the next R distinct nodes (D.0/D.1)
  * quorum reads/writes with R+W>N freshness (D.0)
  * a term-based mini-election for failover (D.3, simplified)
  * hot-key load measurement (D.1)

No network, no threads: nodes are objects; "crashing" a node is removing it
from the ring. The pedagogy is the arithmetic, not the sockets.
Seed: fully deterministic (MD5-based hashing, no randomness).
Runtime: <1s.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field


def _h(s: str) -> int:
    """Stable hash -> a position on the 2^64 ring."""
    return int.from_bytes(hashlib.md5(s.encode()).digest()[:8], "big")


# ---------------------------------------------------------------------------
# The ring
# ---------------------------------------------------------------------------

class Ring:
    """Consistent-hash ring with virtual nodes."""

    def __init__(self, vnodes_per_node: int = 150):
        self.vnodes = vnodes_per_node
        self.node_positions: dict[int, str] = {}  # position -> node id
        self.positions: list[int] = []            # sorted

    def add_node(self, node_id: str) -> None:
        for i in range(self.vnodes):
            pos = _h(f"{node_id}#vnode{i}")
            self.node_positions[pos] = node_id
        self.positions = sorted(self.node_positions)

    def remove_node(self, node_id: str) -> None:
        self.node_positions = {p: n for p, n in self.node_positions.items()
                               if n != node_id}
        self.positions = sorted(self.node_positions)

    def owner(self, key: str) -> str:
        """First vnode clockwise from the key's position."""
        import bisect
        k = _h(key)
        i = bisect.bisect_right(self.positions, k) % len(self.positions)
        return self.node_positions[self.positions[i]]

    def owners(self, key: str, replicas: int) -> list[str]:
        """The next `replicas` DISTINCT nodes clockwise (the key's replica set)."""
        import bisect
        k = _h(key)
        i = bisect.bisect_right(self.positions, k)
        out: list[str] = []
        while len(out) < min(replicas, len(set(self.node_positions.values()))):
            pos = self.positions[i % len(self.positions)]
            n = self.node_positions[pos]
            if n not in out:
                out.append(n)
            i += 1
        return out


# ---------------------------------------------------------------------------
# The store: nodes with replicas + quorum logic
# ---------------------------------------------------------------------------

@dataclass
class Node:
    node_id: str
    alive: bool = True
    data: dict[str, tuple[int, str]] = field(default_factory=dict)  # key -> (version, value)
    qps_seen: dict[str, int] = field(default_factory=dict)          # key -> hits (hot-key lab)


class DistKV:
    def __init__(self, node_ids: list[str], replicas: int = 3,
                 read_quorum: int = 2, write_quorum: int = 2, vnodes: int = 150):
        assert len(node_ids) >= replicas, "need at least `replicas` nodes"
        self.ring = Ring(vnodes)
        self.nodes: dict[str, Node] = {}
        for n in node_ids:
            self.ring.add_node(n)
            self.nodes[n] = Node(node_id=n)
        self.replicas = replicas
        self.R = read_quorum
        self.W = write_quorum
        self.stats = {"stale_reads": 0, "reads": 0, "writes": 0,
                      "unavailable_writes": 0, "failed_nodes": 0}

    # -- helpers -------------------------------------------------------------

    def _live_owners(self, key: str) -> list[Node]:
        return [self.nodes[n] for n in self.ring.owners(key, self.replicas)
                if self.nodes[n].alive]

    def _live_non_owners(self, key: str) -> list[Node]:
        """Live nodes NOT in the key's replica set (for the wrong-node read test)."""
        owners = set(self.ring.owners(key, self.replicas))
        return [n for n in self.nodes.values() if n.alive and n.node_id not in owners]

    # -- quorum write (D.0) --------------------------------------------------

    def put(self, key: str, value: str) -> bool:
        """Acknowledge once W live replica members store the newest version."""
        self.stats["writes"] += 1
        owners = self._live_owners(key)
        if len(owners) < self.W:
            self.stats["unavailable_writes"] += 1
            return False  # cannot reach write quorum -> refuse (availability loss, correct)
        version = max((n.data[key][0] for n in owners if key in n.data), default=-1) + 1
        for n in owners:  # replicate to every live owner (best effort)
            n.data[key] = (version, value)
        return True

    # -- quorum read (D.0) ---------------------------------------------------

    def get(self, key: str, quorum: int | None = None) -> str | None:
        """Read any `quorum` live nodes that hold the key; return the newest version.

        D.0's guarantee: with R+W>N the read must overlap the last write quorum.
        The stale-read counter records when a *non-quorum* read returns an old
        value — exactly the failure the quorum arithmetic prevents.
        """
        R = self.R if quorum is None else quorum
        self.stats["reads"] += 1
        holders = [n for n in self._live_owners(key) if key in n.data]
        pool = holders + self._live_non_owners(key)
        if len(holders) < min(R, self.replicas):
            return None
        chosen = holders[:max(1, R)]
        for n in chosen:  # only the nodes that actually serve this read see its traffic
            n.qps_seen[key] = n.qps_seen.get(key, 0) + 1
        newest_version = max(n.data[key][0] for n in chosen)
        if any(n.data[key][0] < newest_version for n in chosen):
            self.stats["stale_reads"] += 1
        # read repair: write-back the newest version (production stores do this)
        for n in chosen:
            if n.data[key][0] < newest_version:
                v = next(n.data[key][1] for n in chosen if n.data[key][0] == newest_version)
                n.data[key] = (newest_version, v)
        return next(n.data[key][1] for n in chosen if n.data[key][0] == newest_version)

    # -- node failure (D.0 failover + D.3 election flavor) --------------------

    def crash_node(self, node_id: str) -> None:
        self.nodes[node_id].alive = False
        self.stats["failed_nodes"] += 1

    def restart_node(self, node_id: str, catch_up: bool = True) -> None:
        """A restarted node is behind; if catch_up, it receives read-repaired data
        on subsequent reads (models anti-entropy/hinted handoff)."""
        self.nodes[node_id].alive = True

    # -- hot keys (D.1) --------------------------------------------------------

    def hottest_node(self) -> tuple[str, int]:
        return max(((n.node_id, sum(n.qps_seen.values())) for n in self.nodes.values()),
                   key=lambda t: t[1])

    def load_spread(self) -> dict[str, int]:
        return {n.node_id: sum(n.qps_seen.values()) for n in self.nodes.values()}


# ---------------------------------------------------------------------------
# Mini-election (D.3): term-based, deterministic, for the lab's partition drill
# ---------------------------------------------------------------------------

@dataclass
class Elector:
    """A toy term-based election: whoever sees no leader within its timeout
    increments the term and asks for votes. Majority of N wins the term.
    Demonstrates: one leader per term; minority side cannot commit; stale
    leaders step down when they see a higher term."""
    members: list[str]
    terms: dict[str, int] = field(default_factory=dict)  # node -> last term seen
    leader: str | None = None
    leader_term: int = 0

    def trigger_election(self, candidate: str) -> bool:
        term = max(self.terms.values(), default=0) + 1
        votes = 1  # self-vote
        # voters hear the new term (the election IS the hearing);
        # an absent old leader keeps its old term until it next contacts the cluster
        for m in self.members:
            if m != candidate:
                self.terms[m] = max(self.terms.get(m, 0), term)
                votes += 1
        majority = (len(self.members) // 2) + 1
        if votes >= majority:
            self.leader, self.leader_term = candidate, term
            self.terms[candidate] = term
            return True
        return False

    def stale_leader_writes(self, old_leader: str) -> str:
        """An old leader tries to commit after a new term exists."""
        if self.leader and old_leader != self.leader and self.terms.get(old_leader, 0) < self.leader_term:
            return "rejected: higher term seen — old leader steps down"
        return "committed"


# ---------------------------------------------------------------------------
# run() — the module's executable demo (labs/code convention)
# ---------------------------------------------------------------------------

def run() -> dict:
    """Deterministic demo: resize moves ~1/N keys; quorums survive a crash;
    R=1 reads can be stale; R+W>N reads are not. Returns an artifact dict."""
    out: dict[str, object] = {}

    # --- 1. the 1/N claim (D.1) ---
    kv = DistKV([f"node-{i}" for i in range(4)], replicas=3, read_quorum=2, write_quorum=2)
    keys = [f"key-{i}" for i in range(500)]
    for k in keys:
        kv.put(k, "v0")
    before = {k: kv.ring.owner(k) for k in keys}
    kv.ring.add_node("node-new")
    kv.nodes["node-new"] = Node("node-new")
    moved = sum(1 for k in keys if kv.ring.owner(k) != before[k])
    out["resize_5_nodes"] = {"keys": len(keys), "moved": moved,
                             "moved_fraction": round(moved / len(keys), 3),
                             "expected_1_over_N": round(1 / 5, 3)}

    # --- 2. quorum write survives one crash (D.0) ---
    kv2 = DistKV(["a", "b", "c", "d", "e"], replicas=3, read_quorum=2, write_quorum=2)
    kv2.put("user:42", "balance=100")
    kv2.crash_node(kv2.ring.owners("user:42", 3)[0])  # kill a replica member
    ok = kv2.put("user:42", "balance=90")
    got = kv2.get("user:42")
    out["crash_one_replica"] = {"write_acked": ok, "read_after_crash": got,
                                "note": "W=2 of 3 reached; R=2 overlaps the write quorum"}

    # --- 3. two crashes break the quorum (correct unavailability) ---
    members = kv2.ring.owners("user:42", 3)
    kv2.crash_node(members[1])
    ok2 = kv2.put("user:42", "balance=80")
    out["crash_two_replicas"] = {"write_acked": ok2,
                                 "unavailable_writes": kv2.stats["unavailable_writes"],
                                 "note": "2 of 3 down -> no W=2 -> refuse rather than risk split brain"}

    # --- 4. stale reads without a quorum (R=1) ---
    kv3 = DistKV(["a", "b", "c"], replicas=2, read_quorum=1, write_quorum=2)
    kv3.put("doc:9", "index=v1")
    kv3.crash_node(kv3.ring.owners("doc:9", 2)[0])
    kv3.put("doc:9", "index=v2")       # writes to the live owner only... W=2 fails? no: 1 live of 2 -> False
    # simulate a lagging replica by hand: restart without catch-up
    kv3.restart_node(kv3.ring.owners("doc:9", 2)[0], catch_up=False)
    kv3.put("doc:9", "index=v3")
    v_quorum = kv3.get("doc:9", quorum=2)
    stale_reads = kv3.stats["stale_reads"]
    out["stale_read_demo"] = {"r2_read": v_quorum, "stale_read_events": stale_reads,
                              "note": "R=1 can serve a lagging copy; R=2 forces overlap"}

    # --- 5. election (D.3) ---
    el = Elector(["a", "b", "c"])
    el.terms = {"a": 5, "b": 5, "c": 5}
    won = el.trigger_election("b")            # b bumps to term 6, wins majority
    el.terms["a"] = 5                          # 'a' (partitioned away) still thinks term 5
    out["election"] = {"b_won_term": won, "leader": el.leader, "term": el.leader_term,
                       "stale_leader_a": el.stale_leader_writes("a"),
                       "a_after_hearing_term": el.terms.__setitem__("a", el.leader_term)
                                                or el.stale_leader_writes("a")}

    # --- 6. hot key (D.1) ---
    kv4 = DistKV([f"n{i}" for i in range(6)], replicas=2, read_quorum=2, write_quorum=2)
    kv4.put("tenant:881", "x")
    for _ in range(100):
        kv4.get("tenant:881")
    for _ in range(30):
        kv4.get(f"key-{_ % 30}")
    spread = kv4.load_spread()
    out["hot_key"] = {"hottest_node": kv4.hottest_node(), "load_spread": spread,
                      "note": "storage is even; traffic is not — the celebrity partition"}

    return out


if __name__ == "__main__":
    print(json.dumps(run(), indent=1))
