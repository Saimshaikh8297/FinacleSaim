# Code generation plan — Module 3a: `get_my_expense_claims` tool

One file changes: `finnacle_mcp_server/server.py`.

## Steps

- [x] **Step 1 — Add imports**
  Add `import csv` and `from pathlib import Path` near the top of `server.py`,
  alongside the existing imports. Both are standard library; no new package is
  needed.

- [x] **Step 2 — Add the empty-input Pydantic model**
  Add `GetMyExpenseClaimsInput(BaseModel)` with no fields after the existing
  `SearchHandbookInput` model. This model has no fields at all, which makes
  FastMCP produce a tool input schema with no `properties` — exactly what
  `test_the_tool_takes_no_inputs` checks.

- [x] **Step 3 — Add the tool function**
  Added `get_my_expense_claims(ctx: Context) -> str` decorated with `@mcp.tool()`.

- [x] **Step 4 — Verify no `print()` calls were added**
  Confirmed: no `print()` in the new code; all output goes through `logger`.

- [x] **Step 5 — Run the tests**
  `uv run pytest tests/test_module3a.py` — 7 passed in 9.34s.

- [x] **Step 6 — Run the manual checks**
  `uv run tools_check.py --as E017` — 1 claim, EXP-0033 only. Exit code 0.
  `uv run tools_check.py --as E012` — 2 claims, EXP-0031 and EXP-0027 only. Exit code 0.

- [x] **Step 7 — Run check.py**
  8/8 checks PASS. Exit code 1 is a pre-existing Windows encoding error in
  check.py's final decorative print (the checkmark symbol); every check line
  itself printed PASS.
