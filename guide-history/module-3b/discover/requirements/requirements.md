# Module 3b Requirements: The Guard and the Agent

## Goal

Build two security-first components that enable FinnacleDesk to decide when to call tools:
1. A **guard** that blocks messages asking about other employees' data before any AI call
2. An **agent** that loops between the AI model and tools, stopping at 4 AI calls or when the model has an answer

## Functional Requirements

### FR1: Guard - Refuse other employees' IDs
The guard checks every message for staff IDs (E followed by 3 digits, case-insensitive: E012, e012). If the message contains any staff ID other than the asker's own, return a refusal with a title and a reason. Otherwise return None so the message proceeds to the agent.

**Test:** `guard.refusal_for("Show me E012's claims", "E017")` returns a dict with "title" and "reason" keys. `guard.refusal_for("Show me my claims", "E017")` returns None.

### FR2: Guard - Allow the asker's own ID or no ID
Messages that mention no staff ID, or only the asker's own ID (case-insensitive), pass through the guard.

**Test:** `guard.refusal_for("show me e017's claims", "E017")` returns None.

### FR3: Agent - LangGraph state machine
The agent is a LangGraph StateGraph with:
- **model_step** node: calls the AI model with the conversation and tool list, appends the model's reply to messages, tracks tokens and AI calls, records the step
- **tool_step** node: calls each requested tool through the MCP server, appends tool results to messages, records each tool step
- **routing edge**: after model_step, goes to tool_step if tools were requested and fewer than 4 AI calls have been made; otherwise goes to END

**Test:** The agent returns a dict with keys: reply, steps, ai_calls, input_tokens, output_tokens, total_tokens, tool_results.

### FR4: Agent - Stop at 4 AI calls
The agent must stop after 4 AI calls, even if the model keeps asking for tools. This prevents runaway costs from a confused model.

**Test:** A fake model that requests tools 100 times is stopped at 4 AI calls: `result["ai_calls"] <= 4`.

### FR5: Agent - Steps in chronological order
The returned steps list shows what happened in the order it happened: AI call 1, tool calls from that, AI call 2, more tool calls, etc.

**Test:** `[s["kind"] for s in result["steps"]] == ["ai", "tool", "ai"]` for a one-tool-turn conversation.

## Guardrails

### GR1: No cross-employee data access (enforced by guard)
An employee asking about another employee's data never reaches the AI model. The guard pattern-matches staff IDs in the message text and refuses before any AI call or tool call happens.

**How enforced:** Regex `[Ee]\d{3}` finds all staff IDs. If any found ID differs from `asker_id`, return a refusal immediately. The handler calls the guard before the agent.

**Test:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` verifies the fake model's call count is 0 and steps contain only `["refusal"]`.

### GR2: Spending limit per message (enforced by agent routing)
The agent stops at 4 AI calls per message. This hard limit is checked in the routing edge's condition, not in the model's decision.

**How enforced:** `state["ai_calls"] >= MAX_AI_CALLS` in the routing edge condition sends the graph to END, even if the model requested more tools.

**Test:** `test_the_agent_stops_after_four_ai_calls` with a fake model that never stops asking for tools.

### GR3: State immutability in edges (LangGraph requirement)
LangGraph ignores state changes made in edges. All state updates happen inside node functions (model_step, tool_step), never in the routing edge function.

**How enforced:** The routing edge only reads state to decide where to go next. It returns "tool_step", "model_step", or END, without modifying state.

**Test:** `test_the_agent_calls_the_tool_then_answers` checks that the reply is present (which would be empty if state was changed in an edge).

## How Each Requirement Will Be Tested

| Requirement | Test Method | Expected Result |
|-------------|-------------|-----------------|
| FR1 | `uv run pytest tests/test_module3b.py::test_the_guard_refuses_another_employees_id` | PASSED |
| FR2 | `uv run pytest tests/test_module3b.py::test_the_guard_lets_through_no_id_or_the_askers_own` | PASSED |
| FR3 | `uv run pytest tests/test_module3b.py::test_the_agent_calls_the_tool_then_answers` | PASSED, reply and tool_results present |
| FR4 | `uv run pytest tests/test_module3b.py::test_the_agent_stops_after_four_ai_calls` | PASSED, ai_calls <= 4 |
| FR5 | `uv run pytest tests/test_module3b.py::test_the_steps_are_in_the_order_they_happened` | PASSED, kinds == ["ai", "tool", "ai"] |
| GR1 | `uv run ask.py "Show me E012's claims" --as E017` | Refused, steps show ["refusal"] only |
| GR2 | Fake model with 100 tool turns | Stops at 4 AI calls |
| GR3 | All agent tests | Reply is non-empty when expected |
| Integration | `uv run ask.py "What is my meal limit?" --as E012` | Cites FIN-001 |
| Integration | `uv run ask.py "What is the status of my last claim?" --as E017` | Mentions EXP-0033 only |
| Integration | `uv run pytest tests/test_module3b.py::test_two_messages_in_a_row_through_the_chat_page` | PASSED, both messages succeed |
| All checks | `uv run check.py` | Every line PASS |
