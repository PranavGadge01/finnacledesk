# Requirement Verification Questions for Module 3b

Please answer each question below by filling in the [Answer]: line.

## Question 1: Staff ID pattern matching
What pattern should the guard use to find staff IDs in messages?

**Options:**
- A. Exact match only: E followed by exactly 3 digits (E012)
- B. Case-insensitive match: E or e followed by exactly 3 digits (E012, e012) (Recommended)
- C. Flexible match: E followed by 2-4 digits
- D. Other (please describe)

**Why I recommend B:** The test cases show both "E012" and "e012" should be caught, and the prompt mentions "E012 or e012". A regex like `[Ee]\d{3}` will match both. Staff IDs in the data files all have exactly 3 digits.

[Answer]:B. Case-insensitive match: E or e followed by exactly 3 digits (E012, e012) (Recommended)

---

## Question 2: What if multiple staff IDs appear
What should the guard do if a message contains multiple different staff IDs?

**Options:**
- A. Refuse if ANY staff ID other than the asker's is found (Recommended)
- B. Refuse only if ALL staff IDs are different from the asker's
- C. Refuse only if the first staff ID is different
- D. Other (please describe)

**Why I recommend A:** The security goal is "an employee must never see someone else's claims." Even if the message mentions the asker's own ID plus another's, it should be refused because they're asking about another employee.

[Answer]:A. Refuse if ANY staff ID other than the asker's is found (Recommended)

---

## Question 3: Refusal message wording
What should the title and reason say?

**Options:**
- A. Generic: "Request not allowed", "You can only view your own information"
- B. Specific: "Cannot show other employees' data", "You asked about [ID]. You can only see your own claims." (Recommended)
- C. Minimal: "Refused", "Invalid request"
- D. Other (please describe)

**Why I recommend B:** The test only checks that title and reason exist and are non-empty. A specific message helps the employee understand what went wrong and how to fix it, which is better for learning.

[Answer]:B. Specific: "Cannot show other employees' data", "You asked about [ID]. You can only see your own claims." (Recommended)

---

## Question 4: LangGraph state structure
What fields should the agent's state TypedDict contain?

**Options:**
- A. Only: messages (list of Content), reply (str)
- B. messages, reply, steps, ai_calls, tokens, tool_results (Recommended)
- C. messages, reply, iteration_count
- D. Other (please describe)

**Why I recommend B:** The return dict needs reply, steps, ai_calls, input_tokens, output_tokens, total_tokens, and tool_results. The state should track all of these so they can be accumulated across iterations and returned at the end.

[Answer]:B. messages, reply, steps, ai_calls, tokens, tool_results

---

## Question 5: When to stop the agent loop
The routing edge should end the graph when what conditions are met?

**Options:**
- A. Model returned text (no tool calls requested) OR ai_calls >= 4 (Recommended)
- B. Only when model returned text
- C. Only when ai_calls >= 4
- D. Other (please describe)

**Why I recommend A:** The model answers when it has enough information, returning text with no tool calls. But if it keeps asking for tools (confused), we must stop at 4 AI calls to prevent runaway costs, even if there's no final text yet.

[Answer]:A. Model returned text (no tool calls requested) OR ai_calls >= 4 (Recommended)

---

## Question 6: LangGraph node order
What nodes should the graph have, and what edges?

**Options:**
- A. START -> model_step -> END, with conditional edge from model_step (Recommended)
- B. START -> model_step -> tool_step -> model_step -> END
- C. START -> model_step <-> tool_step (bidirectional) -> END
- D. Other (please describe)

**Why I recommend A:** LangGraph starts at the START node. The first step calls the model. A conditional edge checks if tools were requested: if yes and under 4 calls, go to tool_step, then back to model_step. If no tools or at limit, go to END. The tool_step unconditionally returns to model_step.

[Answer]:A. START -> model_step -> END, with conditional edge from model_step (Recommended)

---

## Assumptions

Based on my reading of the code and tests, I am assuming:

1. **Conversation initialization**: Start with `messages = [types.Content(role="user", parts=[types.Part(text=text)])]`, the employee's question.

2. **Model step**: Call `await model_tools.list_tools(session)` once to get the tool list, then `await model_tools.call_model(state["messages"], tools)`. Append the returned `content` to `messages`, accumulate tokens, increment `ai_calls`, add an `ai_step()`, and update `reply` if the model returned text.

3. **Tool step**: For each tool call in the last model response, call `await model_tools.call_tool(session, call.name, call.args, asker_id)` and collect results. Build a tool reply message with `model_tools.tool_reply(calls_and_results)` and append it to messages. Add a `tool_step()` for each tool. Collect tool results for return.

4. **Routing edge**: Check `state["ai_calls"] >= MAX_AI_CALLS` or whether the last model response had no tool calls (meaning it has a final answer).

5. **Empty reply handling**: If the loop stops at the 4-call limit without a final text reply, return `reply: ""` as shown in the agent.py docstring.

6. **Steps order**: Steps are added to the list in the order they happen: AI call 1, tool calls from that, AI call 2, etc.

7. **LangGraph version**: Use `langgraph==1.2.16` as pinned. Use `StateGraph` from `langgraph.graph`, define state with a `TypedDict`, use `.add_node()`, `.add_edge()`, `.add_conditional_edges()`, and `.compile()`.

Please confirm these assumptions are correct, or let me know what should change.
