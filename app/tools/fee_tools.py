
from pydantic import BaseModel, Field
from langchain_core.tools import tool

from app.services.fee_service import get_fee_structure


class FeeStructureInput(BaseModel):
    course_id: str = Field(
        description=(
            "University course ID, such as BTECH-CS, BBA, "
            "BCOM, MBA, MCA, or MSC-DS."
        )
    )


@tool(args_schema=FeeStructureInput)
def get_fee_structure_tool(course_id: str) -> dict:
    """
    Retrieve the fee structure and total program fee for a course.

    Use this tool when a student asks about tuition fees,
    examination fees, registration fees, or total program cost.
    """
    return get_fee_structure(course_id)
