"""Pytest configuration.

Adds the project root to sys.path so tests can import `broken_mcp_server`,
and provides an autouse `_reset_orders` fixture that restores the in-memory
`_orders` dict after each test (`cancel_order` mutates state).
"""
import copy
import sys
from collections.abc import Iterator
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import pytest  # noqa: E402

import broken_mcp_server  # noqa: E402

_ORIGINAL_ORDERS = copy.deepcopy(broken_mcp_server._orders)


@pytest.fixture(autouse=True)
def _reset_orders() -> Iterator[None]:
    """Restore `_orders` to its initial state after each test.

    Implements: support for REQ-009..REQ-013 isolation.
    Uses `clear()` + `update()` to preserve dict identity so any
    module-level reference to `_orders` remains valid.
    """
    yield
    broken_mcp_server._orders.clear()
    broken_mcp_server._orders.update(copy.deepcopy(_ORIGINAL_ORDERS))
