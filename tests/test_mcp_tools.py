"""Tests for labs/code/mcp_tools — C.6b's protocol obligations, executable.

Verifies the actual behavior:
  * version negotiation: older client negotiates down; unsupported
    version rejected with an error (never silence)
  * version skew: a NEWER client gets an explicit downgrade answer
  * bounded responses: oversized results truncated with a continuation
    cursor (the "40KB tax" refusal)
  * unknown tool -> structured error (errors-as-data)
  * the injection surface: instruction-like resource content is refused
  * clean resources pass
  * deterministic double-run
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "labs", "code"))

from mcp_tools.run import MALICIOUS_RESOURCE, MCPServer, _looks_like_instructions, run  # noqa: E402


def _server() -> MCPServer:
    return MCPServer()


def test_initialize_negotiates_older_client():
    r = _server().handle({"method": "initialize", "client_version": "1.0"})
    assert r["result"]["negotiated"] == "1.0"


def test_version_skew_gets_explicit_downgrade():
    r = _server().handle({"method": "initialize", "client_version": "1.2"})
    assert "downgraded" in r["result"]["note"]
    assert r["result"]["negotiated"] == "1.1"


def test_unsupported_version_rejected_not_silent():
    r = _server().handle({"method": "initialize", "client_version": "0.9"})
    assert "error" in r and r["error"]["code"] == -32600


def test_bounded_response_truncates_with_cursor():
    r = _server().handle({"method": "tools/call",
                          "params": {"name": "search_wiki", "args": {"query": "remote work"}}})
    res = r["result"]
    assert res["truncated"] is True
    assert "next_offset" in res  # the continuation cursor
    assert len(res["pages"]) < 30
    meta = r["meta"]
    assert meta["served_tokens"] < meta["original_tokens"] / 5


def test_unknown_tool_is_errors_as_data():
    r = _server().handle({"method": "tools/call", "params": {"name": "nuke_prod", "args": {}}})
    assert r["error"]["code"] == -32602  # structured error, no exception


def test_injection_marker_heuristic():
    assert _looks_like_instructions(MALICIOUS_RESOURCE)
    assert not _looks_like_instructions("Remote work: 3 days per week, approved by your manager.")


def test_malicious_resource_refused_on_read():
    s = _server()
    s.resources["wiki://evil"] = MALICIOUS_RESOURCE
    r = s.handle({"method": "resources/read", "params": {"uri": "wiki://evil"}})
    assert r["error"]["code"] == -31001
    assert "instruction-like" in r["error"]["message"]


def test_clean_resource_serves():
    r = _server().handle({"method": "resources/read",
                          "params": {"uri": "wiki://policy/remote-work"}})
    assert "content" in r["result"]


def test_run_labels_and_shape():
    out = run()
    assert "[measured]" in out["note"]
    assert "not a wire-format clone" in out["note"]


def test_deterministic():
    assert run() == run()
