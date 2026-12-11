
from app.tools.fee_tools import get_fee_structure_tool


def test_fee_structure_tool():
    result = get_fee_structure_tool.invoke({
        "course_id": "MBA"
    })

    assert result["success"] is True
    assert result["course_id"] == "MBA"
    assert result["total_program_fee"] == 424000


def test_fee_structure_tool_invalid_course():
    result = get_fee_structure_tool.invoke({
        "course_id": "INVALID"
    })

    assert result["success"] is False
