
from app.services.requirements_service import (
    get_admission_requirements
)


def test_get_mba_admission_requirements():
    result = get_admission_requirements("MBA")
    
    print(result)

    assert result["success"] is True
    assert result["course_id"] == "MBA"
    assert result["course_level"] == "postgraduate"

    assert "Graduation marksheet" in result["common_documents"]
    assert "Degree certificate" in result["common_documents"]

    assert (
        "N-CAT or accepted national entrance examination scorecard"
        in result["course_specific_documents"]
    )

    assert (
        "N-CAT or accepted national entrance examination scorecard"
        in result["required_documents"]
    )


def test_get_btech_admission_requirements():
    result = get_admission_requirements("BTECH-CS")

    assert result["success"] is True
    assert result["course_level"] == "undergraduate"

    assert "10th marksheet" in result["common_documents"]
    assert "12th marksheet" in result["common_documents"]

    assert (
        "University Technical Aptitude Assessment result"
        in result["course_specific_documents"]
    )


def test_get_bba_admission_requirements():
    result = get_admission_requirements("BBA")

    assert result["success"] is True
    assert result["course_level"] == "undergraduate"
    assert result["course_specific_documents"] == []

    assert "10th marksheet" in result["required_documents"]
    assert "12th marksheet" in result["required_documents"]


def test_get_mca_admission_requirements():
    result = get_admission_requirements("MCA")

    assert result["success"] is True
    assert result["course_level"] == "postgraduate"
    assert result["course_specific_documents"] == []

    assert "Graduation marksheet" in result["required_documents"]
    assert "Degree certificate" in result["required_documents"]


def test_course_id_is_case_insensitive():
    result = get_admission_requirements("mba")

    assert result["success"] is True
    assert result["course_id"] == "MBA"


def test_invalid_course_id():
    result = get_admission_requirements("INVALID")

    assert result["success"] is False
    assert "Course not found" in result["error"]


def test_empty_course_id():
    result = get_admission_requirements("")

    assert result["success"] is False
    assert result["error"] == "Course ID cannot be empty."
