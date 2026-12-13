# Execution Plan for Module 3b

## Files to Change

This module changes only two files, in this order:

### 1. `guard.py`
**Current state:** Contains `refusal_for()` stub that raises NotImplementedError  
**What to add:** Regex pattern matching to find staff IDs ([Ee]\d{3}), logic to check if any found ID differs from asker_id, return refusal dict or None  
**Why first:** The guard is simpler and has no dependencies. Testing it first ensures the security layer works before building the agent.

### 2. `agent.py`
**Current state:** Contains `answer()` stub that raises NotImplementedError  
**What to add:** LangGraph StateGraph with TypedDict state, model_step node, tool_step node, routing edge, state accumulation logic  
**Why second:** The agent depends on understanding the full flow. Building it after the guard means we can test the full pipeline (guard -> agent) together.

## Tests to Write

No new test files needed. The module uses:
- `tests/test_module3b.py` (locked, given)
- Optional: Add extra tests in a new file if needed during development (not required)

## Tests to Run

After implementing both files:
1. `uv run pytest tests/test_module3b.py` - all 12 tests must pass
2. `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001
3. `uv run ask.py "What is the status of my last claim?" --as E017` - should mention EXP-0033 only
4. `uv run ask.py "Show me E012's claims" --as E017` - should refuse with no AI or tool call
5. `uv run check.py` - all checks must pass

## What This Module Will NOT Do

Following the requirements, this module keeps the scope minimal:
- **No conversation memory** across messages (each message is independent)
- **No questions back to the user** (the agent answers from one message)
- **No YAML allow-list** of tools (the agent uses all MCP tools)
- **No LangSmith trace customization** (uses the existing tracing from model_tools.py)

These features exist in the full production build but are not part of this learning module.

## Acceptance Criteria Summary

**Guard complete when:**
- Refuses "Show me E012's claims" and "show me e012's claims" for E017
- Allows "Show me E017's claims" and "show me e017's claims" for E017
- Allows "What is my last claim?" for any employee

**Agent complete when:**
- Returns reply, steps, ai_calls, tokens, tool_results
- Stops at 4 AI calls maximum
- Steps are in chronological order: ai, tool, ai, tool, ai...
- Two messages in a row through the chat page both succeed

**Integration complete when:**
- All 12 tests in test_module3b.py pass
- The 5 manual checks listed above all show expected results
- check.py passes every line
