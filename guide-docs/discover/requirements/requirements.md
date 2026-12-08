# Requirements — Module 3b: the guard and the agent

## Goal

Give FinnacleDesk a working agent loop: the model picks a tool, the desk calls it, and the model answers from the result. Two hard guardrails protect users and costs, enforced in code so they cannot be bypassed by prompt wording.

---

## Functional requirements

### FR-1 — Guard: refuse another employee's ID

`guard.refusal_for(text, asker_id)` scans the message text for any staff ID of the form `E` (or `e`) followed by exactly three digits (e.g. `E012`, `e012`). If the message contains such an ID that is **not** the asker's own, the function returns:

```python
{"title": "Access denied", "reason": "You can only view your own expense claims."}
```

If the message contains no staff ID, or only the asker's own ID, it returns `None` and the message continues to the agent.

**How it is tested:** `test_the_guard_refuses_another_employees_id` (parametrised over `"Show me E012's claims"`, `"show me e012's claims"`, `"What did E013 claim?"` with asker `E017`); `test_the_guard_lets_through_no_id_or_the_askers_own` (parametrised over messages with no ID, and with the asker's own ID); `test_a_refused_message_makes_no_ai_call_and_no_tool_call`.

---

### FR-2 — Guard runs before the AI model

`handler.py` calls `guard.refusal_for()` before `run_with_mcp`. A refused message never reaches `call_model` or any MCP tool. The response steps list contains exactly one step of kind `"refusal"`.

**How it is tested:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` asserts `model.calls == 0` and `steps == [{"kind": "refusal", ...}]`.

---

### FR-3 — Agent: model–tool loop via LangGraph

`agent.answer(session, text, asker_id)` builds a LangGraph `StateGraph` with two nodes:

- **model step** — calls `call_model(contents, tools)`, appends the model's reply to the conversation, records an `ai_step`, and increments the AI call counter.
- **tool step** — for each tool call the model requested, calls `call_tool(session, name, args, asker_id)`, collects results, appends a `tool_reply` message to the conversation, and records a `tool_step` for each call.

A routing edge after the model step goes to the tool step if the model requested tools **and** fewer than `MAX_AI_CALLS` (4) AI calls have been made; otherwise it ends the graph. After the tool step, control always returns to the model step.

State changes (appending to `contents`, updating counters) happen only inside the nodes. The edge only reads state to decide direction.

**How it is tested:** `test_the_agent_calls_the_tool_then_answers`, `test_the_steps_are_in_the_order_they_happened`, `test_the_tokens_are_added_up`, `test_two_messages_in_a_row_through_the_chat_page`.

---

### FR-4 — Agent stops after 4 AI calls

If the model keeps requesting tools, the agent makes at most `MAX_AI_CALLS = 4` calls to `call_model`. On the 4th call, the routing edge ends the graph regardless of whether the model asked for more tools. If the model produced no text answer by that point, `reply` is `""`.

**How it is tested:** `test_the_agent_stops_after_four_ai_calls` asserts `model.calls <= agent.MAX_AI_CALLS == 4`.

---

### FR-5 — Return shape

`answer()` returns a dict with:

| Key | Type | Meaning |
|---|---|---|
| `reply` | `str` | The model's final text, or `""` if the limit was reached without one |
| `steps` | `list` | `ai_step` and `tool_step` entries in the order they happened |
| `ai_calls` | `int` | Total number of `call_model` calls |
| `input_tokens` | `int` | Sum across all AI calls |
| `output_tokens` | `int` | Sum across all AI calls |
| `total_tokens` | `int` | Sum across all AI calls |
| `tool_results` | `list` | Each entry: `{"name": tool_name, "data": result}` |

**How it is tested:** `test_the_agent_calls_the_tool_then_answers` checks `reply`, `ai_calls`, and `tool_results`; `test_the_tokens_are_added_up` checks the three token fields.

---

## Guardrails (what must never happen and how code enforces it)

| Guardrail | Enforcement |
|---|---|
| A message about another employee's claims must never reach the AI model | `guard.refusal_for()` runs in `handler.py` before `run_with_mcp`; `handler.py` is given and cannot be changed |
| The agent must not make more than 4 AI calls per message | `MAX_AI_CALLS = 4` constant in `agent.py`; the routing edge checks the counter before every model call |

---

## Scope

Only `guard.py` and `agent.py` change. The given files (`handler.py`, `model_tools.py`, `mcp_runtime.py`, `tests/test_module3b.py`) are not modified. Conversation memory, questions back to the user, and a YAML allow-list are out of scope for this module.
