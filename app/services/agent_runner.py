
from time import perf_counter

from langchain_core.messages import ToolMessage

from app.agents.admission_agent import get_admission_agent


def extract_execution_trace(messages: list) -> list:
    tool_calls = []
    tool_call_lookup = {}

    for message in messages:

        # Capture tool calls made by the LLM.
        for call in getattr(message, "tool_calls", []):
            trace_item = {
                "tool_call_id": call.get("id"),
                "tool_name": call["name"],
                "arguments": call["args"],
                "result": None
            }

            tool_calls.append(trace_item)
            tool_call_lookup[call.get("id")] = trace_item

        # Capture results returned by tools.
        if isinstance(message, ToolMessage):
            trace_item = tool_call_lookup.get(
                message.tool_call_id
            )

            if trace_item:
                trace_item["result"] = message.content

    return tool_calls


def run_agent_query(query: str, session_id: str) -> dict:
    if not query or not query.strip():
        raise ValueError("Query cannot be empty.")

    if not session_id or not session_id.strip():
        raise ValueError("Session ID cannot be empty.")

    agent = get_admission_agent()

    start_time = perf_counter()

    try:
        result = agent.invoke(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": query.strip()
                    }
                ]
            },
            config={
                "configurable": {
                    "thread_id": session_id
                }
            }
        )

        messages = result["messages"]

        # Find the latest assistant message containing a final answer.
        final_response = next(
            (
                message.content
                for message in reversed(messages)
                if message.type == "ai"
                and message.content
                and not getattr(message, "tool_calls", [])
            ),
            ""
        )

        execution_trace = extract_execution_trace(messages)

        return {
            "success": True,
            "session_id": session_id,
            "response": final_response,
            "trace": {
                "tool_calls": execution_trace
            },
            "duration_ms": round(
                (perf_counter() - start_time) * 1000,
                2
            )
        }

    except Exception as exc:
        return {
            "success": False,
            "session_id": session_id,
            "response": None,
            "trace": {
                "tool_calls": [],
                "error": str(exc)
            },
            "duration_ms": round(
                (perf_counter() - start_time) * 1000,
                2
            )
        }
