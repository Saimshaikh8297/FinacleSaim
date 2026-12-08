"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import operator
from typing import Annotated, TypedDict

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

# Step 5: import by name so the test's monkeypatch reaches these names in this module
from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


# Step 6: state schema
# Lists use operator.add as reducer so each node can return a one-item list and
# LangGraph appends it rather than replacing the whole list.
# Scalar fields (int, str, list of tool calls) are replaced on each update.
class AgentState(TypedDict):
    contents: Annotated[list, operator.add]       # growing conversation for Gemini
    steps: Annotated[list, operator.add]           # "What I did" lines in order
    tool_results: Annotated[list, operator.add]    # raw tool outputs for citation logic
    ai_calls: int                                  # how many call_model calls so far
    input_tokens: int                              # running sum
    output_tokens: int                             # running sum
    total_tokens: int                              # running sum
    reply: str                                     # model's latest text answer
    tool_calls: list                               # tool calls the model just requested
    tools: list                                    # MCP tool list, fetched once at start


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

    # Step 10 (part 1): fetch the tool list once before the graph runs
    tools = await list_tools(session)

    # Step 7: model node — one call to Gemini, update conversation and counters
    async def _model_node(state: AgentState) -> dict:
        result = await call_model(state["contents"], state["tools"])
        usage = result["usage_metadata"]
        return {
            "contents": [result["content"]],           # append model reply to conversation
            "steps": [ai_step(state["ai_calls"] + 1, result)],
            "reply": result["text"] if result["text"] else state["reply"],
            "ai_calls": state["ai_calls"] + 1,
            "input_tokens": state["input_tokens"] + usage["input_tokens"],
            "output_tokens": state["output_tokens"] + usage["output_tokens"],
            "total_tokens": state["total_tokens"] + usage["total_tokens"],
            "tool_calls": result["tool_calls"],
        }

    # Step 8: tool node — run every tool the model asked for, then give Gemini the results
    # Defined as a closure so it can access `session` and `asker_id` without putting them in state.
    async def _tool_node(state: AgentState) -> dict:
        pairs = []
        new_steps = []
        new_tool_results = []

        for call in state["tool_calls"]:
            start = __import__("time").time()
            try:
                result = await call_tool(session, call.name, dict(call.args), asker_id)
                exc = None
            except Exception as e:
                result = e
                exc = e

            elapsed = round(__import__("time").time() - start, 2)
            pairs.append((call, result))
            new_steps.append(tool_step(call.name, result, elapsed))

            if exc is None:
                new_tool_results.append({"name": call.name, "data": result})

        return {
            "contents": [tool_reply(pairs)],   # append tool results to conversation
            "steps": new_steps,
            "tool_results": new_tool_results,
        }

    # Step 9: routing edge — reads state only, changes nothing
    def _route(state: AgentState) -> str:
        if state["tool_calls"] and state["ai_calls"] < MAX_AI_CALLS:
            return "tool_node"
        return END

    # Step 10 (part 2): wire the graph
    graph = StateGraph(AgentState)
    graph.add_node("model_node", _model_node)
    graph.add_node("tool_node", _tool_node)
    graph.set_entry_point("model_node")
    graph.add_conditional_edges("model_node", _route)
    graph.add_edge("tool_node", "model_node")
    app = graph.compile()

    # Step 11: seed initial state and run
    initial: AgentState = {
        "contents": [types.Content(role="user", parts=[types.Part(text=text)])],
        "steps": [],
        "tool_results": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "reply": "",
        "tool_calls": [],
        "tools": tools,
    }
    final = await app.ainvoke(initial)

    # Step 12: return the result dict
    return {
        "reply": final["reply"],
        "steps": final["steps"],
        "ai_calls": final["ai_calls"],
        "input_tokens": final["input_tokens"],
        "output_tokens": final["output_tokens"],
        "total_tokens": final["total_tokens"],
        "tool_results": final["tool_results"],
    }
