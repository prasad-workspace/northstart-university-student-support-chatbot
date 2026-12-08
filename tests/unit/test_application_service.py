
from app.services.application_service import check_application_status


def test_application_under_review():
    result = check_application_status("APP10245")

    assert result["success"] is True
    assert result["status"] == "Under Review"
    assert result["course_id"] == "MBA"
    assert result["pending_documents"] == []
    assert "currently being reviewed" in result["status_description"]


def test_application_documents_pending():
    result = check_application_status("APP10246")

    assert result["success"] is True
    assert result["status"] == "Documents Pending"
    assert result["pending_documents"] == ["12th Marksheet"]


def test_application_approved():
    result = check_application_status("APP10247")

    assert result["success"] is True
    assert result["status"] == "Approved"


def test_application_rejected():
    result = check_application_status("APP10248")

    assert result["success"] is True
    assert result["status"] == "Rejected"


def test_application_submitted():
    result = check_application_status("APP10249")

    assert result["success"] is True
    assert result["status"] == "Submitted"


def test_application_id_is_case_insensitive():
    result = check_application_status("app10245")

    assert result["success"] is True
    assert result["application_id"] == "APP10245"


def test_invalid_application_id():
    result = check_application_status("APP99999")

    assert result["success"] is False
    assert "Application not found" in result["error"]


def test_empty_application_id():
    result = check_application_status("")

    assert result["success"] is False
    assert result["error"] == "Application ID cannot be empty."
