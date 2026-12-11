import pytest

from app.services.course_service import find_courses


def test_search_course_by_name():

    result = find_courses("computer science")

    assert result["success"] is True
    assert result["count"] == 1
    assert result["courses"][0]["course_id"] == "BTECH-CS"


def test_search_course_by_specialization():

    result = find_courses("Machine Learning")

    assert result["success"] is True
    assert result["count"] == 1

    course_ids = {
        course["course_id"]
        for course in result["courses"]
    }

    assert course_ids == {"MSC-DS"}


def test_search_course_by_course_id():

    result = find_courses("MBA")

    assert result["success"] is True
    assert result["count"] == 1
    assert result["courses"][0]["course_id"] == "MBA"


def test_search_course_with_invalid_keyword():

    result = find_courses("aerospace engineering")

    assert result["success"] is True
    assert result["count"] == 0
    assert result["courses"] == []


def test_search_course_with_empty_keyword():

    result = find_courses("")

    assert result["success"] is False
    assert result["count"] == 0