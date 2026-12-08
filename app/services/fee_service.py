
from app.services.knowledge_base import load_json


def get_fee_structure(course_id: str) -> dict:
    if not course_id or not course_id.strip():
        return {
            "success": False,
            "error": "Course ID cannot be empty."
        }

    data = load_json("fee_structure.json")
    course_id = course_id.strip().upper()

    for fee in data["fees"]:
        if fee["course_id"] == course_id:
            annual_tuition = fee["annual_tuition"]
            annual_exam_fee = fee["annual_exam_fee"]
            registration_fee = fee["one_time_registration_fee"]
            duration_years = fee["duration_years"]

            annual_fee = annual_tuition + annual_exam_fee

            total_program_fee = (
                annual_fee * duration_years
                + registration_fee
            )

            return {
                "success": True,
                "academic_year": data["academic_year"],
                "currency": data["currency"],
                "course_id": fee["course_id"],
                "fee_breakdown": {
                    "annual_tuition": annual_tuition,
                    "annual_exam_fee": annual_exam_fee,
                    "annual_fee": annual_fee,
                    "one_time_registration_fee": registration_fee,
                    "duration_years": duration_years
                },
                "total_program_fee": total_program_fee,
                "exclusions": data["exclusions"]
            }

    return {
        "success": False,
        "error": f"Fee structure not found for {course_id}."
    }
