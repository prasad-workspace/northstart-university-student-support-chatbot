from app.tools.admission_tools import check_eligibility


def test_check_eligibility_tool():

    result = check_eligibility.invoke({
        "course_id": "MBA"
    })

    assert result["success"] is True
    assert result["eligibility"]["course_id"] == "MBA"


def test_check_eligibility_tool_invalid_course():

    result = check_eligibility.invoke({
        "course_id": "INVALID"
    })

    assert result["success"] is False