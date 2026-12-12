# Requirements - Module 1: Gemini API Call

## Goal

Implement the `call_gemini(message_text, system_instruction)` function in `gemini_client.py` to reliably call Google's Gemini API and return the response with accurate token usage for cost tracking in LangSmith.

## Functional Requirements

### FR1: Call Gemini API with message and system instruction
The function must create a Gemini client using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` and call `client.models.generate_content()` with:
- `model=MODEL_NAME` (the given constant "gemini-3.5-flash-lite")
- `contents=message_text` (the user's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the desk's instructions)

**Test:** `test_it_sends_the_question_and_the_instruction()` verifies the model name, message text, and system instruction are passed correctly.

### FR2: Return response text and real token counts
The function must return a dict with three fields:
- `reply`: the text from Gemini's response (empty string "" if no text)
- `usage_metadata`: a dict with `input_tokens`, `output_tokens`, `total_tokens` read from the response's `usage_metadata` attributes (`prompt_token_count`, `candidates_token_count`, `total_token_count`)
- `duration`: the total elapsed seconds (float) for the call, including any retries

**Test:** `test_it_returns_the_answer()` checks the reply text. `test_it_returns_the_real_token_counts()` verifies token counts match what Gemini returned (never made up). `test_it_reports_how_long_the_call_took()` checks duration is a non-negative number.

### FR3: Retry transient failures up to 3 attempts
If the Gemini call raises an exception, retry using tenacity's `@retry` decorator with:
- `stop_after_attempt(3)`: maximum 3 attempts total
- `wait_exponential(multiplier=1, min=1, max=4)`: wait 1 second after first failure, then 2 seconds after second failure

If all 3 attempts fail, raise `GeminiAPIError` with a short message like "Failed to reach Gemini after 3 attempts".

**Test:** `test_a_failure_is_retried()` verifies one failure is retried and succeeds on the second attempt. `test_it_gives_up_after_three_attempts()` verifies exactly 3 attempts are made before raising `GeminiAPIError`.

## Guardrails (What Must Never Happen)

### G1: Never expose the API key
The GEMINI_API_KEY must only be read from the environment via `os.getenv("GEMINI_API_KEY")`. It must never be printed to logs, console, or written to any file.

**Enforcement:** Code reads the key only through `os.getenv()`. No print, log, or file write statements contain the key variable. The Finish stage includes a key check on staged files: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` must find nothing.

### G2: Never estimate or invent token counts
Token counts must be read directly from Gemini's response `usage_metadata`. If a field is missing, use 0, never an estimate. LangSmith's cost tracking depends on these exact numbers.

**Enforcement:** Code reads `prompt_token_count`, `candidates_token_count`, and `total_token_count` from the response object. No arithmetic or estimation. Test `test_it_returns_the_real_token_counts()` enforces this with an assertion message.

### G3: Never modify the given @traceable decorator
The `@traceable` decorator above `call_gemini()` must remain unchanged so LangSmith traces each call with the returned token counts.

**Enforcement:** The decorator line stays exactly as written in the starter code. Only the function body changes.

## How Requirements Are Tested

1. **Unit tests:** `uv run pytest tests/test_module1.py` runs 6 tests with a fake Gemini client (no API key needed). All must pass except the `@pytest.mark.live` test, which is skipped.

2. **Live CLI test:** `uv run ask.py "What is FinnacleDesk?" --as E012` calls the real Gemini API and prints JSON output. The `usage` field must show `input_tokens`, `output_tokens`, and `total_tokens` all greater than 0.

3. **Integration check:** `uv run check.py` runs 7 checks including "Gemini API" (makes a live test call) and "Handler Function" (calls handler.handle() which uses call_gemini()). All checks must print PASS.

4. **Key safety check:** At Finish stage, `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` on staged files must print nothing (no API keys in code).
