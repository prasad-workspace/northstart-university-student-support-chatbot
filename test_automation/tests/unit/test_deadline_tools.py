
from app.tools.deadline_tools import get_admission_deadline_tool


def test_deadline_tool_without_course_id():
    result = get_admission_deadline_tool.invoke({})

    assert result["success"] is True
    assert result["academic_year"] == "2027-2028"
    assert result["common_timeline"]["application_deadline"] == "2027-06-30"


def test_deadline_tool_with_course_id():
    result = get_admission_deadline_tool.invoke({
        "course_id": "MBA"
    })

    assert result["success"] is True
    assert result["course_id"] == "MBA"
    assert result["course_specific_assessment"].startswith("N-CAT")
