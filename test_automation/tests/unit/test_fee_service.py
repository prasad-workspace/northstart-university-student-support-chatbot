
from app.services.fee_service import get_fee_structure


def test_get_mba_fee_structure():
    result = get_fee_structure("MBA")

    assert result["success"] is True
    assert result["course_id"] == "MBA"
    assert result["academic_year"] == "2027-2028"
    assert result["currency"] == "INR"

    assert result["fee_breakdown"]["annual_tuition"] == 200000
    assert result["fee_breakdown"]["annual_exam_fee"] == 6000
    assert result["fee_breakdown"]["one_time_registration_fee"] == 12000
    assert result["fee_breakdown"]["duration_years"] == 2

    assert result["total_program_fee"] == 424000


def test_get_btech_fee_structure():
    result = get_fee_structure("BTECH-CS")

    assert result["success"] is True
    assert result["total_program_fee"] == 630000


def test_course_id_is_case_insensitive():
    result = get_fee_structure("mba")

    assert result["success"] is True
    assert result["course_id"] == "MBA"


def test_invalid_course_id():
    result = get_fee_structure("INVALID")

    assert result["success"] is False
    assert "not found" in result["error"]


def test_empty_course_id():
    result = get_fee_structure("")

    assert result["success"] is False
    assert result["error"] == "Course ID cannot be empty."
