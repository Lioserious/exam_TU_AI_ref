"""
Broken MCP server — practice exercise.

Three tools. ONE has a deliberately vague description that the agent
won't be able to call reliably. Your job: find it, rewrite it against
the 6-element rubric, then verify the agent can use it correctly.

Requires:  pip install mcp  (or use the FastMCP SDK installed with OpenCode/Claude Code)

Run:       python broken_mcp_server.py
Register:  see README.md for OpenCode / Claude Code registration syntax.
"""

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("orders-demo")

# In-memory fake DB
_orders = {
    "ORD-001": {"customer_id": "C-42", "total": 199.99, "status": "shipped"},
    "ORD-002": {"customer_id": "C-42", "total": 49.50, "status": "pending"},
    "ORD-003": {"customer_id": "C-17", "total": 880.00, "status": "cancelled"},
}


@mcp.tool()
def get_order(order_id: str) -> dict:
    """Fetch an order by its ID.

    Purpose: Return the full order record for a single order_id.
    Inputs:
        order_id (str): Order identifier in the format 'ORD-NNN' (e.g. 'ORD-001').
    Side effects: None. Read-only.
    Returns: dict with keys {customer_id, total, status}. Returns {'error': 'not_found'} if order_id does not exist.
    Failure modes:
        - Unknown order_id -> {'error': 'not_found'}
        - Malformed order_id (not starting with 'ORD-') -> {'error': 'malformed_id'}
    Example:
        get_order('ORD-001') -> {'customer_id': 'C-42', 'total': 199.99, 'status': 'shipped'}
    """
    if not order_id.startswith("ORD-"):
        return {"error": "malformed_id"}
    if order_id not in _orders:
        return {"error": "not_found"}
    return _orders[order_id]


@mcp.tool()
def process(x: str) -> str:
    """Search for orders by customer_id and return matching orders as a JSON list.

    Purpose: Find all orders belonging to a given customer. Use this tool when
        the user asks about a customer's orders (e.g. 'show me all orders for
        customer C-42', 'what has C-17 ordered?', 'list orders by customer X').
    Inputs:
        x (str): The customer_id to search for, e.g. 'C-42' or 'C-17'.
            Matched exactly against the customer_id field on each order.
    Side effects: None. Read-only — does not mutate the orders database.
    Returns: A JSON-encoded list (str) of matching order objects. Each object
        contains keys {order_id, customer_id, total, status}. Returns the
        string '[]' (empty JSON list) when no orders match the customer_id.
    Failure modes:
        - Unknown customer_id -> '[]' (never raises)
        - Empty string customer_id -> '[]'
    Example:
        process('C-42')
        -> '[{"order_id": "ORD-001", "customer_id": "C-42", "total": 199.99, "status": "shipped"}, {"order_id": "ORD-002", "customer_id": "C-42", "total": 49.5, "status": "pending"}]'
    """
    import json
    matching = [
        {"order_id": oid, **rec}
        for oid, rec in _orders.items()
        if rec["customer_id"] == x
    ]
    return json.dumps(matching)


@mcp.tool()
def cancel_order(order_id: str, reason: str) -> dict:
    """Cancel an order and record the reason.

    Purpose: Mark an order as cancelled and store the cancellation reason.
    Inputs:
        order_id (str): Order ID in format 'ORD-NNN'.
        reason (str): Free-text reason for cancellation (max 200 chars).
    Side effects: Mutates the order record (sets status='cancelled', adds 'cancel_reason' field).
    Returns: dict {'ok': True, 'order_id': str} on success, {'error': <code>} on failure.
    Failure modes:
        - Unknown order_id -> {'error': 'not_found'}
        - Already cancelled -> {'error': 'already_cancelled'}
        - Reason too long -> {'error': 'reason_too_long'}
    Example:
        cancel_order('ORD-002', 'customer changed mind')
        -> {'ok': True, 'order_id': 'ORD-002'}
    """
    if order_id not in _orders:
        return {"error": "not_found"}
    if _orders[order_id]["status"] == "cancelled":
        return {"error": "already_cancelled"}
    if len(reason) > 200:
        return {"error": "reason_too_long"}
    _orders[order_id]["status"] = "cancelled"
    _orders[order_id]["cancel_reason"] = reason
    return {"ok": True, "order_id": order_id}


if __name__ == "__main__":
    mcp.run()
