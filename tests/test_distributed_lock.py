"""Tests for labs/code/distributed_lock — TTL leases and fencing.

Verifies the actual behavior:
  * the lease lock: acquire/hold/release/TTL expiry mechanics
  * split-brain happens under TTL expiry (stalled holder + re-grant)
  * without fencing: the stale holder's write commits (corruption in)
  * with fencing: the stale token is rejected downstream (blocked)
  * fencing rejects only stale tokens; fresh tokens commit
  * deterministic double-run
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "labs", "code"))

from distributed_lock.run import FencedStore, LeaseLock, TTL, run, simulate  # noqa: E402


def test_lease_lock_basic_mechanics():
    lk = LeaseLock()
    t1 = lk.acquire("A", 0)
    assert t1 == 1
    assert lk.acquire("B", 5) is None  # held (expires at 10)
    assert lk.acquire("B", TTL) is not None  # expired -> re-grant
    assert lk.fence == 2  # monotonic tokens


def test_release_only_by_holder():
    lk = LeaseLock()
    lk.acquire("A", 0)
    assert lk.release("B", 1) is False
    assert lk.release("A", 1) is True


def test_split_brain_occurs():
    out = simulate(False)
    assert out["split_brain_windows"] > 0
    assert out["stale_holds"] > 0


def test_unfenced_commits_the_stale_write():
    out = simulate(False)
    assert out["blocked_by_fencing"] == 0
    assert out["committed_writes"] == out["double_writes"]  # corruption in


def test_fenced_blocks_the_stale_write():
    out = simulate(True)
    assert out["blocked_by_fencing"] > 0
    assert out["committed_writes"] < out["double_writes"]


def test_store_rejects_only_stale():
    st = FencedStore()
    assert st.write(5, 1) is True
    assert st.write(3, 2) is False  # stale
    assert st.write(6, 3) is True  # fresh again


def test_run_labels_and_shape():
    out = run()
    assert "[measured]" in out["note"]
    assert [r["mode"] for r in out["table"]] == ["unfenced", "fenced"]


def test_deterministic():
    assert run() == run()
