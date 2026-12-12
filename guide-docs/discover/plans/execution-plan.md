# Execution Plan - Module 1: Gemini API Call

## Files to Change

### 1. `gemini_client.py` (modify)
Fill in the body of `call_gemini(message_text, system_instruction)` function with:
- Create Gemini client with API key from environment
- Add retry decorator with 3 attempts and exponential backoff
- Record start time
- Call Gemini's generate_content method
- Extract reply text and token counts from response
- Calculate duration
- Return dict with reply, usage_metadata, and duration
- Handle empty responses gracefully

**Lines affected:** Approximately lines 32-36 (the function body after the docstring)

## Tests to Write

No new test files needed. The module uses the existing locked test file `tests/test_module1.py` which has 6 tests:
1. `test_it_returns_the_answer` - checks reply text
2. `test_it_returns_the_real_token_counts` - validates token counts from response
3. `test_it_sends_the_question_and_the_instruction` - verifies API call parameters
4. `test_it_reports_how_long_the_call_took` - checks duration field
5. `test_a_failure_is_retried` - verifies retry on first failure
6. `test_it_gives_up_after_three_attempts` - verifies 3-attempt limit
7. `test_live_gemini_answers` - live API test (skipped unless RUN_LIVE=1)

## What We Will Not Do

1. **No changes to the given decorator:** The `@traceable` line stays exactly as written
2. **No changes to locked files:** `tests/test_module1.py`, `handler.py`, `main.py`, `ask.py`, `check.py` remain unchanged
3. **No new imports:** All required imports are already at the top of `gemini_client.py`
4. **No library version changes:** `pyproject.toml` dependencies stay as specified
5. **No .env file changes:** The API keys are already set up
6. **No error parsing logic:** Just pass through the error message to GeminiAPIError
7. **No model name validation:** Trust that MODEL_NAME is correct
8. **No additional features:** Just the core call with retry and token reporting

## Verification Steps

After implementation:
1. Run `uv run pytest tests/test_module1.py` (all tests except live should pass)
2. Run `uv run ask.py "What is FinnacleDesk?" --as E012` (should print reply with token counts)
3. Run `uv run check.py` (all 7 checks should PASS)
4. At Finish stage: run key check on staged files (should find nothing)

## Scope Summary

This is a focused, one-function change: fill in `call_gemini()` body in `gemini_client.py`. Everything else in the project already works. The implementation will be about 20-25 lines of code.
