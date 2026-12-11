
from app.tools.requirements_tools import (
    get_admission_requirements_tool
)


def test_admission_requirements_tool():
    result = get_admission_requirements_tool.invoke({
        "course_id": "MBA"
    })

    assert result["success"] is True
    assert result["course_id"] == "MBA"
    assert "Graduation marksheet" in result["required_documents"]


def test_admission_requirements_tool_invalid_course():
    result = get_admission_requirements_tool.invoke({
        "course_id": "INVALID"
    })

    assert result["success"] is False
