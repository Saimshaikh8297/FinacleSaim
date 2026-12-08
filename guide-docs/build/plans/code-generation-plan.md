# Code Generation Plan — Module 3b: the guard and the agent

## `guard.py`

- [x] **Step 1** — Import `re` at the top of `guard.py`.
- [x] **Step 2** — In `refusal_for()`, use `re.findall(r"[Ee]\d{3}", text)` to collect all staff IDs mentioned in the message.
- [x] **Step 3** — For each found ID, compare `id.upper()` to `asker_id.upper()`. If any does not match, return `{"title": "Access denied", "reason": "You can only view your own expense claims."}`.
- [x] **Step 4** — If the loop finishes with no foreign ID found, return `None`.

## `agent.py`

- [x] **Step 5** — Add imports: `operator`, `Annotated`, `TypedDict` from `typing`; `StateGraph`, `END` from `langgraph.graph`; and `from model_tools import call_model, call_tool, list_tools, tool_reply, ai_step, tool_step` (importing by name so the test's monkeypatch reaches them).

- [x] **Step 6** — Define the `AgentState` `TypedDict`. Fields that accumulate across nodes use `Annotated[list, operator.add]`; scalar fields (counters, the reply, the current tool calls, the tools list) use plain types and are replaced each step:
  ```
  contents:      Annotated[list, operator.add]
  steps:         Annotated[list, operator.add]
  tool_results:  Annotated[list, operator.add]
  ai_calls:      int
  input_tokens:  int
  output_tokens: int
  total_tokens:  int
  reply:         str
  tool_calls:    list
  tools:         list
  ```

- [x] **Step 7** — Write `async def _model_node(state)`. It calls `await call_model(state["contents"], state["tools"])`, then returns a dict updating: `contents` (the model's `content` object in a one-item list), `steps` (one `ai_step`), `reply` (the result's `text`, kept only if non-empty — use `result["text"] or state["reply"]`), `ai_calls` (+1), `input_tokens`/`output_tokens`/`total_tokens` (running sums), and `tool_calls` (the result's `tool_calls` list).

- [x] **Step 8** — Write `async def _tool_node(state, session, asker_id)`. For each call in `state["tool_calls"]`, call `await call_tool(session, call.name, dict(call.args), asker_id)` inside a `try/except Exception`. Collect `(call, result_or_exception)` pairs. Build the step and tool_result for each. Append `tool_reply(pairs)` to `contents`. Return a dict updating: `contents`, `steps`, `tool_results`.

- [x] **Step 9** — Write the routing function `_route(state)`. Returns `"tool_node"` if `state["tool_calls"]` is non-empty **and** `state["ai_calls"] < MAX_AI_CALLS`; otherwise returns `END`. No state changes here.

- [x] **Step 10** — In `answer()`: call `tools = await list_tools(session)` once. Build the graph: `StateGraph(AgentState)`, add `"model_node"` and `"tool_node"`, set entry point to `"model_node"`, add conditional edges from `"model_node"` using `_route`, add a fixed edge from `"tool_node"` back to `"model_node"`. Compile with `app = graph.compile()`.

- [x] **Step 11** — Seed the initial state and invoke: `initial = {"contents": [types.Content(role="user", parts=[types.Part(text=text)])], "steps": [], "tool_results": [], "ai_calls": 0, "input_tokens": 0, "output_tokens": 0, "total_tokens": 0, "reply": "", "tool_calls": [], "tools": tools}`. Then `final = await app.ainvoke(initial)`.

- [x] **Step 12** — Return the result dict from `answer()` using the fields from `final`: `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results`.

## Note on `_tool_node` and closures

`_tool_node` needs `session` and `asker_id`, which are not in the graph state. The clean way in LangGraph 1.2.16 is to define it as an inner `async def` inside `answer()`, where it closes over `session` and `asker_id` naturally. The model node has no such dependency and can be a module-level function, but defining it inside `answer()` too keeps the code self-contained.
