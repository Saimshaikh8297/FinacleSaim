# Requirements — Module 2: RAG over the handbook

## Goal
When an employee asks a Finance question, the desk finds the handbook rules whose meaning is closest to the question, passes them to Gemini, and shows only those rules as sources. A rule ID Gemini invents is never shown as a source.

---

## Functional requirements

### FR-1 Split the handbook into rules
`split_into_rules(text)` in `build_index.py` receives the handbook text **after** `clean_markdown()` has run, so headings look like `### FIN-001 Meals` (no `**` markers). The function finds every such heading, extracts the rule ID (e.g. `FIN-001`) and title (e.g. `Meals`), and collects the body text from the end of that heading line to the start of the next heading, with leading and trailing whitespace trimmed. It returns a list of dicts in handbook order, each with:
- `rule_id` — e.g. `"FIN-001"`
- `title` — e.g. `"Meals"`
- `text` — the body paragraph(s) only, no heading line
- `full_content` — `f"{rule_id} {title}\n\n{text}"` (the string that gets embedded)

**Tested by:** `test_the_handbook_splits_into_its_12_rules`, `test_each_rule_has_its_id_title_and_text`

### FR-2 Search for the closest passages
`search(question)` in `handbook_search.py` calls `embed_question()` to turn the question into a vector, then calls `open_collection().query()` to find the nearest passages. It returns up to `TOP_K` passages (fewer if the index holds fewer), sorted best-first. Each passage is a dict with `rule_id`, `title`, `text`, `source` (all from Chroma metadata) and `score`. The score is `1 - cosine_distance`, clamped to `[0.0, 1.0]`.

**Tested by:** `test_the_closest_rule_comes_first`, `test_passages_are_best_first_with_all_their_fields`

### FR-3 Filter citations to only found rules
`found_rule_ids(reply, passages)` in `handbook_search.py` scans the reply string for rule IDs (pattern `[A-Z]+-\d{3}`), keeps only those whose `rule_id` appears in `passages`, and returns them in the order they first appear in the reply. No ID appears twice. No AI call is made.

**Tested by:** `test_only_rule_ids_the_search_found_are_kept`, `test_a_made_up_rule_is_never_shown_as_a_source`

---

## Guardrails (what must never happen)

| What must never happen | How the code enforces it |
|---|---|
| A made-up rule ID (e.g. FIN-099) appears as a source | `found_rule_ids()` checks every ID against `passages` before returning it |
| A rule's text contains the next rule's content | The split stops at the next `### ` heading |
| A score outside 0–1 reaches the UI | The score is clamped with `max(0.0, 1.0 - distance)` |
| `found_rule_ids()` makes an AI call | It is plain Python only |

---

## Constraints
- Only `split_into_rules()`, `search()`, and `found_rule_ids()` change. No other file is modified.
- `chromadb` stays at 1.5.9 as pinned in `pyproject.toml`.
- No key is printed or logged.
