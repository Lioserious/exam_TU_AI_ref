"""Tests for the `process` MCP tool.

REQ-001..REQ-005 from SPEC.md. See SPEC.md for full requirement text.
"""
from broken_mcp_server import process

_RUBRIC_ELEMENTS = ("purpose", "input", "side effect", "return", "failure", "example")


def test_req_001_docstring_six_elements() -> None:
    """REQ-001: process.__doc__ contains all 6 rubric elements (case-insensitive)."""
    doc = (process.__doc__ or "").lower()
    missing = [element for element in _RUBRIC_ELEMENTS if element not in doc]
    assert not missing, f"docstring missing rubric elements: {missing}"
