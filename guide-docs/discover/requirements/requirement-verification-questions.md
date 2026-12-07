# Requirement verification questions — Module 3a

Before I write the requirements document I want to confirm two points. Everything
else is already fixed by the locked test file and the rules in the prompt.

---

## Q1 — What column decides the sort order "newest first"?

The CSV has two date columns: `expense_date` (the date the expense happened) and
`submitted_on` (the date the employee filed the claim). I need to pick one to sort
by. For E012's two claims the order differs depending on which column I use:

| claim_id  | expense_date | submitted_on |
|-----------|--------------|--------------|
| EXP-0027  | 2026-11-20   | 2026-11-21   |
| EXP-0031  | 2026-12-02   | 2026-12-02   |

The locked test asserts the order is `["EXP-0031", "EXP-0027"]`, which is
descending on **either** column for these two rows. Both columns give the same
answer here, so the test doesn't distinguish them. I'll sort by `submitted_on`
(the filing date) because that is the more natural meaning of "newest claim".

**My assumption:** sort descending by `submitted_on`.

A. Sort by `submitted_on` (filing date) descending — **recommended**: what an
   employee would call "my most recent submission".
B. Sort by `expense_date` (when the expense happened) descending.
C. Sort by `claim_id` descending (lexicographic, e.g. EXP-0033 before EXP-0027).
D. Other (please describe).

[Answer]:A

---

## Q2 — Should the `decided_by` field appear in the returned JSON?

The CSV contains a `decided_by` column (the approver ID or empty for pending
claims). The locked test checks that eight named fields exist
(`claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`,
`status`, `submitted_on`) but does **not** check for or against `decided_by`.

**My assumption:** include `decided_by` because it is in the CSV and hiding a
field that exists in the data needs an explicit reason. For a pending claim it
will be an empty string.

A. Include `decided_by` — **recommended**: return all CSV columns.
B. Exclude `decided_by` — only return the eight fields the test checks.
C. Other (please describe).

[Answer]: A

---

## Assumptions I am already making (no question needed)

- The tool reads `data/expense_claims.csv` relative to the project root, the same
  way `search_handbook` reads handbook files.
- Amounts are stored as integers in the CSV and returned as integers (the test
  doesn't check the type, but integers are consistent with the data).
- An employee with no claims gets an empty list `[]` (confirmed by
  `test_an_unknown_employee_gets_no_claims`).
- A call with no `asker_id` in `_meta` raises a `ValueError` with the word
  "asker" in the message (confirmed by `test_a_call_with_no_asker_is_refused`).
- Only `finnacle_mcp_server/server.py` changes; no other file is touched.
