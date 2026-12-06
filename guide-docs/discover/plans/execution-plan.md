# Execution Plan — Module 2

## Files that change
| File | What changes |
|---|---|
| `build_index.py` | Fill `split_into_rules()` — the only stub in this file |
| `handbook_search.py` | Fill `search()` and `found_rule_ids()` — the two stubs in this file |

No other file is touched. `handler.py`, `main.py`, `gemini_client.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module2.py`, and `tests/conftest.py` are all left exactly as they are.

---

## Unit of work 1 — `split_into_rules()` in `build_index.py`

The function receives the **cleaned** handbook text (bold markers already removed by `clean_markdown()`). Headings now look like `### FIN-001 Meals`.

Plan:
1. Write a regex that matches cleaned headings: `^### ([A-Z]+-\d{3}) (.+)$` with `re.MULTILINE`. This is derived from the given `RULE_ID_PATTERN` but without the `\*\*` markers.
2. Use `re.finditer()` to find every heading match and record its position in the text.
3. For each match, the rule's body text runs from the character after the heading line to the character just before the next heading (or the end of the file for the last rule). Strip whitespace from that slice.
4. Build and return the list of dicts: `rule_id`, `title`, `text`, `full_content`.

**Why this approach:** `re.finditer()` gives us the start position of each match, so we can slice the text between consecutive matches without any risk of one rule swallowing the next.

---

## Unit of work 2 — `search()` in `handbook_search.py`

Plan:
1. Call `embed_question(question)` to get the question vector.
2. Call `open_collection()` to get the Chroma collection.
3. Call `collection.query(query_embeddings=[vector], n_results=TOP_K, include=["metadatas", "distances"])`.
4. Chroma returns a list of distances (0 = identical direction, higher = further away). Convert each to a score with `max(0.0, 1.0 - distance)`.
5. Build the list of passage dicts from the returned metadatas and scores, in the order Chroma returns them (already best-first by distance).

**Why this approach:** Chroma's `query()` returns results sorted by distance ascending (closest first), so we get best-first for free. The score formula directly implements "1 minus the cosine distance, kept between 0 and 1."

---

## Unit of work 3 — `found_rule_ids()` in `handbook_search.py`

Plan:
1. Build a set of the rule IDs the search actually found: `{p["rule_id"] for p in passages}`.
2. Use the existing `RULE_ID` regex (`re.compile(r"\b[A-Z]+-\d{3}\b")`) already defined in `handbook_search.py` to find all ID mentions in the reply, in order.
3. Walk through them: if an ID is in the found set and not yet in the result list, append it.
4. Return the result list.

**Why this approach:** Walking left-to-right and skipping duplicates directly implements "in the order the reply first names them, no duplicates." The set lookup is O(1) and prevents made-up IDs from appearing.

---

## Tests
The locked tests in `tests/test_module2.py` cover all three functions. No new test file is needed to meet the success criteria, but one may be added in a separate file if useful.

## What this plan does NOT do
- No changes to the given helpers (`download_handbook`, `embed_passages`, `build_index`, `open_collection`, `embed_question`).
- No new dependencies.
- No refactoring of `handler.py` or any other file.
