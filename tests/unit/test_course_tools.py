from app.tools.course_tools import search_courses


def test_search_courses_tool():

    result = search_courses.invoke({
        "keyword": "MBA"
    })

    assert result["success"] is True
    assert result["count"] == 1
    assert result["courses"][0]["course_id"] == "MBA"