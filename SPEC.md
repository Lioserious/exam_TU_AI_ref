# SPEC: Fix `process` MCP tool description so an LLM can route to it

> Anthropic 6-section template. Each REQ-ID becomes a test.

## 1. Overview

The `process(x)` tool in `broken_mcp_server.py` has a deliberately vague docstring
(`"Does the processing."`) that prevents an LLM from selecting it when given
natural-language queries such as *"show me all orders for customer C-42"*. The
function body — filtering `_orders` by `customer_id` and returning a JSON-encoded
list — is correct and locked by README constraint. The fix is to rewrite the
docstring against the w03 6-element tool-description rubric (Purpose, Inputs,
Side effects, Returns, Failure modes, Example) so the model has the contract it
needs, and to add a pytest suite that pins the behavior of all three tools.

## 2. Goals

- A `process` docstring an LLM can use to route customer-order queries reliably
  — naming the semantic role of `x`, the return shape, and one realistic example.
- A pytest unit-test suite covering `process` (≥3 cases: happy path, empty
  result, edge case) plus failure-mode and happy-path coverage for `get_order`
  and `cancel_order`.
- A clean, traceable commit history (Conventional Commits with REQ-IDs in
  bodies) and a `SUBMISSION.md` documenting the approach and decisions.

## 3. Non-Goals

> CRITICAL: this is what stops the agent from over-building. Explicit.

- **Will not rename** `process` at the Python level or via `@mcp.tool(name=...)`
  — constraint locked by README, confirmed in Phase 1 Q&A.
- **Will not change** `process`'s function signature, body, or return type
  (`str` via `json.dumps`).
- **Will not modify** the `_orders` dict literal.
- **Will not** implement MCP-Inspector smoke tests or agent-in-the-loop evals
  (out of scope for 60-min budget; unit layer only of the w03 3-layer pyramid).
- **Will not** add new tools, refactor existing tool bodies, introduce DI, or
  split into new modules.
- **Will not** add authentication / permission logic (`_orders` is in-memory
  demo data; no production auth surface).

## 4. Architecture

**Folder structure (post-change, inside `practice/`):**

```
practice/
  broken_mcp_server.py   — FastMCP server (3 @mcp.tool defs + _orders dict).
                            ONLY the `process` docstring changes.
  tests/
    __init__.py          — package marker (untouched).
    conftest.py          — pytest fixtures. Adds `_reset_orders` autouse
                            fixture restoring _orders between tests.
    test_process.py      — REQ-001..REQ-005 (process tool).
    test_get_order.py    — REQ-006..REQ-008 (get_order tool).
    test_cancel_order.py — REQ-009..REQ-013 (cancel_order tool).
  SPEC.md                — this file.
  ASSUMPTIONS.md         — Phase 1 inferred facts.
  PLAN.md                — Phase 3 execution plan (next).
  SUBMISSION.md          — final approach + decisions + verification log.
```

**Per-file responsibilities and module boundaries:**

- `broken_mcp_server.py` — owns the 3 `@mcp.tool` definitions and the `_orders`
  dict. MUST NOT: gain new imports beyond `json` + `mcp.server.fastmcp`, change
  function bodies, change signatures, or import from `tests/`. MAY: have the
  `process` docstring rewritten in place.
- `tests/conftest.py` — owns shared pytest fixtures. MUST NOT: import test
  files, contain assertions, or mutate `_orders` outside fixtures. MAY: import
  `_orders`, `get_order`, `process`, `cancel_order` from `broken_mcp_server`.
- `tests/test_*.py` — each file owns one tool's REQ-IDs. MUST NOT: cross-import
  each other or cover REQs not assigned to that file. MAY: depend on
  `conftest.py` fixtures.

**Module-boundary statement (import graph, one-directional):**
`tests/test_*.py` → `tests/conftest.py` → `broken_mcp_server.py`. The server has
zero awareness of tests. The three test files have zero awareness of each other.

**Function-size constraints (CLAUDE.md):**
- ≤25 lines per function · ≤3 params · ≤5 functions per file · type hints required.
- Each test function carries a docstring opening with its REQ-ID.

**Tool/library choices (declared explicitly):**
- Language: Python ≥3.10 (per `pyproject.toml`).
- Test framework: pytest ≥8.0 (pinned in `requirements.txt`).
- MCP SDK: `mcp>=1.0` (FastMCP). Not invoked from tests; tests call the
  underlying Python functions directly.
- **No new dependencies introduced.**

## 5. Constraints

- **Public API immutable**: `process` name, `(x: str) -> str` signature,
  JSON-string return — all locked.
- **Code style**: match the existing `broken_mcp_server.py` docstring layout
  (used by `get_order` and `cancel_order`): Purpose / Inputs / Side effects /
  Returns / Failure modes / Example, 4-space indent.
- **Test isolation**: `cancel_order` mutates `_orders`; tests MUST run
  order-independently via the `_reset_orders` autouse fixture.
- **Stay on feature branch** `feat-fix-process-docstring`; never commit to `main`.
- **Commit discipline**: one logical change per commit, Conventional Commits
  format `<type>(<scope>): <summary>`, body references REQ-IDs via `Closes ...`.

## 6. Requirements (EARS)

> Patterns: Ubiquitous / Event-Driven (WHEN) / State-Driven (WHILE) /
> Unwanted (IF…THEN) / Optional (WHERE).

### `process` tool — REQ-001…REQ-005

- **REQ-001** (Ubiquitous) The `process` tool's docstring shall include all 6
  rubric elements: Purpose, Inputs, Side effects, Returns, Failure modes, Example.
- **REQ-002** (Event-Driven) WHEN `process(x)` is called with a customer_id
  string that matches one or more records in `_orders`, the system shall return
  a JSON-encoded list containing one object per matching order, each object
  including `order_id` plus the original record fields.
- **REQ-003** (Event-Driven) WHEN `process(x)` is called with a customer_id
  string that matches no records, the system shall return the string `"[]"`.
- **REQ-004** (Unwanted) IF `process(x)` is called with the empty string `""`,
  THEN the system shall return `"[]"` (no record has an empty customer_id).
- **REQ-005** (Ubiquitous) The `process` return value shall always be a `str`
  produced by `json.dumps`, regardless of match count.

### `get_order` tool — REQ-006…REQ-008

- **REQ-006** (Event-Driven) WHEN `get_order(order_id)` is called with a valid
  existing ID (e.g. `"ORD-001"`), the system shall return the record dict with
  keys `{customer_id, total, status}`.
- **REQ-007** (Unwanted) IF `get_order(order_id)` is called with an ID not
  starting with `"ORD-"`, THEN the system shall return `{"error":
  "malformed_id"}` without consulting `_orders`.
- **REQ-008** (Unwanted) IF `get_order(order_id)` is called with a well-formed
  but unknown ID, THEN the system shall return `{"error": "not_found"}`.

### `cancel_order` tool — REQ-009…REQ-013

- **REQ-009** (Event-Driven) WHEN `cancel_order(order_id, reason)` succeeds on
  a non-cancelled order, the system shall return `{"ok": True, "order_id":
  order_id}` and mutate the record so `status == "cancelled"` and
  `cancel_reason == reason`.
- **REQ-010** (Unwanted) IF `cancel_order` is called with an unknown
  `order_id`, THEN the system shall return `{"error": "not_found"}`.
- **REQ-011** (State-Driven) WHILE an order is already in status `"cancelled"`,
  the system shall return `{"error": "already_cancelled"}` for any further
  `cancel_order` call on that ID.
- **REQ-012** (Unwanted) IF `reason` exceeds 200 characters, THEN the system
  shall return `{"error": "reason_too_long"}` and leave the order unmodified.
- **REQ-013** (Optional) WHERE the caller provides a reason of length exactly
  200, the system shall accept it as valid (boundary).

## 7. Testing Strategy

- **Spec-as-test-oracle**: each REQ-NNN maps 1:1 to a test function whose
  docstring opens with the REQ-ID (e.g. `"""REQ-002: ..."""`). Discovery via
  `grep -rn "REQ-" tests/`.
- **Computational sensors first** (CLAUDE.md rule 4):
  1. `pytest tests/ -v` — primary correctness sensor for REQ-002…REQ-013, and
     for REQ-001 (substring assertion on `process.__doc__`).
  2. `python -m py_compile broken_mcp_server.py` — syntax sanity after the
     docstring edit.
- **REQ-001 sensor (computational, not LLM-as-judge)**: a pytest assertion that
  `process.__doc__` contains the case-insensitive substrings `"purpose"`,
  `"input"`, `"side effect"`, `"return"`, `"failure"`, `"example"`. The
  substring check is a proxy for the 6-element rubric; an LLM-as-judge sensor
  is explicitly rejected because the property is structural, not subjective.
- **Acceptance**: all 13 REQ tests green; `python -m py_compile` clean;
  `git log --oneline` shows ≥3 logical commits each referencing REQ-IDs;
  SUBMISSION.md committed.

| REQ-ID | Sensor |
|--------|--------|
| REQ-001 | pytest substring assertion on `process.__doc__` |
| REQ-002…005 | pytest unit tests on `process` |
| REQ-006…008 | pytest unit tests on `get_order` |
| REQ-009…013 | pytest unit tests on `cancel_order` |

## 8. Milestones

- **M1** (Red): commit failing `tests/test_process.py::test_req_001` (asserts
  6-element docstring). Proves test-first discipline.
- **M2** (Green): rewrite `process` docstring against the rubric. M1 goes green.
- **M3**: add REQ-002…005 tests + verify green.
- **M4**: add REQ-006…013 tests (`get_order` + `cancel_order` coverage), plus
  the `_reset_orders` fixture in `conftest.py`.
- **M5**: write `SUBMISSION.md`; final sensor run; final commit.
