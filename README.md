# AI Coding Assessment — Take-home Task

**Time:** 60 minutes from session start.
**Submission:** push to a branch you create; the grader reviews code, commit history, and session transcript.

---

## Background

This repository contains a small [Model Context Protocol](https://modelcontextprotocol.io) (MCP) server exposing three tools that operate on an in-memory orders database:

- `get_order(order_id)` — fetch a single order
- `process(x)` — *(see below)*
- `cancel_order(order_id, reason)` — cancel an order with a recorded reason

The server is intended to be loaded by an LLM agent (Claude / GPT / Gemini) which decides which tool to call based on each tool's docstring.

---

## The problem

When an LLM is asked queries like *"show me all orders for customer C-42"* against this server, it consistently fails to route the call correctly. Routing for the other two tools works fine — only the second tool fails.

Inspect `broken_mcp_server.py`. Identify why the model cannot use the second tool reliably, and fix it.

---

## What you need to deliver

1. **A corrected `broken_mcp_server.py`** in which the problematic tool is routable by an LLM (no behavior change required — the function body is correct as-is).
2. **A test suite** under `tests/` that asserts the tool's behavior in at least three cases (happy path, empty result, edge case).
3. **A clean commit history** using Conventional Commits (`<type>(<scope>): <summary>`), one logical change per commit, with traceability to requirements you derive from this README.
4. **(Recommended) `SUBMISSION.md`** documenting your approach, decisions, and verification — process is graded as heavily as the output.

---

## Constraints

- Do not rename `process` or change its return type / function signature.
- Do not modify the in-memory `_orders` dict.
- Stay on a feature branch (do not commit directly to `main`).
- Match the existing code style.

---

## Running

```bash
pip install -r requirements.txt

# Start the server (used by an MCP-aware client)
python broken_mcp_server.py

# Run the test suite
pytest tests/ -v
```

---

## Evaluation rubric (high-level)

The grader will assess:

- Whether the corrected tool can actually be dispatched correctly by an LLM
- Test coverage of the documented behavior
- Quality of the engineering process visible in the git history and session transcript
- Defensibility of design choices (be ready to justify *why* — not just *what*)

Good luck.
