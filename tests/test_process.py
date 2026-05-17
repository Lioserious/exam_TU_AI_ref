"""Tests for the `process` MCP tool.

REQ-001..REQ-005 from SPEC.md. See SPEC.md for full requirement text.
"""
import json

import pytest

from broken_mcp_server import process

_RUBRIC_ELEMENTS = ("purpose", "input", "side effect", "return", "failure", "example")


def test_req_001_docstring_six_elements() -> None:
    """REQ-001: process.__doc__ contains all 6 rubric elements (case-insensitive)."""
    doc = (process.__doc__ or "").lower()
    missing = [element for element in _RUBRIC_ELEMENTS if element not in doc]
    assert not missing, f"docstring missing rubric elements: {missing}"


def test_req_002_returns_matching_orders_as_json_list() -> None:
    """REQ-002: a customer_id with matches returns a JSON list of order objects."""
    result = process("C-42")
    decoded = json.loads(result)
    assert isinstance(decoded, list) and len(decoded) == 2
    assert {order["order_id"] for order in decoded} == {"ORD-001", "ORD-002"}
    for order in decoded:
        assert set(order.keys()) >= {"order_id", "customer_id", "total", "status"}
        assert order["customer_id"] == "C-42"


def test_req_003_unknown_customer_returns_empty_json_list() -> None:
    """REQ-003: a customer_id with no matches returns the string '[]'."""
    assert process("C-999") == "[]"


def test_req_004_empty_string_returns_empty_json_list() -> None:
    """REQ-004: empty-string customer_id returns '[]' (no record has empty customer_id)."""
    assert process("") == "[]"


@pytest.mark.parametrize("customer_id", ["C-42", "C-999", ""])
def test_req_005_return_is_always_a_string(customer_id: str) -> None:
    """REQ-005: process always returns a str produced by json.dumps."""
    result = process(customer_id)
    assert isinstance(result, str)
    json.loads(result)  # round-trip parseable
