import logging
import json
from time import perf_counter

from langchain_core.messages import ToolMessage

from app.config.logging import configure_logging
from app.agents.admission_agent import get_admission_agent

from deepeval.integrations.langchain import CallbackHandler


configure_logging()
logger = logging.getLogger(__name__)


def _pretty_value(value: object, limit: int = 4000) -> str:
    """Render log values as readable text or indented JSON."""

    if isinstance(value, str):
        try:
            value = json.loads(value)
        except json.JSONDecodeError:
            text = value
        else:
            text = json.dumps(value, ensure_ascii=False, indent=2, default=str)
    else:
        text = json.dumps(value, ensure_ascii=False, indent=2, default=str)

    return text if len(text) <= limit else f"{text[:limit]}..."


def _format_block(title: str, fields: list[tuple[str, object]]) -> str:
    lines = [f"========== {title} =========="]
    for label, value in fields:
        rendered = _pretty_value(value)
        if "\n" in rendered:
            lines.append(f"{label}:")
            lines.extend(f"  {line}" for line in rendered.splitlines())
        else:
            lines.append(f"{label}: {rendered}")
    lines.append("=" * (len(lines[0])))
    return "\n".join(lines)


def _log_block(title: str, fields: list[tuple[str, object]]) -> None:
    logger.info(_format_block(title, fields))


def extract_execution_trace(messages: list, session_id: str | None = None) -> list:
    tool_calls = []
    tool_call_lookup = {}
    conversation_turn = 0

    for message_index, message in enumerate(messages, start=1):
        message_type = getattr(message, "type", type(message).__name__)
        if message_type in {"human", "user"}:
            conversation_turn += 1

        role = {
            "human": "user",
            "user": "user",
            "ai": "assistant",
            "tool": "tool",
            "system": "system",
        }.get(message_type, message_type)
        _log_block(
            "AGENT MESSAGE",
            [
                ("session_id", session_id or "unknown"),
                ("turn", conversation_turn),
                ("message_index", message_index),
                ("role", role),
                ("content", getattr(message, "content", "")),
            ],
        )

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
            _log_block(
                "TOOL CALL",
                [
                    ("session_id", session_id or "unknown"),
                    ("turn", conversation_turn),
                    ("message_index", message_index),
                    ("name", trace_item["tool_name"]),
                    ("arguments", trace_item["arguments"]),
                ],
            )

        # Capture results returned by tools.
        if isinstance(message, ToolMessage):
            trace_item = tool_call_lookup.get(
                message.tool_call_id
            )

            if trace_item:
                trace_item["result"] = message.content
                _log_block(
                    "TOOL RESULT",
                    [
                        ("session_id", session_id or "unknown"),
                        ("turn", conversation_turn),
                        ("message_index", message_index),
                        ("name", trace_item["tool_name"]),
                        ("result", trace_item["result"]),
                    ],
                )

    return tool_calls


def run_agent_query(query: str, session_id: str) -> dict:
    if not query or not query.strip():
        raise ValueError("Query cannot be empty.")

    if not session_id or not session_id.strip():
        raise ValueError("Session ID cannot be empty.")

    start_time = perf_counter()
    normalized_query = query.strip()
    _log_block(
        "AGENT INPUT",
        [
            ("session_id", session_id),
            ("query", normalized_query),
            (
                "payload",
                {
                    "messages": [
                        {"role": "user", "content": normalized_query}
                    ]
                },
            ),
        ],
    )

    try:
        agent = get_admission_agent()

        # Set up a callback handler to capture the agent's execution trace for deepeval.
        callback_handler = CallbackHandler(
            name="northstar_admission_agent",
            tags=["whitebox", "langchain"],
            metadata={
                "session_id": session_id
            },
            thread_id=session_id
        )

        result = agent.invoke(
            {
                "messages": [
                    {"role": "user", "content": normalized_query}
                ]
            },
            config={
                "configurable": {
                    "thread_id": session_id
                },
                "callbacks": [callback_handler]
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

        execution_trace = extract_execution_trace(messages, session_id)
        duration_ms = round((perf_counter() - start_time) * 1000, 2)
        _log_block(
            "AGENT OUTPUT",
            [
                ("session_id", session_id),
                ("output", final_response),
            ],
        )
        _log_block(
            "AGENT TURN COMPLETED",
            [
                ("session_id", session_id),
                ("duration_ms", duration_ms),
                ("tool_calls", len(execution_trace)),
            ],
        )

        return {
            "success": True,
            "session_id": session_id,
            "response": final_response,
            "trace": {
                "tool_calls": execution_trace
            },
            "duration_ms": duration_ms
        }

    except Exception as exc:
        duration_ms = round((perf_counter() - start_time) * 1000, 2)
        logger.exception(
            _format_block(
                "AGENT ERROR",
                [
                    ("session_id", session_id),
                    ("duration_ms", duration_ms),
                    ("error", str(exc)),
                ],
            )
        )
        return {
            "success": False,
            "session_id": session_id,
            "response": None,
            "trace": {
                "tool_calls": [],
                "error": str(exc)
            },
            "duration_ms": duration_ms
        }
