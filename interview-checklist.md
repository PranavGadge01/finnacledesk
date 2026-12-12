# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. Module 1: The project follows a client-server architecture. The chat page is sending user messages to the server, where handler.py processes them employing handle(), in many respects. The gemini_client.py file is connecting to Gemini and returns the response, token usage and execution time, to a significant degree. Separating these components makes the application easier to preserve and test.

2. Module 1: I use Gemini's response and its usage_metadata to track actual token consumption instead of estimating it. The actual correctness of answers is verified in later modules employing handbook search, rule-ID validation and checks.

3. Module 1: The API key is stored securely in .env and is never exposed in the code or logs. A maximum limit of 3 attempts is had by the Gemini call. So, also, after all attempts fail, it raises GeminiAPIError instead of crashing the application.

4. Module 1: exponential backoff was implemented employing Tenacity. Meaning, the API, an application programming interface, is often retried a maximum of 3 times, with increasing wait times of 1 and 2 seconds, broadly speaking. GeminiAPIError is raised after the final failure. Also, a friendly error message is shown by handler.py.

5. Module 1: The application uses synthetic data instead of real employee or financial information. API keys such as GEMINI_API_KEY and LANGSMITH_API_KEY are typically stored in .env. Bluntly, the employee identity is passed, through the trusted asker parameter, not taken from the user's message, on the whole.

6. Module 1: I employed exponential backoff for retry handling. It increases the waiting time after each failed API call, giving Gemini time to recover, in actual application. Before raising an discrepancy, the framework maximizes 3 attempts.

7. Module 1: I measure API usage using Gemini's usage_metadata, which offers input tokens, output tokens and total tokens. Response duration, encompassing retries and waiting time are also measured by the application. In turn, LangSmith monitors the API calls, token usage and associated cost through the @traceable decorator.

8. Module 1: I started with the provided FinnacleDesk starter project and implemented the missing call_gemini() function in gemini_client.py. Kiro was employed to understand needs, plan the implementation, create code and run tests. I verified the implementation using tests/test_module1.py and saved the completed work using the Git tag module-1.
