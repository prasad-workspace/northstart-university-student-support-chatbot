from app.services.knowledge_base import load_json


def find_courses(keyword: str) -> dict:
    """
    Search courses using course name, course ID,
    degree level, or specialization.
    """

    if not keyword or not keyword.strip():
        return {
            "success": False,
            "count": 0,
            "courses": [],
            "error": "Search keyword cannot be empty."
        }

    data = load_json("courses.json")

    keyword = keyword.strip().lower()
    matches = []

    for course in data["courses"]:

        searchable_text = " ".join([
            course.get("course_id", ""),
            course.get("name", ""),
            course.get("level", ""),
            *course.get("specializations", [])
        ]).lower()

        if keyword in searchable_text:
            matches.append(course)

    return {
        "success": True,
        "count": len(matches),
        "courses": matches
    }