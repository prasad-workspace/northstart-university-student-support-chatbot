
from app.services.agent_runner import run_agent_query


def test_agent_remembers_application_id_across_messages():
    session_id = "memory_test_session"

    first_result = run_agent_query(
        query=(
            "My application ID is APP10245. "
            "Please remember it for this conversation."
        ),
        session_id=session_id
    )

    assert first_result["success"] is True

    second_result = run_agent_query(
        query="What is the current status of my application?",
        session_id=session_id
    )

    assert second_result["success"] is True

    tool_calls = second_result["trace"]["tool_calls"]

    application_calls = [
        call
        for call in tool_calls
        if call["tool_name"] == "check_application_status_tool"
    ]

    assert len(application_calls) >= 1
    assert (
        application_calls[0]["arguments"]["application_id"]
        == "APP10245"
    )
