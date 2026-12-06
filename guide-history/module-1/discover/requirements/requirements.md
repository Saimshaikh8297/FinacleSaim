# Requirements — Module 1: `call_gemini()`

## Goal
Fill the body of `call_gemini(message_text, system_instruction)` in `gemini_client.py` so that FinnacleDesk can send a question to Gemini and get back an answer with real token counts. The function must retry when Gemini is busy and report accurate usage numbers so LangSmith can calculate cost correctly.

---

## Functional requirements

### FR-1 — Make the Gemini call
`call_gemini()` creates a `genai.Client` using the key from `GEMINI_API_KEY` in `.env`, then calls `client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`.

**Test:** `test_it_sends_the_question_and_the_instruction` — checks the model name, the contents, and the config object.

### FR-2 — Return reply, token counts, and duration
The function returns a dict with:
- `reply`: the answer text from `response.text`, or `""` if none.
- `usage_metadata`: `{"input_tokens": prompt_token_count, "output_tokens": candidates_token_count, "total_tokens": total_token_count}` — read from `response.usage_metadata`; never estimated.
- `duration`: seconds elapsed (float), covering all attempts including retries.

**Tests:** `test_it_returns_the_answer`, `test_it_returns_the_real_token_counts`, `test_it_reports_how_long_the_call_took`.

### FR-3 — Retry on failure, give up after 3 attempts
If a call raises any exception, retry. At most 3 attempts in total. Wait grows between attempts (`wait_exponential(multiplier=1, min=1, max=4)`). If all 3 fail, raise `GeminiAPIError` with a short message.

**Tests:** `test_a_failure_is_retried` (1 failure then success → 2 calls), `test_it_gives_up_after_three_attempts` (3 failures → `GeminiAPIError`, exactly 3 calls).

---

## Guardrails (what must never happen)

| Rule | How the code enforces it |
|---|---|
| The API key is never printed, logged, or written to any file | The key is read with `os.getenv("GEMINI_API_KEY")` only inside `call_gemini()`; it is passed directly to `genai.Client()` and never stored in a variable that gets logged |
| The `@traceable` decorator is never removed or moved | It sits on `call_gemini()` as given; we add no decorator above or below it |
| No given file is changed | Only `gemini_client.py` body is written; all other files are untouched |

---

## Scope
One function, one file. No new imports needed beyond those already in `gemini_client.py`. No new features.
