# Code Generation Plan - Module 1: Gemini API Call

## Implementation Steps

### Step 1: Add retry decorator to call_gemini()
- [x] Add `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` decorator above the `@traceable` line
- [x] This enables automatic retry: 3 attempts max, exponential backoff (1s, 2s waits)

### Step 2: Record start time
- [x] At the beginning of the function body, capture start time with `start_time = time.time()`
- [x] This will be used to calculate total duration including retries

### Step 3: Create Gemini client
- [x] Create client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] This reads the key from environment (already loaded by `load_dotenv()` at module level)

### Step 4: Call Gemini API
- [x] Create config: `config = types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Call API: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=config)`
- [x] Store the response for extracting data

### Step 5: Extract reply text
- [x] Get text with: `reply_text = response.text if hasattr(response, 'text') and response.text else ""`
- [x] This handles empty/missing text gracefully (returns "" as per FR2)

### Step 6: Extract token counts from usage_metadata
- [x] Read usage metadata: `usage = response.usage_metadata`
- [x] Extract counts with fallback to 0: 
  - `input_tokens = getattr(usage, 'prompt_token_count', 0)`
  - `output_tokens = getattr(usage, 'candidates_token_count', 0)`
  - `total_tokens = getattr(usage, 'total_token_count', 0)`
- [x] This ensures we never crash on missing data (returns 0 as per FR2)

### Step 7: Calculate duration
- [x] Calculate elapsed time: `duration = time.time() - start_time`
- [x] This includes all retry attempts and waits (as per FR2)

### Step 8: Return result dict
- [x] Return dict with three keys:
  ```python
  return {
      "reply": reply_text,
      "usage_metadata": {
          "input_tokens": input_tokens,
          "output_tokens": output_tokens,
          "total_tokens": total_tokens
      },
      "duration": duration
  }
  ```

### Step 9: Wrap in try-except for final error handling
- [x] Wrap the entire function body (except start_time) in try-except
- [x] In except block, catch any exception after retries exhausted
- [x] Raise `GeminiAPIError("Failed to reach Gemini after 3 attempts")` from the original exception
- [x] This converts any exception into our custom error type (as per FR3)

### Step 10: Remove the NotImplementedError
- [x] Delete the line `raise NotImplementedError("Module 1: fill in call_gemini()")`

## Expected Code Structure

```python
@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))
@traceable(run_type="llm", name="gemini_call",
           metadata={"ls_provider": "google_genai", "ls_model_name": MODEL_NAME})
def call_gemini(message_text: str, system_instruction: str) -> dict:
    """...[existing docstring]..."""
    start_time = time.time()
    
    try:
        # Create client and call API
        client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        config = types.GenerateContentConfig(system_instruction=system_instruction)
        response = client.models.generate_content(
            model=MODEL_NAME, 
            contents=message_text, 
            config=config
        )
        
        # Extract reply text
        reply_text = response.text if hasattr(response, 'text') and response.text else ""
        
        # Extract token counts
        usage = response.usage_metadata
        input_tokens = getattr(usage, 'prompt_token_count', 0)
        output_tokens = getattr(usage, 'candidates_token_count', 0)
        total_tokens = getattr(usage, 'total_token_count', 0)
        
        # Calculate duration
        duration = time.time() - start_time
        
        # Return result
        return {
            "reply": reply_text,
            "usage_metadata": {
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
                "total_tokens": total_tokens
            },
            "duration": duration
        }
    except Exception as e:
        raise GeminiAPIError("Failed to reach Gemini after 3 attempts") from e
```

## Notes

- All imports are already present at the top of the file
- The `@traceable` decorator stays in place (given)
- The retry decorator goes above `@traceable` so it wraps the traced call
- No logging of the API key or response details (security)
- The function is about 25 lines of actual code
