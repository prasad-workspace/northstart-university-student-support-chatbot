
from app.agents.admission_agent import get_admission_agent


def test_agent_selects_fee_tool_for_mba_fee_query():
    agent = get_admission_agent()

    result = agent.invoke({
        "messages": [
            {
                "role": "user",
                "content": "What is the total program fee for MBA?"
            }
        ],
    }, config={
        "configurable": {
            "thread_id": "session_id_01"
        }
    })

    messages = result["messages"]

    tool_calls = [
        tool_call
        for message in messages
        for tool_call in getattr(message, "tool_calls", [])
    ]

    assert any(
        call["name"] == "get_fee_structure_tool"
        for call in tool_calls
    )

    fee_tool_call = next(
        call
        for call in tool_calls
        if call["name"] == "get_fee_structure_tool"
    )

    assert fee_tool_call["args"]["course_id"] == "MBA"

    # Confirm that the agent produced a final assistant response.
    assert messages[-1].type == "ai"
    assert messages[-1].content
