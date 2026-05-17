# ASSUMPTIONS — practice task

Inferred-but-unstated facts I am proceeding on. Flag any I should revise.

- **A1.** "Don't rename `process`" applies to both the Python function name AND the
  MCP-exposed tool name. Confirmed by user in Phase 1 Q&A: no `name=` override on
  the `@mcp.tool()` decorator. Only the docstring changes.
- **A2.** "Function body is correct as-is" (README) — the filter logic, the return
  type (`str` via `json.dumps`), the `_orders` dict literal, and the signature
  `(x: str) -> str` are all untouched.
- **A3.** Parameter name `x` stays as-is (signature change is forbidden). The new
  docstring will name what `x` semantically is (a customer_id) so the LLM can
  route correctly.
- **A4.** "Routing" = LLM tool selection given a natural-language query. The fix is
  purely in the description text; no runtime / dispatch / behavior change is in
  scope.
- **A5.** Tests target Python-level behavior of the tool functions (the unit layer
  of the 3-layer MCP test pyramid, per `refs/mcp-and-tools.md`). MCP Inspector
  and agent-in-the-loop eval are out of scope for the 60-min budget.
- **A6.** `_orders` is reset between tests via a pytest autouse fixture (since
  `cancel_order` mutates it). This fixture lives in `tests/conftest.py`.
- **A7.** Conventional Commits scope is the module/feature touched:
  `mcp-server`, `tests`, `docs`.
- **A8.** SUBMISSION.md follows the workspace SPEC.md.template structure (Problem,
  Requirements w/ REQ-IDs, Non-Goals, Decisions, Verification log).
- **A9.** Working directory is `./practice/` only. ASSUMPTIONS.md / SPEC.md /
  PLAN.md / SUBMISSION.md all live inside `practice/`, not at workspace root,
  per user directive.
- **A10.** Branch name: `feat-fix-process-docstring`. Created at start of Phase 2.
