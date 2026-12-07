# Requirements — Module 3a: `get_my_expense_claims` tool

## Goal

Add one MCP tool to `finnacle_mcp_server/server.py` that lets an employee ask
the desk about their own expense claims. The single most important property: an
employee must never be able to see another employee's claims, regardless of how
the question is worded.

---

## Functional requirements

**FR-1 Return own claims only.**
The tool returns a JSON list of expense claims whose `employee_id` matches the
asker. It returns an empty list when the asker has no claims.

**FR-2 Newest first.**
Claims are sorted descending by `expense_date` (the date the expense happened). This is
"newest claim" from the employee's point of view.

**FR-3 All CSV fields returned.**
Each claim object contains every column from `data/expense_claims.csv`:
`claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`,
`status`, `decided_by`, `submitted_on`. Dates are formatted YYYY-MM-DD; amounts
are integers in rupees; `decided_by` is an empty string for pending claims.

**FR-4 No inputs.**
The tool accepts no arguments at all. A Pydantic model with no fields enforces
this. The AI model therefore has no field it could use to name an employee.

**FR-5 Asker from `_meta` only.**
The tool reads who is asking with
`getattr(ctx.request_context.meta, "asker_id", None)` — from the system
metadata set by `mcp_runtime.py`, never from any argument.

**FR-6 Missing asker is an error.**
If `asker_id` is `None` (no metadata was provided), the tool raises a
`ValueError` whose message contains the word "asker". The MCP framework
converts this into an error response the caller can detect.

---

## Guardrails — what must never happen and how the code enforces it

| What must never happen | How the code prevents it |
|---|---|
| Employee A sees Employee B's claims | The tool ignores all arguments; identity comes only from `_meta`, which the desk (not the model) sets. |
| The model can pass an employee ID | The tool's input schema has no properties — confirmed by a Pydantic model with no fields. |
| A call with no identity succeeds | `asker_id is None` raises `ValueError` before any data is read. |
| Anything printed to stdout | All logging uses `logger` (which writes to stderr); no `print()` calls. |

---

## How each requirement will be tested

| Requirement | Test |
|---|---|
| FR-1 (own claims only) | `test_an_employee_sees_only_their_own_claims`: E017 gets exactly `["EXP-0033"]`. |
| FR-1 (empty list) | `test_an_unknown_employee_gets_no_claims`: E999 gets `[]`. |
| FR-2 (newest first) | `test_claims_come_newest_first`: E012 gets `["EXP-0031", "EXP-0027"]`. |
| FR-3 (all fields) | `test_each_claim_has_the_described_fields`: checks all 8 required fields plus correct date format. |
| FR-4 (no inputs) | `test_the_tool_takes_no_inputs`: the tool's `inputSchema` has no `properties`. |
| FR-5 / FR-6 (asker from meta, error if absent) | `test_a_call_with_no_asker_is_refused`: `isError` is true and message contains "asker". |
| Tool exists | `test_the_tool_exists`: tool name appears in `session.list_tools()`. |
| Manual checks | `uv run tools_check.py --as E017` and `--as E012`; `uv run check.py`. |

---

## Scope

Only `finnacle_mcp_server/server.py` changes. No other file is modified.
Part 3b (the agent that decides when to call this tool) is out of scope here.
