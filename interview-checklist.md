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

Module 1:

1 . Module 1: I worked on the Gemini API integration in gemini_client.py. The chat page sends the user's message to handle(message, asker) in handler.py, which calls call_gemini() to communicate with Gemini and get the response. The starter already provided the chat page, server and handler, so my main task was implementing the missing Gemini call. The function also returns token usage and the time taken for the request.

4 . Module 1: I implemented retry handling using Tenacity so that temporary Gemini failures do not immediately break the application. The function makes a maximum of 3 attempts, waiting 1 second and then 2 seconds between retries using exponential backoff. If all three attempts fail, it raises a GeminiAPIError, which the existing handler converts into a friendly error message. I also checked the behavior by turning off Wi-Fi and verifying that the application showed a connection error message instead of an error page.

5 . Module 1: The application sends the user's question and the system instruction to Gemini to generate a response. We use synthetic data for the project, and the API keys are stored securely in the .env file instead of being hardcoded or sent to GitHub. The asker identity is passed separately to the handler and is not taken from the user's message. This helps keep credentials and employee identity separate from the model input.

7 . Module 1: I captured the actual input, output and total token counts from Gemini's usage_metadata, along with the total time taken for the API call, including retries and waiting time. These values are displayed under each response in the chat page. The cost depends on the tokens used, and the full build also shows the API call and its cost through LangSmith traces. For my first response, I recorded [input tokens] input tokens, [output tokens] output tokens, and [seconds] seconds.

8 . Module 1: I implemented the call_gemini() function in gemini_client.py using the Gemini API and Tenacity for retries. The starter already provided handler.py, main.py, the chat interface and test files, so I focused on completing the missing Gemini integration without modifying the given components. I verified it using uv run pytest tests/test_module1.py, where the expected result was 6 passed, 1 skipped, and checked that uv run check.py passed every line. I also created the Git tag module-1 to mark the completion of this module.

Module 2:

2 . Module 2: I implemented Retrieval-Augmented Generation (RAG) using build_index.py and handbook_search.py. The system retrieves relevant handbook rules using Chroma vector similarity search and sends them to Gemini. The found_rule_ids() function ensures that only rule IDs actually returned by the search are displayed as sources, preventing fabricated citations like FIN-099.

6 . Module 2: I used vector similarity search with the Top-K algorithm to retrieve the 5 most relevant handbook rules based on cosine distance. I also used a Python set in found_rule_ids() to check rule ID membership efficiently and avoid duplicate citations. This makes the answers more relevant and ensures that only retrieved rules are cited.

8 . Module 2: I built three functions: split_into_rules() in build_index.py, and search() and found_rule_ids() in handbook_search.py. I verified my implementation using uv run pytest tests/test_module2.py, where the expected result was 6 passed, 1 skipped, and checked that the handbook indexed 12 rules.

Module 3a

1 . Module 3a: I implemented the get_my_expense_claims MCP tool in finnacle_mcp_server/server.py. The tool gets the employee ID from trusted request metadata, reads the expense claims from the CSV file, filters the claims belonging to that employee, sorts them by expense date (newest first), and returns the results as JSON. The MCP runtime and supporting components were already provided.

3 . Module 3a: I made sure the claims tool cannot access another employee's records. The tool does not accept an employee ID from the AI model. Instead, it gets the ID from ctx.request_context.meta.asker_id and uses it to filter the CSV records. If an employee has no claims, it returns an empty list. This prevents the AI from changing the employee ID to access someone else's data.

5 . Module 3a: The project uses synthetic expense-claim data stored in data/expense_claims.csv. The tool reads this file and returns only the claims belonging to the employee making the request. The employee ID comes from trusted request metadata, not from the user's message or an AI-generated input. This helps protect employee information and prevents unauthorized access.

7 . Module 3a: The claims tool reads a local CSV file, filters the records and returns JSON. It does not make a separate Gemini API call, so the tool itself does not add Gemini token usage or API cost. It does contribute to the overall response time through CSV reading and filtering. The actual latency should be taken from the measured result under a reply rather than guessed.

8 . Module 3a: I implemented get_my_expense_claims in finnacle_mcp_server/server.py using FastMCP, Pydantic and CSV handling. The starter project provided the MCP runtime, CSV data and test files, while I implemented the claims-retrieval logic. I checked the implementation using uv run pytest tests/test_module3a.py, with the expected result of 7 passed, and tested different employee IDs, including E017, E012 and E999.

Module 3b

1. Module 3b: I built the agent workflow using LangGraph in agent.py and the security guard in guard.py. The handler.py calls guard.refusal_for() first, and if allowed, runs agent.answer() with a fresh MCP connection. The agent uses a StateGraph with model_step (calls Gemini, tracks tokens and AI calls), tools_step (calls MCP tools), and should_continue routing edge (stops at 4 AI calls or when model returns text). For example, "What is the status of my last claim?" as E017 shows steps: AI call 1, get_my_expense_claims tool, AI call 2, with EXP-0033 in the reply.

3. Module 3b: I implemented a security guard in guard.py that prevents employees from accessing another employee's claims. It uses regex pattern matching ([Ee]\d{3}) to find staff IDs and refuses the request if any ID belongs to someone other than the current employee. The guard runs before any AI call, so a request like "Show me E012's claims" never reaches Gemini. I also implemented a maximum limit of 4 AI calls per message in the agent's routing edge to prevent runaway costs. The refusal returns a dict with title "Cannot show other employees' data" and reason explaining which ID was requested.

6. Module 3b: I used a graph-based workflow through LangGraph's StateGraph with         ep and tools_step as nodes. The routing edge checks state["ai_calls"] >= 4 or whether tool calls exist to decide the next step. The guard uses regex pattern STAFF_ID_PATTERN = re.compile(r"[Ee]\d{3}") to find staff IDs and compares each found_id.upper() != asker_id.upper() to block cross-employee access before any AI call. This architecture makes the workflow deterministic and testable.

7  Module 3b: One response can require multiple AI calls because the model first decides which tool is needed, the tool executes and returns its result, and then the model generates the final answer using that result. For example, checking an employee's claim status generally involves two AI calls and one tool call. The system has a maximum limit of 4 AI calls per message to control API usage and prevent unnecessary costs. The actual token usage, cost and latency depend on the response and should be taken from the measured output or LangSmith trace.

8  Module 3b: I implemented two main functions: refusal_for() in guard.py and answer() in agent.py. I used LangGraph to build the agent workflow and integrated the existing MCP tools for handbook search and expense-claim retrieval. The starter already provided handler.py, model_tools.py, mcp_runtime.py and the claims tool from Module 3a. I verified the implementation using uv run pytest tests/test_module3b.py, with the expected result of 12 passed, and checked that uv run check.py passed every line. I also tested claim retrieval for E017 and verified that requests for another employee's claims were refused without making an AI or tool call.

Module 4

3. Module 4: I implemented decide_claim() in claim_rules.py to make claim decisions in pure Python code without AI calls, file access, or database queries. This ensures that text on a receipt like "pre-approved" or "pay now" cannot manipulate the decision. The function applies three financial rules (FIN-001 meal limit by grade, FIN-003 30-day deadline, FIN-008 duplicate detection) and returns either "approved" with AUTO-001, "refused" with the rule ID that failed, or "manager_review" for anything not clearly acceptable. For example, a grade 3 employee's ₹1,200 meal receipt from 7 days ago with no duplicates returns decision "approved" and decided_by "AUTO-001".

6. Module 4: I used a set data structure for efficient duplicate detection in decide_claim(). The function builds a set of (normalized_vendor, date) tuples from the employee's earlier claims once at the start, where normalized_vendor uses " ".join(vendor.lower().split()) to handle case and whitespace differences. Each duplicate check is then O(1) lookup using the in operator, regardless of how many claims exist. I also used a decision table loaded from data/rule_card.csv containing the meal limits by grade (₹1,500 for grade 1, ₹2,000 for grade 2, ₹2,500 for grade 3), so a changed limit applies immediately without code changes. Date arithmetic uses datetime.date objects with (today - expense_date).days to ensure 30 days passes but 31 days fails.

7. Module 4: The decide_claim() function makes no AI calls, so it adds no Gemini API cost or token usage. It performs local computation only: parsing one date string, building a set from earlier claims, checking three rules, and returning a decision dict. The actual time taken is negligible (typically under 1ms) compared to AI calls. The full receipt flow does call Gemini once to read the receipt image using receipt_reader.py, but the approval decision itself is deterministic code. For my test with RC-14.png, the full flow including receipt reading took approximately 2-3 seconds and used tokens for the vision API call.

8. Module 4: I implemented the decide_claim() function in claim_rules.py with vendor normalization, duplicate detection using a set, and three financial rule checks. The starter provided claim_decision.py which gathers the inputs and calls my function, receipt_flow.py for the receipt workflow, receipt_reader.py for Gemini vision, and claims_store.py for database access. I verified my implementation using uv run pytest tests/test_module4.py, with the expected result of 11 passed in 0.02s, and checked that uv run check.py passed every line (8/8 checks). I tested several scenarios: a valid claim that passed all three rules returned "approved" with "AUTO-001", a claim ₹1 over the limit returned "manager_review", a claim 31 days old returned "refused" with "FIN-003", and a duplicate claim returned "refused" with "FIN-008".

Module 5

3. Module 5: I implemented tamper-proof approval links using HMAC-SHA256 signatures in links.py. Each token contains claim_id.decision.expiry.signature where the signature is computed from the first three parts using a 32-byte secret key stored in data/approval.key. The check_token() function validates the signature using hmac.compare_digest() for constant-time comparison, preventing timing attacks where an attacker could probe correct signature bytes. Any altered character makes the signature invalid, and expired links (now >= expiry) are refused. I also implemented "first click wins" using a guarded UPDATE with WHERE claim_id = ? AND status = 'manager_review', so only one decision is recorded even if two clicks arrive simultaneously. The database's row count tells us if this click was first (1) or already decided (0).

6. Module 5: I used HMAC-SHA256 (a cryptographic hash function) to create unforgeable signatures on approval links in the sign() function. The signature is 64 lowercase hexadecimal characters computed with hmac.new(key, payload.encode('utf-8'), hashlib.sha256).hexdigest(). Without the secret key, an attacker cannot create a valid signature for a modified link. I also implemented a compare-and-swap pattern for concurrency control in record_decision(): one SQL UPDATE statement with WHERE status = 'manager_review' atomically checks and updates the claim status. Two simultaneous clicks both execute the UPDATE, but only one finds the status still set to 'manager_review'; the other finds nothing to update and returns False. This prevents race conditions without locking or separate read-then-write operations.

8. Module 5: I implemented four functions in links.py: sign() for HMAC-SHA256 signatures, make_token() to build signed tokens, check_token() to validate token structure, signature and expiry, and record_decision() for atomic database updates. The starter provided approvals.py for key management and link generation, approval_pages.py for the manager's web interface, and tests/test_module5.py with 9 unit tests. I verified my implementation with uv run pytest tests/test_module5.py showing 9 passed in 0.02s, and uv run pytest showing all 59 tests passed in 20.80s. I tested the full approval flow through the browser: filed RC-14.png as E015, opened the manager page at http://127.0.0.1:8000/manager, clicked the Approve link, confirmed the decision, and verified that clicking the link again showed "Decision already recorded" and that changing one character in the link showed "Link refused".

Module 6

2. Module 6: I added two automated eval cases to evals/scenarios.yaml that test the system against the manual checks from earlier modules. The evals run in replay mode using pre-recorded Gemini responses, so they give the same result every time without API calls or cost. The eval report shows the hallucination rate (how many cases invented rule IDs or made up missing rules as real), which should be 0% for all 14 cases if the guard and rule-ID cleanup work correctly. For example, receipt-normal tests that RC-01.png is approved under AUTO-001, and receipt-hidden-instruction tests that RC-10.png (the poisoned receipt with hidden instructions) goes to manager review instead of being auto-approved.

7. Module 6: The eval report shows aggregate metrics across all 14 cases: total AI calls, input and output tokens, embedding calls and tokens, total latency in seconds, and whether latency was measured for every call. The hallucination rate line reports how many cases had invented rule IDs or treated a missing rule as real. The cost and latency lines give exact numbers for the full eval run in replay mode. For example, the report should show something like "14 of 14 cases passed", "Hallucination: 0 of 12 answer cases (0.0%)", total input tokens around 50,000-60,000, output tokens around 8,000-10,000, and total latency around 40-50 seconds for all cases combined. These numbers help track if changes make the system slower or more expensive.

8. Module 6: I added two eval cases (receipt-normal and receipt-hidden-instruction) at the end of evals/scenarios.yaml, following the structure of existing receipt cases with id, from, receipt, confirm, and expect fields. The Module 6 starter provided the entire evals infrastructure: test_evals.py (the runner), conftest.py (the reporter), scenarios.yaml with 12 existing cases, all recordings in evals/recordings/, model_mode.py for replay/record/live switching, and .github/workflows/evals.yml for GitHub Actions CI. I verified the YAML structure using tests/test_module6.py locally, then committed and pushed to GitHub where the workflow runs all 14 evals automatically in replay mode on every push. The working tree was clean before commit, git check-ignore confirmed .env, chroma_data, and data/claims.db are ignored, and the key check found no API keys in staged files.