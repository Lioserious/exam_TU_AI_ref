"""Tests for the `cancel_order` MCP tool.

REQ-009..REQ-013 from SPEC.md. Relies on `_reset_orders` autouse fixture
in conftest.py to restore mutable state between tests.
"""
from broken_mcp_server import _orders, cancel_order


def test_req_009_success_marks_cancelled_and_records_reason() -> None:
    """REQ-009: a successful cancel returns ok+order_id and mutates the record."""
    result = cancel_order("ORD-002", "customer changed mind")
    assert result == {"ok": True, "order_id": "ORD-002"}
    assert _orders["ORD-002"]["status"] == "cancelled"
    assert _orders["ORD-002"]["cancel_reason"] == "customer changed mind"


def test_req_010_unknown_order_returns_not_found() -> None:
    """REQ-010: unknown order_id returns {'error': 'not_found'}."""
    assert cancel_order("ORD-999", "any reason") == {"error": "not_found"}


def test_req_011_already_cancelled_returns_already_cancelled() -> None:
    """REQ-011: cancelling an already-cancelled order returns 'already_cancelled'."""
    assert _orders["ORD-003"]["status"] == "cancelled"  # fixture precondition
    result = cancel_order("ORD-003", "second attempt")
    assert result == {"error": "already_cancelled"}
    assert "cancel_reason" not in _orders["ORD-003"]


def test_req_012_reason_too_long_returns_error_and_leaves_order_unchanged() -> None:
    """REQ-012: reason longer than 200 chars returns 'reason_too_long', no mutation."""
    long_reason = "x" * 201
    original_status = _orders["ORD-001"]["status"]
    result = cancel_order("ORD-001", long_reason)
    assert result == {"error": "reason_too_long"}
    assert _orders["ORD-001"]["status"] == original_status
    assert "cancel_reason" not in _orders["ORD-001"]


def test_req_013_reason_exactly_200_chars_is_accepted() -> None:
    """REQ-013: a 200-character reason is on the boundary and accepted."""
    boundary_reason = "x" * 200
    result = cancel_order("ORD-001", boundary_reason)
    assert result == {"ok": True, "order_id": "ORD-001"}
    assert _orders["ORD-001"]["cancel_reason"] == boundary_reason
