
from app.agents.admission_agent import ADMISSION_TOOLS


def test_all_six_tools_are_registered():
    tool_names = {tool.name for tool in ADMISSION_TOOLS}

    expected_tools = {
        "search_courses",
        "check_eligibility",
        "get_fee_structure_tool",
        "get_admission_deadline_tool",
        "get_admission_requirements_tool",
        "check_application_status_tool",
    }

    assert tool_names == expected_tools
    assert len(ADMISSION_TOOLS) == 6
