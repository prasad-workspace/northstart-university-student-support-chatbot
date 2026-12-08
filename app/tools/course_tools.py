from pydantic import BaseModel, Field
from langchain_core.tools import tool

from app.services.course_service import find_courses


class SearchCoursesInput(BaseModel):

    keyword: str = Field(
        description=(
            "Course name, course ID, degree level, "
            "or specialization to search for."
        )
    )


@tool(args_schema=SearchCoursesInput)
def search_courses(keyword: str) -> dict:
    """
    Search available university courses.

    Use this tool when a student asks about available
    programs, courses, degree levels, or specializations.
    """

    return find_courses(keyword)