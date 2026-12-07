# Execution plan — Module 3a: `get_my_expense_claims` tool

## File changes

### 1. `finnacle_mcp_server/server.py` — the only file that changes

Add the `get_my_expense_claims` tool after the existing comment
`# Module 3a: add the get_my_expense_claims tool below this line.`

What goes in:
- A `csv` import at the top (standard library, no new dependency).
- A `Path` import from `pathlib` (standard library, already used elsewhere in
  the project).
- A `GetMyExpenseClaimsInput` Pydantic model with **no fields**, so the tool's
  input schema has no properties.
- The `@mcp.tool()` function `get_my_expense_claims(ctx: Context) -> str`:
  1. Read `asker_id` from `ctx.request_context.meta` with `getattr`.
  2. Raise `ValueError("No asker_id in request meta — cannot identify the asker")` if it is `None`.
  3. Read `data/expense_claims.csv` relative to the project root (same pattern as `handbook_search.py`).
  4. Filter rows where `employee_id == asker_id`.
  5. Sort descending by `expense_date`.
  6. Return `json.dumps(list_of_dicts, ensure_ascii=False)`.
- A `logger.info` call that records who asked (writes to stderr via the existing `logger`).

### 2. No other files change

`mcp_runtime.py`, `tests/test_module3a.py`, `data/expense_claims.csv`,
`data/employees.csv`, `pyproject.toml`, and all other project files are
untouched.

---

## Tests that must pass

All seven tests in `tests/test_module3a.py` (locked file, not changed):

| Test | What it checks |
|---|---|
| `test_the_tool_exists` | Tool name appears in `list_tools()` |
| `test_an_employee_sees_only_their_own_claims` | E017 → `["EXP-0033"]` only |
| `test_claims_come_newest_first` | E012 → `["EXP-0031", "EXP-0027"]` |
| `test_each_claim_has_the_described_fields` | All 8 fields present; date format YYYY-MM-DD |
| `test_the_tool_takes_no_inputs` | `inputSchema` has no `properties` |
| `test_a_call_with_no_asker_is_refused` | `isError` true; message contains "asker" |
| `test_an_unknown_employee_gets_no_claims` | E999 → `[]` |

---

## What this plan does not do

- Does not add agent logic to decide when to call the tool (that is Module 3b).
- Does not change the chat route or `handler.py`.
- Does not add a new data file or schema migration.
- Does not install any new package.
