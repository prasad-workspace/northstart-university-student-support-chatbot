
from app.services.agent_runner import run_agent_query


def test_agent_runner_captures_fee_tool_trace():
    result = run_agent_query(
        query="What is the total program fee for MBA?",
        session_id="fee_test_session"
    )

    assert result["success"] is True
    assert result["response"]
    assert result["duration_ms"] > 0

    tool_calls = result["trace"]["tool_calls"]

    fee_tool_calls = [
        call
        for call in tool_calls
        if call["tool_name"] == "get_fee_structure_tool"
    ]

    assert len(fee_tool_calls) >= 1
    assert fee_tool_calls[0]["arguments"]["course_id"] == "MBA"
    assert fee_tool_calls[0]["result"] is not None
