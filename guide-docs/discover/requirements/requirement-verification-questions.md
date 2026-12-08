# Requirement Verification Questions — Module 3b

Before I write the requirements, I have three questions. I've marked my recommended option for each and explained why in one sentence.

---

## Q1 — What should the guard's refusal message say?

The guard needs a `title` and a `reason` string to send back. The test checks that both are non-empty strings, but doesn't pin the exact words.

**Options:**

- **A.** Title: `"Access denied"`, Reason: `"You can only view your own expense claims."` ✅ *Recommended — plain, accurate, and not alarming.*
- **B.** Title: `"Privacy restriction"`, Reason: `"Viewing another employee's claims is not permitted."`
- **C.** Title: `"Unauthorised request"`, Reason: `"Staff ID <X> does not match your login."`
- **D.** Title: `"Request refused"`, Reason: `"You may not ask about another employee's data."`
- **E.** Other (please describe)

[Answer]: A

---

## Q2 — How should the agent handle a tool call that fails (the tool raises an exception)?

`model_tools.tool_step()` already has a branch for exceptions (`isinstance(result, Exception)`). The question is what happens to the conversation after a failed tool call.

**Options:**

- **A.** Add the failed tool step to the steps list, then continue the loop (send the error back to the model so it can try something else or answer anyway). ✅ *Recommended — matches the helper's design and lets the model recover gracefully.*
- **B.** Add the failed tool step and immediately stop the loop, returning whatever reply the model gave so far (empty string if none).
- **C.** Raise the exception so `handler.py`'s `except` block turns it into a "something went wrong" message.
- **D.** Other (please describe)

[Answer]: A

---

## Q3 — When the agent hits the 4-call limit and the model's last call was a tool request (no text), what should `reply` be?

The docstring says `""` if the model stopped at the limit without a text answer. The test `test_the_agent_stops_after_four_ai_calls` only checks that `model.calls <= 4`; it does not check the reply value. `handler.py` turns an empty reply into `"I couldn't answer that here. Please contact the Finance team."`.

**Options:**

- **A.** Return `reply: ""` (empty string). `handler.py` will show the Finance team fallback. ✅ *Recommended — matches the docstring and keeps the agent simple.*
- **B.** Return a hard-coded apology string such as `"I could not complete your request within the step limit."`.
- **C.** Other (please describe)

[Answer]: A

---

## Assumptions I am making (no question needed, but please correct me if wrong)

1. **Staff ID pattern** is `E` (or `e`) followed by exactly three digits, e.g. `E012`, `e012`. The test uses `E012`, `e012`, `E013`, `E017` — all match `[Ee]\d{3}`.
2. **The LangGraph `StateGraph`** in version 1.2.16 uses `TypedDict` for state, `add_node()`, `add_edge()`, `add_conditional_edges()`, and `compile().ainvoke()`. I will verify the API matches this version before writing code.
3. **`call_model` and `call_tool`** are imported into `agent.py` from `model_tools` (the test monkeypatches both `model_tools.call_model` and `agent.call_model`, so I must import the name directly into `agent.py`'s namespace: `from model_tools import call_model, call_tool`).
4. **`list_tools`** is called once at the start of `answer()`, not on every AI call, to avoid extra MCP round-trips.
5. **Tool calls are run sequentially**, not in parallel, because the MCP session is not thread-safe and there is typically one tool call per turn with this model.
