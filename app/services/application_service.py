
from app.services.knowledge_base import load_json


def check_application_status(application_id: str) -> dict:
    if not application_id or not application_id.strip():
        return {
            "success": False,
            "error": "Application ID cannot be empty."
        }

    data = load_json(
        "application_records.json",
        folder="applications"
    )

    application_id = application_id.strip().upper()

    for record in data["records"]:
        if record["application_id"] == application_id:
            status = record["status"]

            return {
                "success": True,
                "application_id": record["application_id"],
                "course_id": record["course_id"],
                "status": status,
                "status_description": data["status_definitions"].get(
                    status,
                    "Status description is unavailable."
                ),
                "pending_documents": record["pending_documents"]
            }

    return {
        "success": False,
        "error": f"Application not found: {application_id}."
    }
