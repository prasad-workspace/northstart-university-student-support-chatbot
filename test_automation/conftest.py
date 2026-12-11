import logging

import allure
import pytest


@pytest.fixture(autouse=True)
def attach_application_logs(caplog):
    """Capture application logs and attach them to each Allure test result."""

    caplog.set_level(logging.INFO)
    yield

    if caplog.text:
        allure.attach(
            caplog.text,
            name="application-logs",
            attachment_type=allure.attachment_type.TEXT,
        )
