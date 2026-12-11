
from app.tools.application_tools import check_application_status_tool


def test_application_status_tool():
    result = check_application_status_tool.invoke({
        "application_id": "APP10245"
    })

    assert result["success"] is True
    assert result["status"] == "Under Review"


def test_application_status_tool_invalid_id():
    result = check_application_status_tool.invoke({
        "application_id": "APP99999"
    })

    assert result["success"] is False
