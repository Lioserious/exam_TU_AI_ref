"""Tests for the `get_order` MCP tool.

REQ-006..REQ-008 from SPEC.md.
"""
from broken_mcp_server import get_order


def test_req_006_existing_id_returns_record() -> None:
    """REQ-006: a valid existing order_id returns the record dict."""
    result = get_order("ORD-001")
    assert result == {"customer_id": "C-42", "total": 199.99, "status": "shipped"}


def test_req_007_malformed_id_returns_malformed_error() -> None:
    """REQ-007: an ID not starting with 'ORD-' returns {'error': 'malformed_id'}."""
    assert get_order("123") == {"error": "malformed_id"}
    assert get_order("CUSTOMER-42") == {"error": "malformed_id"}


def test_req_008_unknown_well_formed_id_returns_not_found() -> None:
    """REQ-008: a well-formed but unknown order_id returns {'error': 'not_found'}."""
    assert get_order("ORD-999") == {"error": "not_found"}
