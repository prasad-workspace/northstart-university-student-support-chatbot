from app.services.knowledge_base import load_json


def get_eligibility_criteria(course_id: str) -> dict:
    """
    Retrieve eligibility criteria for a university course.
    """

    if not course_id or not course_id.strip():
        return {
            "success": False,
            "error": "Course ID cannot be empty."
        }

    data = load_json("eligibility_criteria.json")

    course_id = course_id.strip().upper()

    for rule in data["rules"]:

        if rule["course_id"] == course_id:
            return {
                "success": True,
                "academic_year": data["academic_year"],
                "eligibility": rule,
                "general_rules": data["general_rules"]
            }

    return {
        "success": False,
        "error": f"Eligibility criteria not found for {course_id}."
    }