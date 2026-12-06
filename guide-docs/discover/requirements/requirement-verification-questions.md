# Requirement Verification Questions — Module 2

Answer by filling in each `[Answer]:` line. You don't need to change anything else.

---

## Q1 — What to do when fewer than TOP_K passages exist in the index

If the index holds fewer than 5 rules (the current TOP_K), `search()` can either return however many exist or raise an error.

- A. Return however many passages exist (could be fewer than TOP_K). ✅ **Recommended** — the tests use a 4-rule fake index and expect results, so this is what the tests require.
- B. Raise an error if the index has fewer than TOP_K passages.
- C. Pad the results with empty dicts to always return exactly TOP_K.
- D. Other (please describe).

[Answer]: A

---

## Q2 — Score when Chroma returns a distance slightly above 1.0

Cosine distance from Chroma is theoretically 0–2, though in practice it stays near 0–1. The prompt says "kept between 0 and 1". Should `1 - distance` be clamped (so a distance of 1.05 gives score 0.0, not −0.05)?

- A. Yes, clamp: `max(0.0, 1.0 - distance)`. ✅ **Recommended** — matches "kept between 0 and 1" in the rules and avoids a negative score reaching the UI.
- B. No, return `1 - distance` as-is and let the caller deal with negatives.
- C. Raise an error if the distance is out of range.
- D. Other (please describe).

[Answer]:A

---

## Q3 — Order of citations when a rule is named more than once in the reply

`found_rule_ids()` must return IDs "in the order the reply first names them." If the reply says "FIN-001 … FIN-003 … FIN-001 again", the list should be `["FIN-001", "FIN-003"]` (first appearance only, no duplicates).

- A. Yes: first appearance wins, duplicates are dropped. ✅ **Recommended** — this is what "first names them" means and what the test `test_only_rule_ids_the_search_found_are_kept` expects.
- B. Keep every occurrence (duplicates allowed).
- C. Sort alphabetically after deduplication.
- D. Other (please describe).

[Answer]: A

---

## Q4 — Rule text: should the heading line itself be included in `text`?

The docstring says "text runs from the end of its heading to the start of the next heading." The test checks `"2,500" in meals["text"]` and `meals["full_content"].startswith("FIN-001 Meals")`, which shows `text` is the body only and `full_content` prepends the ID and title.

- A. `text` is the body only (no heading line); `full_content = f"{rule_id} {title}\n\n{text}"`. ✅ **Recommended** — matches docstring and test assertions exactly.
- B. `text` includes the heading line as well.
- C. Other (please describe).

[Answer]: A

---

## Q5 — What counts as an "assumption" you should know about

I am making two assumptions that could change the design. Please confirm or redirect:

**Assumption 1:** `RULE_ID_PATTERN` (`### \*\*([A-Z]+-\d{3}) (.+?)\*\*`) is applied to the *raw* (not yet cleaned) text, because `clean_markdown()` is called *before* `split_into_rules()` in `main()`. After cleaning, the headings look like `### FIN-001 Meals` (bold markers removed). So I will write `split_into_rules()` to handle the **cleaned** form of headings, and I will derive a second regex from `RULE_ID_PATTERN` that matches the cleaned form.

**Assumption 2:** The handbook text passed to `split_into_rules()` in the tests is also cleaned first (`build_index.clean_markdown(HANDBOOK.read_text(...))`), so the same cleaned-heading regex works for both production and test.

- A. Both assumptions are correct — proceed. ✅ **Recommended**
- B. One or both are wrong — please describe what I misread.

[Answer]:

