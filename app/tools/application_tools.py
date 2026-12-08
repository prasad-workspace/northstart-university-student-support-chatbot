
from pydantic import BaseModel, Field
from langchain_core.tools import tool

from app.services.application_service import (
    check_application_status
)


class ApplicationStatusInput(BaseModel):
    application_id: str = Field(
        description=(
            "The university application ID, for example "
            "APP10245 or APP10246."
        )
    )


@tool(args_schema=ApplicationStatusInput)
def check_application_status_tool(application_id: str) -> dict:
    """
    Check the current status of a university admission application.

    Use this tool when a student asks about their application status,
    application progress, or pending documents.

    This tool only retrieves application information.
    It cannot modify, approve, reject, or update applications.
    """
    return check_application_status(application_id)
