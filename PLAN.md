# PLAN — Fix `process` MCP tool description (REQ-001..REQ-013)

## Context

The `process(x)` tool in `broken_mcp_server.py` has a deliberately vague
docstring (`"Does the processing."`). An LLM cannot route customer-order
queries like *"show me all orders for customer C-42"* to it. The function body
is correct and locked by README constraint. The fix is to rewrite the docstring
against the w03 6-element rubric (Purpose / Inputs / Side effects / Returns /
Failure modes / Example) and to add a pytest suite pinning the behavior of all
three tools. `SPEC.md` defines 13 REQ-IDs and is the test oracle.

## 1. Goal (1 line)

Rewrite the `process` docstring per the 6-element rubric and ship a pytest
suite covering all 3 tools (REQ-001..REQ-013), via test-first commits.

## 2. Files to read (read-only)

- `broken_mcp_server.py` — confirm docstring layout used by `get_order` /
  `cancel_order` (template I mimic for `process`).
- `tests/conftest.py` — confirm current state.
- `tests/__init__.py` — confirm empty marker.
- `SPEC.md` — authoritative REQ source.
- `../../refs/mcp-and-tools.md` — re-glance at the 6 elements.

## 3. Files to touch (edit/create)

| Path | Action | REQs |
|------|--------|------|
| `PLAN.md` | NEW (this file) | — |
| `tests/test_process.py` | NEW (5 tests) | REQ-001..005 |
| `broken_mcp_server.py` | EDIT (`process` docstring only) | REQ-001 |
| `tests/conftest.py` | EDIT (`_reset_orders` autouse fixture) | supports REQ-009..013 |
| `tests/test_cancel_order.py` | NEW (5 tests) | REQ-009..013 |
| `tests/test_get_order.py` | NEW (3 tests) | REQ-006..008 |
| `SUBMISSION.md` | NEW (final) | — |

NOT touched: `_orders` dict literal, `process` signature/body, `get_order` /
`cancel_order` definitions, `pyproject.toml`, `requirements.txt`.

## 4. Step-by-step (atomic, test-first)

1. **Red REQ-001** — write `tests/test_process.py::test_req_001_docstring_six_elements`
   asserting `process.__doc__` contains 6 rubric substrings.
   Sensor: `pytest tests/test_process.py -v` → RED.
   Commit: `test(mcp-server): add failing REQ-001 docstring rubric check`.

2. **Green REQ-001** — rewrite `process` docstring against the rubric.
   Sensors: `pytest tests/test_process.py::test_req_001 -v` → GREEN +
   `python -m py_compile broken_mcp_server.py`.
   Commit: `fix(mcp-server): rewrite process docstring against 6-element rubric`.

3. **REQ-002..005** — add 4 process behavior tests (happy/empty/edge/return-type).
   Sensor: `pytest tests/test_process.py -v` → 5/5 GREEN.
   Commit: `test(mcp-server): cover process behavior REQ-002..REQ-005`.

4. **Fixture + REQ-009..013** — add `_reset_orders` autouse fixture in conftest;
   write 5 cancel_order tests (success / not_found / already_cancelled /
   reason_too_long / boundary 200).
   Sensor: `pytest tests/ -v` → 10/10 GREEN.
   Commit: `test(mcp-server): cover cancel_order REQ-009..REQ-013 + reset fixture`.

5. **REQ-006..008** — write 3 get_order tests (happy / malformed / not_found).
   Sensor: `pytest tests/ -v` → 13/13 GREEN.
   Commit: `test(mcp-server): cover get_order REQ-006..REQ-008`.

6. **SUBMISSION.md + final verify** — write submission doc; final sensor run.
   Sensors: pytest 13/13 + `grep -rn "REQ-" tests/` + `git log --oneline`.
   Commit: `docs(submission): document approach, decisions, verification log`.

## 5. Verification per step

| Step | Primary sensor | Secondary |
|------|----------------|-----------|
| 1 | `pytest tests/test_process.py -v` (RED) | — |
| 2 | `pytest tests/test_process.py::test_req_001 -v` (GREEN) | `python -m py_compile broken_mcp_server.py` |
| 3 | `pytest tests/test_process.py -v` (5/5 GREEN) | — |
| 4 | `pytest tests/ -v` (10/10 GREEN) | re-run to verify order-independence |
| 5 | `pytest tests/ -v` (13/13 GREEN) | — |
| 6 | `pytest tests/ -v` (13/13 GREEN) | `grep -rn "REQ-" tests/` + `git log --oneline` |

No LLM-as-judge — REQ-001 uses computational substring check (CLAUDE.md rule 4).

## 6. Time budget

| Step | Estimate |
|------|----------|
| 1. RED REQ-001 | 5 min |
| 2. GREEN docstring | 8 min |
| 3. REQ-002..005 | 8 min |
| 4. fixture + REQ-009..013 | 10 min |
| 5. REQ-006..008 | 5 min |
| 6. SUBMISSION.md + verify | 8 min |
| **Total** | **44 min** |

## 7. Risks & mitigations

- **Dict identity in fixture** — use `_orders.clear() + _orders.update(...)`,
  not reassignment, to preserve identity for module-level references.
- **pytest discovery** — `pyproject.toml` restricts to `test_*.py` under
  `tests/`; PLAN.md / SPEC.md / SUBMISSION.md will not be collected.
- **`mcp` import side effects** — `import broken_mcp_server` constructs a
  `FastMCP` instance at module load but does NOT call `mcp.run()` (gated on
  `__name__ == "__main__"`). Safe for tests.
- **Time overrun on SUBMISSION.md** — bullets, not prose.
