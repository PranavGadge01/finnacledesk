# Code Generation Plan for Module 3b

## Step 1: Implement guard.py
- [x] Import `re` for regex pattern matching
- [x] Define the staff ID regex pattern: `[Ee]\d{3}` (matches E012, e012, etc.)
- [x] In `refusal_for(text, asker_id)`: use `re.findall()` to find all staff IDs in the message text
- [x] Check if any found ID (case-insensitive comparison) differs from asker_id
- [x] If a different ID is found, return `{"title": "Cannot show other employees' data", "reason": f"You asked about {found_id}. You can only see your own claims."}`
- [x] If no different ID is found (empty list, or only asker's own ID), return `None`

## Step 2: Test the guard in isolation
- [x] Run `uv run pytest tests/test_module3b.py::test_the_guard_refuses_another_employees_id -v`
- [x] Run `uv run pytest tests/test_module3b.py::test_the_guard_lets_through_no_id_or_the_askers_own -v`
- [x] Verify both pass before proceeding to the agent

## Step 3: Implement agent.py - imports and state
- [x] Import required types: `from typing import TypedDict`, `from google.genai import types`, `from langgraph.graph import StateGraph, START, END`
- [x] Import the helpers: `from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`
- [x] Define `State` as a TypedDict with fields: `messages` (list), `reply` (str), `steps` (list), `ai_calls` (int), `input_tokens` (int), `output_tokens` (int), `total_tokens` (int), `tool_results` (list), `session`, `asker_id`, `tools` (list)

## Step 4: Implement model_step node
- [x] Define `async def model_step(state: State) -> State:`
- [x] Get tools list once if not already in state: `tools = state.get("tools") or await list_tools(state["session"])`
- [x] Call the model: `result = await call_model(state["messages"], tools)`
- [x] Append the returned `content` to `state["messages"]`
- [x] Accumulate tokens: add result's input_tokens, output_tokens, total_tokens to state's counters
- [x] Increment `state["ai_calls"]` by 1
- [x] Append `ai_step(state["ai_calls"], result)` to `state["steps"]`
- [x] Update `state["reply"]` with result's text if non-empty
- [x] Return updated state

## Step 5: Implement tool_step node
- [x] Define `async def tool_step(state: State) -> State:`
- [x] Get the last message from `state["messages"]` (the model's most recent reply)
- [x] Extract tool_calls from that message's parts
- [x] For each tool call: call `await call_tool(state["session"], call.name, call.args, state["asker_id"])`, catching exceptions
- [x] Collect `(call, result_or_exception)` tuples
- [x] Build tool reply message: `tool_message = tool_reply(calls_and_results)`
- [x] Append `tool_message` to `state["messages"]`
- [x] For each tool call, append `tool_step(call.name, result, seconds)` to `state["steps"]`
- [x] For each successful tool call, append `{"name": call.name, "data": result}` to `state["tool_results"]`
- [x] Return updated state

## Step 6: Implement routing edge
- [x] Define `def should_continue(state: State) -> str:`
- [x] Check if `state["ai_calls"] >= MAX_AI_CALLS`: if yes, return END
- [x] Get the last message's parts and check if any have `function_call`
- [x] If tool calls exist, return `"tool_step"`
- [x] Otherwise (model returned text with no tool calls), return END

## Step 7: Build the LangGraph StateGraph
- [x] In `answer(session, text, asker_id)`: initialize state dict with messages containing the user's message, empty lists/counters, session, asker_id
- [x] Create `graph = StateGraph(State)`
- [x] Add nodes: `graph.add_node("model_step", model_step)` and `graph.add_node("tool_step", tool_step)`
- [x] Add edges: `graph.add_edge(START, "model_step")`, `graph.add_edge("tool_step", "model_step")`
- [x] Add conditional edge: `graph.add_conditional_edges("model_step", should_continue, {"tool_step": "tool_step", END: END})`
- [x] Compile: `app = graph.compile()`
- [x] Run: `final_state = await app.ainvoke(state)`
- [x] Return dict with reply, steps, ai_calls, tokens, tool_results from final_state

## Step 8: Run all tests
- [x] Run `uv run pytest tests/test_module3b.py` and verify all 12 tests pass
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify it cites FIN-001
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017` and verify it mentions EXP-0033 only
- [x] Run `uv run ask.py "Show me E012's claims" --as E017` and verify refusal with no AI or tool call
- [x] Run `uv run check.py` and verify every line passes

## Step 9: Write test report
- [x] Document the real output from each test run (quote the pytest summary, the ask.py outputs, the check.py output)
- [x] Verify against checklist that all requirements are met
