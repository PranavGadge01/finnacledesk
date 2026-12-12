Requirements Verification Questions - Module 1
Question 1: Retry behavior on transient errors
When Gemini returns a temporary error (like 503 overloaded), should we:
A. Retry all exceptions (Recommended)  
B. Only retry specific HTTP status codes (503, 429, 500)  
C. Only retry if the error message contains certain keywords  
D. Other (please describe)
Why A is recommended: Tenacity's default behavior with `@retry`
retries any exception, which is simpler and catches more transient
failures. The tests expect this behavior (they raise generic
RuntimeError).
Answer:
A. Retry all exceptions. Make at most 3 attempts in total, waiting 1
second and then 2 seconds between attempts (exponential backoff). After
the third failed attempt, raise `GeminiAPIError` with a short, clear
message.
---
Question 2: Response when Gemini returns no text
If Gemini's response has no text content (empty or None), should we:
A. Return empty string "" in the reply field (Recommended)  
B. Raise GeminiAPIError  
C. Return a default message like "No response"  
D. Other (please describe)
Why A is recommended: The docstring says 'reply: the answer's text
("" if there is none)', and handler.py can handle empty replies
gracefully.
---
Question 3: Token count validation
If Gemini's usage_metadata is missing or has None values, should we:
A. Return 0 for any missing token counts (Recommended)  
B. Raise GeminiAPIError  
C. Skip the usage_metadata field entirely  
D. Other (please describe)
Why A is recommended: The tests show real responses always have
counts, but defensive coding says use 0 for missing data rather than
crashing. LangSmith will show 0 cost, which signals a problem without
breaking the desk.
---
Question 4: Duration timing for retries
When a call is retried, should the duration include:
A. The total time including all retry attempts and waits
(Recommended)  
B. Only the time of the successful attempt  
C. The sum of attempt times, excluding wait times  
D. Other (please describe)
Why A is recommended: The docstring says "the seconds the call took,
including any retries", and this gives the most honest picture of
end-to-end latency.
---
Assumptions
API key validation: We assume the `GEMINI_API_KEY` environment
variable is set before `call_gemini()` is called. We won't validate
it inside the function. The key is read from `.env` through the
environment and must never be printed, logged, or written into
another file.
LangSmith decorator: We assume the existing `@traceable`
decorator is correctly configured to trace the call and its token
usage/cost. We won't modify or remove the decorator.
Model availability: We assume `MODEL_NAME`
(`gemini-3.5-flash-lite`) is the model identifier supplied by the
starter. We won't add separate model-availability validation.
Test framework: We assume the `FakeClient` in tests accurately
represents the real `genai.Client` API, including the method names
and response structure. We will use the provided tests without
modifying them.
Error message format: We won't parse or expose the underlying
Gemini error details. After the third failed attempt, we will raise
`GeminiAPIError` with a short, clear message such as
`Failed to reach Gemini after 3 attempts`. The existing `handler.py`
will convert this into a friendly reply.