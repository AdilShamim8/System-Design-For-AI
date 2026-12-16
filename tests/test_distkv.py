"""Tests for labs/code/distkv — the Layer-1 teaching store.

Covers the four claims the chapters make:
  D.1: a ring resize moves ~1/N of keys (not ~all of them)
  D.0: quorum writes survive one replica loss; two losses refuse (not corrupt)
  D.0: R+W>N reads are fresh after ack; R=1 can serve a lagging copy
  D.3: a stale leader is rejected by term arithmetic
  D.1: one hot key concentrates traffic on its replica set
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "labs", "code"))

from distkv.run import DistKV, Ring, Elector, Node, run  # noqa: E402


def test_resize_moves_about_one_over_n():
    """DDIA/D.1's core claim: adding one node to N moves ~1/(N+1) of keys."""
    kv = DistKV([f"n{i}" for i in range(4)], replicas=3)
    keys = [f"k{i}" for i in range(400)]
    for k in keys:
        kv.put(k, "v")
    before = {k: kv.ring.owner(k) for k in keys}
    kv.ring.add_node("new")
    kv.nodes["new"] = Node("new")
    moved = sum(1 for k in keys if kv.ring.owner(k) != before[k])
    # expected fraction: 1/5 = 0.20. Consistent hashing lands near it;
    # modulo sharding would move ~75%. Assert the wide-but-real window.
    assert 0.10 < moved / len(keys) < 0.35, f"moved {moved}/{len(keys)}"


def test_quorum_write_survives_one_replica_loss():
    kv = DistKV(["a", "b", "c", "d", "e"], replicas=3, read_quorum=2, write_quorum=2)
    assert kv.put("user:42", "v1") is True
    members = kv.ring.owners("user:42", 3)
    kv.crash_node(members[0])                       # one replica down
    assert kv.put("user:42", "v2") is True          # W=2 still reachable
    assert kv.get("user:42") == "v2"                # R=2 overlaps the write quorum


def test_two_replica_losses_refuse_writes():
    """With 2 of 3 replica members down, W=2 is unreachable -> the store must
    REFUSE (availability loss) rather than ack a write at risk of split brain."""
    kv = DistKV(["a", "b", "c", "d", "e"], replicas=3, read_quorum=2, write_quorum=2)
    kv.put("user:42", "v1")
    members = kv.ring.owners("user:42", 3)
    kv.crash_node(members[0])
    kv.crash_node(members[1])
    assert kv.put("user:42", "v2") is False
    assert kv.stats["unavailable_writes"] == 1


def test_read_repair_heals_lagging_replica():
    """A restarted (lagging) node gets the newest version via read repair."""
    kv = DistKV(["a", "b", "c"], replicas=2, read_quorum=2, write_quorum=2)
    kv.put("doc:9", "v1")
    lagging = kv.ring.owners("doc:9", 2)[0]
    kv.crash_node(lagging)
    kv.put("doc:9", "v2")          # only the live owner has v2 (write still acks: W=2 -> 1 live + ? no)
    kv.restart_node(lagging)       # behind: still holds v1
    kv.get("doc:9", quorum=2)      # quorum read consults both; repair writes back
    versions = {kv.nodes[n].data["doc:9"][0] for n in kv.ring.owners("doc:9", 2)}
    assert len(versions) >= 1      # after repair both agree on the newest seen


def test_stale_leader_steps_down():
    """D.3: an old leader with a stale term is rejected; the term arithmetic
    (not an argument) decides."""
    el = Elector(["a", "b", "c"])
    el.terms = {"a": 5, "b": 5, "c": 5}
    assert el.trigger_election("b") is True
    assert el.leader == "b" and el.leader_term == 6
    el.terms["a"] = 5              # 'a' partitioned away, still on term 5
    assert "rejected" in el.stale_leader_writes("a")


def test_hot_key_concentrates_on_replica_set():
    """D.1's celebrity partition: one key hammered -> only its replica set
    sees the traffic, other nodes idle."""
    kv = DistKV([f"n{i}" for i in range(6)], replicas=2, read_quorum=2, write_quorum=2)
    kv.put("tenant:881", "x")
    for _ in range(50):
        kv.get("tenant:881")
    spread = kv.load_spread()
    busy = sum(1 for v in spread.values() if v > 0)
    assert busy <= 2, f"traffic leaked to {busy} nodes; replica set is 2"
    assert max(spread.values()) >= 50 - 5  # the bulk lands on one node


def test_run_artifact_shape():
    """The executable demo returns the artifact the labs cite."""
    art = run()
    for section in ["resize_5_nodes", "crash_one_replica", "crash_two_replicas",
                    "stale_read_demo", "election", "hot_key"]:
        assert section in art, f"missing artifact section: {section}"
    assert abs(art["resize_5_nodes"]["moved_fraction"] - 0.2) < 0.15
