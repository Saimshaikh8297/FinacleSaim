# Execution Plan — Module 1: `call_gemini()`

## Files that change
| File | Change |
|---|---|
| `gemini_client.py` | Fill the body of `call_gemini()` only. Every other line in the file stays exactly as given. |

## Files that do not change
`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module1.py`, `tests/conftest.py`, `pyproject.toml`.

---

## Unit of work

One function body. The logic, in order:

1. Record the start time with `time.time()`.
2. Define a nested helper `_call()` decorated with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4), reraise=True)`. The helper creates a `genai.Client`, calls `generate_content`, and returns the response.
3. Try `_call()`. If tenacity exhausts all 3 attempts, it re-raises the last exception; catch any `Exception` and raise `GeminiAPIError` with a short message.
4. Record the end time and compute `duration`.
5. Build and return the result dict.

**Why a nested helper?**
The `@traceable` decorator on `call_gemini()` creates one LangSmith trace per user message. Putting `@retry` on the same function would create a new trace on every attempt. A nested `_call()` lets all retry attempts sit inside one trace, which is what we want.

---

## Tests

The locked tests in `tests/test_module1.py` cover all requirements. No new tests are strictly needed. I will not add extra tests unless something outside the locked tests needs covering.

---

## What I will not do
- Change `MODEL_NAME`, any import, the `@traceable` line, or `GeminiAPIError`.
- Add logging of the API key or any secret value.
- Build any feature not asked for in this module.
