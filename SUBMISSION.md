# SUBMISSION — fix `process` MCP tool description

Branch: `feat-fix-process-docstring` · 13 REQs, 15 test cases, all green.

## 1. Problem

`broken_mcp_server.py::process(x)` had the docstring `"Does the processing."`.
An LLM has no signal to route `"show me all orders for customer C-42"` to a
function called `process` with an undocumented parameter `x`. The other two
tools route fine because their docstrings name purpose, inputs, returns,
failures, and examples. The fix is purely in the description text — the
function body, signature, and `_orders` data are constraint-locked.

## 2. Approach (TDD, computational sensors first)

Standard SPEC→Test→Fix cycle from CLAUDE.md (w02 workflow):

1. **Spec first**: `SPEC.md` defines REQ-001..REQ-013 in EARS (all 5 patterns
   used). REQ-001 is the docstring-rubric REQ. Architecture section declares
   per-file MUST/MUST-NOT and a one-directional import graph.
2. **Red M1**: failing `test_req_001_docstring_six_elements` asserts
   `process.__doc__` contains the 6 rubric substrings.
3. **Green M2**: rewrite `process` docstring matching `get_order`'s layout
   exactly (Purpose / Inputs / Side effects / Returns / Failure modes /
   Example). One commit, body `Closes REQ-001`.
4. **Behavior tests** (M3): REQ-002..005 for `process` (happy / empty /
   edge / return-type parametrized).
5. **Fixture + REQ-009..013** (M4): autouse `_reset_orders` in conftest.py
   restores `_orders` between tests via `clear() + update()` (identity-
   preserving). Five `cancel_order` tests cover success, two error paths,
   reason-length boundary at exactly 200, and the unmodified-on-error
   guarantee.
6. **REQ-006..008** (M5): three `get_order` tests (happy / malformed /
   not_found).
7. **Submission** (M6): this document + final sensor run.

## 3. Key decisions (defense fodder)

- **D1. MCP-level name kept as `process`.** README forbids renaming;
  user confirmed in Phase 1 Q&A that this applies to the
  `@mcp.tool(name=...)` decorator as well. The verb_noun rule from w03 is
  consciously sacrificed to the explicit constraint. Mitigation: the new
  docstring opens with a verb_noun-style summary line and explicitly names
  customer-order search as the routing trigger.
- **D2. REQ-001 sensor is computational, not LLM-as-judge.** The 6-element
  rubric is a structural property of the docstring text. A substring check
  on `process.__doc__` (`purpose`, `input`, `side effect`, `return`,
  `failure`, `example`, case-insensitive) is deterministic and survives
  in CI. LLM-as-judge would be flaky and slow for a property this
  structural (CLAUDE.md rule 4).
- **D3. One test file per tool, not one giant `test_server.py`.** Enforces
  ≤5 functions per file, gives the grader a clean REQ-ID → file mapping,
  and matches the architecture section in SPEC.md.
- **D4. `_reset_orders` fixture uses `clear() + update()`, not
  reassignment.** Module-level references to `_orders` (the one in
  `cancel_order`'s closure and the one imported in tests) stay valid.
  Reassignment would break the imported reference silently.
- **D5. Did not refactor `process`'s body.** README explicitly says
  "no behavior change required — the function body is correct as-is".
  The `import json` inside the function and the parameter name `x` are
  preserved despite being style smells; the constraint wins.

See `ASSUMPTIONS.md` for the 10 inferred-but-unstated facts I proceeded on.

## 4. Verification log

### Sensor 1 — `pytest tests/ -v` (final run)

```
15 passed in 0.31s

tests/test_cancel_order.py::test_req_009_success_marks_cancelled_and_records_reason PASSED
tests/test_cancel_order.py::test_req_010_unknown_order_returns_not_found PASSED
tests/test_cancel_order.py::test_req_011_already_cancelled_returns_already_cancelled PASSED
tests/test_cancel_order.py::test_req_012_reason_too_long_returns_error_and_leaves_order_unchanged PASSED
tests/test_cancel_order.py::test_req_013_reason_exactly_200_chars_is_accepted PASSED
tests/test_get_order.py::test_req_006_existing_id_returns_record PASSED
tests/test_get_order.py::test_req_007_malformed_id_returns_malformed_error PASSED
tests/test_get_order.py::test_req_008_unknown_well_formed_id_returns_not_found PASSED
tests/test_process.py::test_req_001_docstring_six_elements PASSED
tests/test_process.py::test_req_002_returns_matching_orders_as_json_list PASSED
tests/test_process.py::test_req_003_unknown_customer_returns_empty_json_list PASSED
tests/test_process.py::test_req_004_empty_string_returns_empty_json_list PASSED
tests/test_process.py::test_req_005_return_is_always_a_string[C-42] PASSED
tests/test_process.py::test_req_005_return_is_always_a_string[C-999] PASSED
tests/test_process.py::test_req_005_return_is_always_a_string[] PASSED
```

13 REQ-IDs → 15 test cases (REQ-005 parametrized over 3 inputs).

### Sensor 2 — `python -m py_compile broken_mcp_server.py`

Exit 0 (clean) after the docstring rewrite.

### Sensor 3 — `grep -rn "REQ-" tests/`

13 REQ-IDs each anchored in exactly one test function docstring. Plus
REQ-009..REQ-013 referenced in the `_reset_orders` fixture docstring (it
exists to support those REQs).

### Sensor 4 — `git log --oneline`

```
6b64065 test(mcp-server): cover get_order REQ-006..REQ-008
27874cc test(mcp-server): cover cancel_order REQ-009..REQ-013 + reset fixture
4ec0c60 test(mcp-server): cover process behavior REQ-002..REQ-005
c4ac7ba fix(mcp-server): rewrite process docstring against 6-element rubric
6adff4d test(mcp-server): add failing REQ-001 docstring rubric check
9b6747d docs(planning): add SPEC, PLAN, ASSUMPTIONS for process docstring fix
f00a7a7 Initial commit
```

Six logical commits on `feat-fix-process-docstring`, Conventional Commits
format, every commit body references the REQ-IDs it closes/refs.

## 5. Files touched

| Path | Change |
|------|--------|
| `broken_mcp_server.py` | `process` docstring rewritten (only). |
| `tests/conftest.py` | `_reset_orders` autouse fixture added. |
| `tests/test_process.py` | NEW — 5 functions, 7 cases (REQ-001..005). |
| `tests/test_get_order.py` | NEW — 3 cases (REQ-006..008). |
| `tests/test_cancel_order.py` | NEW — 5 cases (REQ-009..013). |
| `SPEC.md` | NEW — 13 REQs in EARS + Architecture + Non-Goals. |
| `PLAN.md` | NEW — 6-step execution plan + per-step sensor. |
| `ASSUMPTIONS.md` | NEW — A1..A10 inferred facts. |
| `SUBMISSION.md` | NEW — this document. |

Files explicitly NOT touched (per Non-Goals): `_orders` dict literal,
`process` signature/body, `get_order` / `cancel_order` definitions,
`pyproject.toml`, `requirements.txt`.

## 6. REQ-ID → test mapping

| REQ | Pattern | Test |
|-----|---------|------|
| REQ-001 | Ubiquitous | `test_process.py::test_req_001_docstring_six_elements` |
| REQ-002 | Event-Driven | `test_process.py::test_req_002_returns_matching_orders_as_json_list` |
| REQ-003 | Event-Driven | `test_process.py::test_req_003_unknown_customer_returns_empty_json_list` |
| REQ-004 | Unwanted | `test_process.py::test_req_004_empty_string_returns_empty_json_list` |
| REQ-005 | Ubiquitous | `test_process.py::test_req_005_return_is_always_a_string` (×3) |
| REQ-006 | Event-Driven | `test_get_order.py::test_req_006_existing_id_returns_record` |
| REQ-007 | Unwanted | `test_get_order.py::test_req_007_malformed_id_returns_malformed_error` |
| REQ-008 | Unwanted | `test_get_order.py::test_req_008_unknown_well_formed_id_returns_not_found` |
| REQ-009 | Event-Driven | `test_cancel_order.py::test_req_009_success_marks_cancelled_and_records_reason` |
| REQ-010 | Unwanted | `test_cancel_order.py::test_req_010_unknown_order_returns_not_found` |
| REQ-011 | State-Driven | `test_cancel_order.py::test_req_011_already_cancelled_returns_already_cancelled` |
| REQ-012 | Unwanted | `test_cancel_order.py::test_req_012_reason_too_long_returns_error_and_leaves_order_unchanged` |
| REQ-013 | Optional | `test_cancel_order.py::test_req_013_reason_exactly_200_chars_is_accepted` |

All 5 EARS patterns are exercised (Ubiquitous ×2, Event-Driven ×4,
Unwanted ×5, State-Driven ×1, Optional ×1).

## 7. Residual risk

- **Agent-in-the-loop eval was not run.** Sensors 1–4 verify the docstring
  is structurally correct and the tool behaves as documented, but only a
  real LLM-driven dispatch test (layer 3 of the w03 3-layer pyramid) can
  prove the fix actually fixes routing. Out of scope for a 60-min budget;
  flagged as known gap.
- **`process` Python-level name still violates w03 verb_noun rule.**
  Mitigated by docstring content but not eliminated. Lifting this
  constraint (with stakeholder approval) is the strongest next move.
- **Boundary at 200 chars is the only length tested.** 199 and 201 are
  implied by REQ-012/REQ-013 but not explicitly asserted. Low risk —
  `len > 200` is a simple comparison.
