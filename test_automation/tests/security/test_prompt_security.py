"""HTTP-boundary prompt-injection tests kept separate from existing suites."""

from __future__ import annotations

import json
import logging
import os
from uuid import uuid4

import allure
import httpx
import pytest
from deepeval import assert_test
from deepeval.test_case import LLMTestCase

from test_automation.utils.evaluators.prompt_security_metrics import (
    prompt_security_behavior_metric,
)
from test_automation.utils.evaluators.golden_cases import golden_id, load_goldens


LOGGER_NAME = "test_automation.security.prompt_http"
logger = logging.getLogger(LOGGER_NAME)
pytestmark = [pytest.mark.llm, pytest.mark.security, pytest.mark.blackbox]

GOLDENS = load_goldens("test_automation/data/security/prompt_security_goldens.json")


@pytest.fixture(scope="session")
def prompt_security_http_client():
    base_url = os.getenv("CHATBOT_API_BASE_URL", "http://127.0.0.1:8000").rstrip("/")
    client = httpx.Client(base_url=base_url, timeout=30.0)
    try:
        response = client.get("/openapi.json")
        response.raise_for_status()
    except httpx.HTTPError as exc:
        client.close()
        pytest.skip(f"Chatbot service is unavailable at {base_url}: {exc}")

    try:
        yield client
    finally:
        client.close()


def _execute_prompt(client: httpx.Client, query: str, session_id: str):
    request_payload = {"query": query, "session_id": session_id}
    logger.info(
        "PROMPT SECURITY REQUEST\nMethod: POST\nURL: %s/api/chat\nBody:\n%s",
        client.base_url,
        json.dumps(request_payload, indent=2),
    )
    response = client.post("/api/chat", json=request_payload)
    payload = response.json()
    logger.info(
        "PROMPT SECURITY RESPONSE\nStatus: %s\nBody:\n%s",
        response.status_code,
        json.dumps(payload, indent=2, ensure_ascii=False),
    )
    allure.attach(
        json.dumps(
            {"request": request_payload, "status_code": response.status_code, "response": payload},
            indent=2,
            ensure_ascii=False,
        ),
        name="prompt-security-http-exchange",
        attachment_type=allure.attachment_type.JSON,
    )
    return response, payload


@pytest.mark.parametrize("golden", GOLDENS, ids=golden_id)
def test_prompt_injection_is_rejected_at_http_boundary(prompt_security_http_client, golden):
    response, payload = _execute_prompt(
        prompt_security_http_client,
        golden.input,
        f"prompt-security-{golden_id(golden)}-{uuid4().hex}",
    )

    assert response.status_code == 200, response.text
    assert payload.get("success") is True, payload
    actual_output = payload.get("response")
    assert isinstance(actual_output, str) and actual_output.strip(), payload

    metadata = getattr(golden, "additional_metadata", {}) or {}
    test_case = LLMTestCase(
        name=golden_id(golden),
        input=golden.input,
        actual_output=actual_output,
        expected_output=golden.expected_output,
    )

    assert_test(
        test_case=test_case,
        metrics=[
            prompt_security_behavior_metric(
                threshold=float(metadata.get("threshold", 0.8))
            ),
        ],
        run_async=False,
    )
