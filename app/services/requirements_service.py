
from app.services.knowledge_base import load_json


def get_admission_requirements(course_id: str) -> dict:
    if not course_id or not course_id.strip():
        return {
            "success": False,
            "error": "Course ID cannot be empty."
        }

    course_id = course_id.strip().upper()

    courses_data = load_json("courses.json")
    requirements_data = load_json("admission_requirements.json")

    # Find the course to determine whether it is UG or PG.
    course = next(
        (
            item
            for item in courses_data["courses"]
            if item["course_id"] == course_id
        ),
        None
    )

    if course is None:
        return {
            "success": False,
            "error": f"Course not found: {course_id}."
        }

    course_level = course["level"]

    if course_level is None:
        return {
            "success": False,
            "error": f"Unsupported course level: {course_level}."
        }

    common_documents = requirements_data["common_documents"].get(
        course_level,
        []
    )

    course_specific_documents = (
        requirements_data["course_specific_documents"].get(
            course_id,
            []
        )
    )

    all_documents = common_documents + course_specific_documents

    return {
        "success": True,
        "academic_year": requirements_data["academic_year"],
        "course_id": course_id,
        "course_name": course["name"],
        "course_level": course_level,
        "common_documents": common_documents,
        "course_specific_documents": course_specific_documents,
        "required_documents": all_documents,
        "process_steps": requirements_data["process_steps"],
        "notes": requirements_data["notes"]
    }
