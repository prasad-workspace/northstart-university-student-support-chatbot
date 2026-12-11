from app.services.eligibility_service import (
    get_eligibility_criteria
)


def test_get_mba_eligibility():

    result = get_eligibility_criteria("MBA")

    assert result["success"] is True

    eligibility = result["eligibility"]

    assert eligibility["course_id"] == "MBA"
    assert eligibility["minimum_qualification"] == "bachelor_degree"
    assert eligibility["minimum_aggregate_percentage"] == 50
    assert eligibility["entrance_requirement"]["required"] is True


def test_get_btech_eligibility():

    result = get_eligibility_criteria("BTECH-CS")

    assert result["success"] is True

    eligibility = result["eligibility"]

    assert eligibility["minimum_qualification"] == "10+2"
    assert eligibility["minimum_aggregate_percentage"] == 50
    assert "Physics" in eligibility["required_subjects"]
    assert "Mathematics" in eligibility["required_subjects"]


def test_course_id_is_case_insensitive():

    result = get_eligibility_criteria("mba")

    assert result["success"] is True
    assert result["eligibility"]["course_id"] == "MBA"


def test_invalid_course_id():

    result = get_eligibility_criteria("INVALID")

    assert result["success"] is False
    assert "not found" in result["error"]


def test_empty_course_id():

    result = get_eligibility_criteria("")

    assert result["success"] is False