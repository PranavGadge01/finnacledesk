# Requirements Verification Questions - Module 1

## Question 1: Retry behavior on transient errors
When Gemini returns a temporary error (like 503 overloaded), should we:

**A. Retry all exceptions** (Recommended)  
**B. Only retry specific HTTP status codes (503, 429, 500)**  
**C. Only retry if the error message contains certain keywords**  
**D. Other (please describe)**

**Why A is recommended:** Tenacity's default behavior with `@retry` retries any exception, which is simpler and catches more transient failures. The tests expect this behavior (they raise generic RuntimeError).

[Answer]:A. Retry all exceptions. Make at most 3 attempts in total, with exponential backoff: wait 1 second, then 2 seconds between attempts. After the third failed attempt, raise GeminiAPIError with a short message.

---

## Question 2: Response when Gemini returns no text
If Gemini's response has no text content (empty or None), should we:

**A. Return empty string "" in the reply field** (Recommended)  
**B. Raise GeminiAPIError**  
**C. Return a default message like "No response"**  
**D. Other (please describe)**

**Why A is recommended:** The docstring says 'reply: the answer's text ("" if there is none)', and handler.py can handle empty replies gracefully.

[Answer]:A. Return empty string "" in the reply field. If Gemini returns no text, return an empty string instead of raising an error or adding a default message.

---

## Question 3: Token count validation
If Gemini's usage_metadata is missing or has None values, should we:

**A. Return 0 for any missing token counts** (Recommended)  
**B. Raise GeminiAPIError**  
**C. Skip the usage_metadata field entirely**  
**D. Other (please describe)**

**Why A is recommended:** The tests show real responses always have counts, but defensive coding says use 0 for missing data rather than crashing. LangSmith will show 0 cost, which signals a problem without breaking the desk.

[Answer]:D. Other — read the token counts directly from Gemini's usage_metadata; do not estimate or invent token counts, and do not add special handling for missing metadata. Map prompt_token_count to input_tokens, candidates_token_count to output_tokens, and total_token_count to total_tokens.

---

## Question 4: Duration timing for retries
When a call is retried, should the duration include:

**A. The total time including all retry attempts and waits** (Recommended)  
**B. Only the time of the successful attempt**  
**C. The sum of attempt times, excluding wait times**  
**D. Other (please describe)**

**Why A is recommended:** The docstring says "the seconds the call took, including any retries", and this gives the most honest picture of end-to-end latency.

[Answer]:A. The total time including all retry attempts and waits. Start timing before the first attempt so the duration includes every attempt and all waiting time.

---

## Assumptions

1. **API key validation:** We assume the GEMINI_API_KEY environment variable is set before call_gemini() is called. We won't validate it inside the function (the genai.Client will fail if it's missing, triggering a retry and eventual GeminiAPIError).

2. **LangSmith decorator:** We assume the @traceable decorator is correctly configured and will automatically read the usage_metadata dict we return. We won't modify or interact with LangSmith directly.

3. **Model availability:** We assume MODEL_NAME ("gemini-3.5-flash-lite") is a valid model identifier. We won't validate it.

4. **Test framework:** We assume the FakeClient in tests accurately represents the real genai.Client API (same method names, same response structure).

5. **Error message format:** We won't parse or format Gemini error messages in any special way - we'll just pass them through in the GeminiAPIError message.
 give file as it is with questions aswered