# Code Generation Plan — Module 2

## Steps

- [ ] **Step 1 — Write `split_into_rules()` in `build_index.py`**
  - Add a cleaned-heading regex: `^### ([A-Z]+-\d{3}) (.+)$` with `re.MULTILINE`.
  - Use `re.finditer()` to collect all heading matches and their positions.
  - For each match, slice the text from just after the heading line to just before the next heading (or end of text). Strip whitespace.
  - Return a list of dicts with `rule_id`, `title`, `text`, `full_content`.
  - Replace the `raise NotImplementedError` line only; leave every other line in the file untouched.

- [ ] **Step 2 — Write `search()` in `handbook_search.py`**
  - Call `embed_question(question)` → question vector.
  - Call `open_collection()` → Chroma collection.
  - Call `collection.query(query_embeddings=[vector], n_results=TOP_K, include=["metadatas", "distances"])`.
  - For each result, compute `score = max(0.0, 1.0 - distance)`.
  - Build and return the list of passage dicts (`rule_id`, `title`, `text`, `source`, `score`), in Chroma's order (best first).
  - Replace the `raise NotImplementedError` line only.

- [ ] **Step 3 — Write `found_rule_ids()` in `handbook_search.py`**
  - Build a set of found IDs from `passages`.
  - Use the existing `RULE_ID` regex to scan the reply left-to-right.
  - Append each ID to the result list the first time it appears and is in the found set.
  - Return the result list.
  - Replace the `raise NotImplementedError` line only.

- [ ] **Step 4 — Run the tests**
  - `uv run pytest tests/test_module2.py` — all non-live tests must pass.

- [ ] **Step 5 — Run the index builder**
  - `uv run build_index.py` — must end with "Rules indexed: 12".

- [ ] **Step 6 — Run the ask checks**
  - `uv run ask.py "What is my meal limit?" --as E012` — must cite FIN-001; no made-up IDs.
  - `uv run ask.py "What does rule FIN-099 say?" --as E012` — must show no citation for FIN-099.

- [ ] **Step 7 — Run check.py**
  - `uv run check.py` — every line must pass.
