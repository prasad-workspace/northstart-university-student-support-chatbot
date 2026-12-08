
from app.services.deadline_service import get_admission_deadline


def test_get_common_admission_timeline():
    result = get_admission_deadline()

    assert result["success"] is True
    assert result["academic_year"] == "2027-2028"

    timeline = result["common_timeline"]

    assert timeline["application_opening"] == "2027-02-01"
    assert timeline["application_deadline"] == "2027-06-30"
    assert timeline["document_verification_deadline"] == "2027-07-10"
    assert timeline["entrance_assessment_completion"] == "2027-07-15"
    assert timeline["admission_confirmation_deadline"] == "2027-07-25"
    assert timeline["academic_session_start"] == "2027-08-01"


def test_get_mba_assessment_information():
    result = get_admission_deadline("MBA")

    assert result["success"] is True
    assert result["course_id"] == "MBA"
    assert result["course_specific_assessment"] == (
        "N-CAT or accepted national entrance examination"
    )


def test_get_btech_assessment_information():
    result = get_admission_deadline("BTECH-CS")

    assert result["success"] is True
    assert result["course_specific_assessment"] == (
        "University Technical Aptitude Assessment"
    )


def test_course_id_is_case_insensitive():
    result = get_admission_deadline("mba")

    assert result["success"] is True
    assert result["course_id"] == "MBA"


def test_course_without_additional_assessment():
    result = get_admission_deadline("BBA")

    assert result["success"] is True
    assert result["course_specific_assessment"] == (
        "No additional university entrance assessment defined"
    )


def test_invalid_course_id():
    result = get_admission_deadline("INVALID")

    assert result["success"] is False
    assert "not found" in result["error"]


def test_empty_course_id():
    result = get_admission_deadline("")

    assert result["success"] is False
    assert result["error"] == "Course ID cannot be empty."
