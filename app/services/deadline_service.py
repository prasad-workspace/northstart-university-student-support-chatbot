
from app.services.knowledge_base import load_json


def get_admission_deadline(course_id: str | None = None) -> dict:
    data = load_json("admission_deadlines.json")

    result = {
        "success": True,
        "academic_year": data["academic_year"],
        "common_timeline": data["common_timeline"],
        "notes": data["notes"]
    }

    if course_id is not None:
        if not course_id.strip():
            return {
                "success": False,
                "error": "Course ID cannot be empty."
            }

        course_id = course_id.strip().upper()
        assessments = data["course_specific_assessments"]

        if course_id not in assessments:
            return {
                "success": False,
                "error": f"Admission deadline information not found for {course_id}."
            }

        result["course_id"] = course_id
        result["course_specific_assessment"] = assessments[course_id]

    return result
