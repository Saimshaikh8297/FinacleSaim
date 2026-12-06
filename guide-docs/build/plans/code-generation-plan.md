# Code Generation Plan — Module 1: `call_gemini()`

## Steps

- [x] **Step 1 — Write the body of `call_gemini()` in `gemini_client.py`**

  Replace the single `raise NotImplementedError(...)` line with:

  1. `start = time.time()` — record start time before any attempt.
  2. Define nested `_call()` with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4), reraise=True)`:
     - Create `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`.
     - Call `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`.
     - Return `response`.
  3. `try: response = _call()` — if tenacity re-raises after 3 attempts, catch `Exception` and raise `GeminiAPIError("Gemini failed after 3 attempts")`.
  4. `duration = time.time() - start`.
  5. Read `usage = response.usage_metadata` and build the return dict:
     ```python
     {
         "reply": response.text or "",
         "usage_metadata": {
             "input_tokens":  usage.prompt_token_count,
             "output_tokens": usage.candidates_token_count,
             "total_tokens":  usage.total_token_count,
         },
         "duration": duration,
     }
     ```

- [x] **Step 2 — Run the unit tests**

  `uv run pytest tests/test_module1.py`
  All 6 tests pass; the live test is skipped. Quote the summary line.

- [x] **Step 3 — Run `ask.py` for a live reply**

  `uv run ask.py "What is FinnacleDesk?" --as E012`
  Confirm the JSON output contains `reply` (non-empty) and `usage` with token counts above zero.

- [x] **Step 4 — Run `check.py`**

  `uv run check.py`
  Every line reads PASS. Quote the full output.

## Checklist against `checklists/module-1.md` (Code generation plan section)

| Item | How the plan satisfies it |
|---|---|
| Uses `genai.Client(...).models.generate_content(model=MODEL_NAME, contents=..., config=types.GenerateContentConfig(system_instruction=...))` | Step 1, item 2 |
| Retry allows 3 attempts with growing wait (`stop_after_attempt(3)`, `wait_exponential`) | Step 1, item 2 — `reraise=True` ensures the exception propagates for the outer catch |
| `@traceable` line above `call_gemini()` stays as given | We only replace the body; the decorator line is never touched |
