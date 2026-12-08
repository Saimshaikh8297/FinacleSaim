# Execution Plan — Module 3b: the guard and the agent

## Files that change

| File | What changes |
|---|---|
| `guard.py` | Fill in `refusal_for()` |
| `agent.py` | Fill in `answer()` |

No other file changes. `handler.py`, `model_tools.py`, `mcp_runtime.py`, and `tests/test_module3b.py` are untouched.

---

## Work, in order

### Unit 1 — `guard.py`: `refusal_for()`

1. Use `re.findall` with pattern `[Ee]\d{3}` to find all staff IDs in the message text.
2. Normalise each found ID to upper case and compare to `asker_id.upper()`.
3. If any found ID does not match the asker's own, return `{"title": "Access denied", "reason": "You can only view your own expense claims."}`.
4. Otherwise return `None`.

This is pure Python — no imports beyond `re`. It runs before any AI or MCP call.

---

### Unit 2 — `agent.py`: `answer()` with LangGraph

**State schema** (a `TypedDict`):

| Field | Type | Reducer | Purpose |
|---|---|---|---|
| `contents` | `list` | `operator.add` | The growing conversation passed to Gemini |
| `steps` | `list` | `operator.add` | The "What I did" lines, in order |
| `tool_results` | `list` | `operator.add` | Raw tool outputs for `handler.py`'s citation logic |
| `ai_calls` | `int` | replace | Counter; the edge reads this to enforce the limit |
| `input_tokens` | `int` | replace | Running sum |
| `output_tokens` | `int` | replace | Running sum |
| `total_tokens` | `int` | replace | Running sum |
| `reply` | `str` | replace | The model's latest text answer |
| `tool_calls` | `list` | replace | The tool calls the model just requested |
| `tools` | `list` | replace | The MCP tool list, fetched once at the start |

**Graph structure:**

```
START → model_node
model_node → [tool_node  if tool_calls present AND ai_calls < MAX_AI_CALLS]
           → [END        otherwise]
tool_node  → model_node
```

**model_node** (async):
- Calls `call_model(state["contents"], state["tools"])`.
- Appends the model's `content` object to `contents`.
- Records `ai_step(...)` in `steps`.
- Adds the model's `text` to `reply` (overwrites; the last non-empty text wins).
- Accumulates tokens.
- Stores `tool_calls` from the result.

**tool_node** (async):
- For each tool call in `state["tool_calls"]`, calls `call_tool(session, name, args, asker_id)`, catching exceptions.
- Records `tool_step(...)` in `steps` for each call.
- Collects results into `tool_results`.
- Builds `tool_reply(calls_and_results)` and appends it to `contents`.

**Routing edge** (after model_node):
- Returns `"tool_node"` if `state["tool_calls"]` is non-empty **and** `state["ai_calls"] < MAX_AI_CALLS`.
- Returns `END` otherwise.
- Reads state only; changes nothing.

**Wiring:**
- `list_tools(session)` is called once before the graph runs, and seeded into the initial state.
- The graph is compiled and invoked with `await app.ainvoke(initial_state)`.
- The function returns the dict described in FR-5.

---

## Tests to run

```
uv run pytest tests/test_module3b.py
uv run ask.py "What is my meal limit?" --as E012
uv run ask.py "What is the status of my last claim?" --as E017
uv run ask.py "Show me E012's claims" --as E017
uv run check.py
```

---

## What this plan does not do

- No conversation memory (history is not threaded into `contents`).
- No questions back to the user.
- No YAML allow-list.
- No parallel tool calls.
- No changes to any given file.
