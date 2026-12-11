import pytest

from app.services.agent_runner import extract_execution_trace
from langchain_core.messages import AIMessage, ToolMessage


pytestmark = pytest.mark.whitebox


def test_trace_pairs_tool_call_with_tool_result():
    assistant_message = AIMessage(
        content="",
        tool_calls=[
            {
                "name": "get_fee_structure_tool",
                "args": {"course_id": "MBA"},
                "id": "call-fee-1",
                "type": "tool_call",
            }
        ],
    )
    tool_message = ToolMessage(
        content="{\"success\": true, \"total_program_fee\": 424000}",
        tool_call_id="call-fee-1",
    )

    trace = extract_execution_trace([assistant_message, tool_message])

    assert len(trace) == 1
    assert trace[0]["tool_name"] == "get_fee_structure_tool"
    assert trace[0]["arguments"] == {"course_id": "MBA"}
    assert trace[0]["result"] == tool_message.content


def test_unmatched_tool_result_does_not_create_a_fake_tool_call():
    tool_message = ToolMessage(
        content="tool result without a captured call",
        tool_call_id="missing-call",
    )

    assert extract_execution_trace([tool_message]) == []
