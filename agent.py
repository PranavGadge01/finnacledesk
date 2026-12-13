"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, START, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class State(TypedDict):
    """The agent's state, accumulated across model and tool steps."""
    messages: list[types.Content]
    reply: str
    steps: list[dict]
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list[dict]
    session: ClientSession
    asker_id: str
    tools: list[dict]


async def model_step(state: State) -> State:
    """Call the AI model with the conversation and tool list.
    
    The model decides whether to call tools or answer directly. We track tokens,
    increment the AI call counter, and append the model's reply to the conversation.
    """
    # Get tools list once if not already in state
    tools = state.get("tools") or await list_tools(state["session"])
    
    # Call the model
    result = await call_model(state["messages"], tools)
    
    # Append the model's reply to messages (Gemini needs its own reply back unchanged)
    messages = state["messages"].copy()
    messages.append(result["content"])
    
    # Accumulate tokens
    usage = result["usage_metadata"]
    input_tokens = state["input_tokens"] + usage["input_tokens"]
    output_tokens = state["output_tokens"] + usage["output_tokens"]
    total_tokens = state["total_tokens"] + usage["total_tokens"]
    
    # Increment AI call counter
    ai_calls = state["ai_calls"] + 1
    
    # Append AI step
    steps = state["steps"].copy()
    steps.append(ai_step(ai_calls, result))
    
    # Update reply if the model returned text
    reply = result["text"] if result["text"] else state["reply"]
    
    return {
        **state,
        "messages": messages,
        "reply": reply,
        "steps": steps,
        "ai_calls": ai_calls,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": total_tokens,
        "tools": tools,
    }


async def tools_step(state: State) -> State:
    """Call each tool the model requested, and append results to the conversation.
    
    For each tool call, we call it through the MCP server with the asker's ID,
    build a tool reply message for Gemini, and track what tools returned.
    """
    # Get the last message (the model's most recent reply)
    last_message = state["messages"][-1]
    
    # Extract tool calls from the message
    tool_calls = [part.function_call for part in (last_message.parts or []) if part.function_call]
    
    # Call each tool and collect results
    calls_and_results = []
    steps = state["steps"].copy()
    tool_results = state["tool_results"].copy()
    
    for call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(state["session"], call.name, call.args, state["asker_id"])
            calls_and_results.append((call, result))
            seconds = round(time.time() - start, 2)
            steps.append(make_tool_step(call.name, result, seconds))
            tool_results.append({"name": call.name, "data": result})
        except Exception as e:
            calls_and_results.append((call, e))
            seconds = round(time.time() - start, 2)
            steps.append(make_tool_step(call.name, e, seconds))
    
    # Build tool reply message for Gemini
    tool_message = tool_reply(calls_and_results)
    
    # Append tool reply to messages
    messages = state["messages"].copy()
    messages.append(tool_message)
    
    return {
        **state,
        "messages": messages,
        "steps": steps,
        "tool_results": tool_results,
    }


def should_continue(state: State) -> str:
    """Routing edge: decide whether to call tools, continue to model, or end.
    
    LangGraph ignores state changes in edges, so this only reads state and returns
    the next node name or END. State changes happen only in the nodes above.
    """
    # Stop if we've reached the AI call limit
    if state["ai_calls"] >= MAX_AI_CALLS:
        return END
    
    # Check if the last message has tool calls
    last_message = state["messages"][-1]
    has_tool_calls = any(part.function_call for part in (last_message.parts or []))
    
    if has_tool_calls:
        return "tools_step"
    else:
        # Model returned text with no tool calls: we have an answer
        return END


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Initialize state
    initial_state: State = {
        "messages": [types.Content(role="user", parts=[types.Part(text=text)])],
        "reply": "",
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "session": session,
        "asker_id": asker_id,
        "tools": [],
    }
    
    # Build the StateGraph
    graph = StateGraph(State)
    
    # Add nodes
    graph.add_node("model_step", model_step)
    graph.add_node("tools_step", tools_step)
    
    # Add edges
    graph.add_edge(START, "model_step")
    graph.add_edge("tools_step", "model_step")
    
    # Add conditional edge from model_step
    graph.add_conditional_edges(
        "model_step",
        should_continue,
        {
            "tools_step": "tools_step",
            END: END,
        }
    )
    
    # Compile and run
    app = graph.compile()
    final_state = await app.ainvoke(initial_state)
    
    # Return the required fields
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
