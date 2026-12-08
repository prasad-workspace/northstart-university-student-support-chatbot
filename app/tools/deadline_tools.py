
from pydantic import BaseModel, Field
from langchain_core.tools import tool

from app.services.deadline_service import get_admission_deadline


class AdmissionDeadlineInput(BaseModel):
    course_id: str | None = Field(
        default=None,
        description=(
            "Optional university course ID, such as BTECH-CS, BBA, "
            "BCOM, MBA, MCA, or MSC-DS. Provide it when the student "
            "asks about a course-specific entrance assessment."
        )
    )


@tool(args_schema=AdmissionDeadlineInput)
def get_admission_deadline_tool(course_id: str | None = None) -> dict:
    """
    Retrieve admission dates and course-specific assessment information.

    Use this tool when a student asks about application opening dates,
    application deadlines, document verification, entrance assessment
    completion, admission confirmation, or session start dates.
    """
    return get_admission_deadline(course_id)
