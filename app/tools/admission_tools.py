from pydantic import BaseModel, Field
from langchain_core.tools import tool

from app.services.eligibility_service import (
    get_eligibility_criteria
)


class EligibilityInput(BaseModel):

    course_id: str = Field(
        description=(
            "University course ID, such as BTECH-CS, "
            "BBA, BCOM, MBA, MCA, or MSC-DS."
        )
    )


@tool(args_schema=EligibilityInput)
def check_eligibility(course_id: str) -> dict:
    """
    Retrieve admission eligibility criteria for a university course.

    Use this tool when a student asks about minimum qualifications,
    required academic percentage, accepted streams, required subjects,
    or entrance examination requirements.
    """

    return get_eligibility_criteria(course_id)