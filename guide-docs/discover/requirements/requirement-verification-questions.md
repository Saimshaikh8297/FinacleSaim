# Requirement Verification Questions — Module 1

Before I write the requirements document I need answers to the questions below.
Mark your choice by filling in the `[Answer]:` line under each question.

---

## Q1 — What should `call_gemini()` return when Gemini sends back an empty text field?

The docstring says return `""` for the reply if there is none.
The tests only check the happy path (`"Hello from Gemini."`), so this edge case isn't tested.

- A. Return `""` for `reply` and still return the real token counts. *(recommended — matches the docstring and keeps LangSmith data clean)*
- B. Raise `GeminiAPIError` immediately.
- C. Retry until text appears or attempts are exhausted.
- D. Other (please describe).

[Answer]: A 

---

## Q2 — Should retries happen on **every** exception, or only on specific ones?

Tenacity retries on any exception by default.
The tests raise a plain `RuntimeError("503 …")`, so the tests pass either way.

- A. Retry on any exception — simpler, matches the tests. *(recommended — the prompt says nothing about filtering)*
- B. Retry only on network-level exceptions (e.g., `google.api_core.exceptions.ServiceUnavailable`).
- C. Retry only on exceptions whose message contains "503" or "overloaded".
- D. Other (please describe).

[Answer]:A

---

## Q3 — `MODEL_NAME` is currently `"gemini-3.5-flash-lite"`. Does that name need to stay exactly as it is, or should I verify it on PyPI / the Gemini docs?

The rules say "follow the module's prompt exactly … if you believe a pinned version is wrong, check the package index."
`gemini-3.5-flash-lite` is not a known public Gemini model name (the real names are `gemini-1.5-flash`, `gemini-2.0-flash-lite`, etc.).
The tests use a fake client, so the name doesn't matter for passing tests — but it does matter for the live `ask.py` run.

- A. Leave it as `"gemini-3.5-flash-lite"` — the given file says not to change `MODEL_NAME`. *(recommended — the task says only the body of `call_gemini()` is mine; `MODEL_NAME` is "given")*
- B. Change it to the real model name that the live Gemini API accepts.
- C. Other (please describe).

[Answer]:A

---

## Assumptions I am making (please correct any that are wrong)

1. **Only `gemini_client.py` changes.** The task says the given files are locked, and the checklist confirms it.
2. **`tenacity` decorates the inner helper, not `call_gemini()` itself.** The `@traceable` decorator is already on `call_gemini()` and must stay there. I will wrap the actual API call in a nested helper decorated with `@retry(...)`, so tenacity's retry loop runs inside a single LangSmith trace.
3. **Duration covers the whole attempt including retries.** I'll start the timer before the first attempt and stop it after success or final failure.
4. **`uv run ask.py` and `uv run check.py` both need a real `GEMINI_API_KEY` in `.env`.** The unit tests use a fake client and need no key.
5. **The `@traceable` line and all imports in `gemini_client.py` stay exactly as given.** I add no new imports beyond what's already there.
