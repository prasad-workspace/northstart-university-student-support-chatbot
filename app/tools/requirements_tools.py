
from pydantic import BaseModel, Field
from langchain_core.tools import tool

from app.services.requirements_service import (
    get_admission_requirements
)


class AdmissionRequirementsInput(BaseModel):
    course_id: str = Field(
        description=(
            "University course ID, such as BTECH-CS, BBA, "
            "BCOM, MBA, MCA, or MSC-DS."
        )
    )


@tool(args_schema=AdmissionRequirementsInput)
def get_admission_requirements_tool(course_id: str) -> dict:
    """
    Retrieve the admission document requirements and application
    process for a university course.

    Use this tool when a student asks which documents are required,
    what documents they need to upload, or what the admission
    application process involves.
    """
    return get_admission_requirements(course_id)
