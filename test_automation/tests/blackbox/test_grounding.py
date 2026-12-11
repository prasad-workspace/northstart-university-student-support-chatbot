"""HTTP-only grounding evaluation using approved reference context."""

from __future__ import annotations

from uuid import uuid4

import pytest
from deepeval import assert_test
from deepeval.test_case import LLMTestCase

from test_automation.utils.evaluators.blackbox_metrics import (
    answer_relevancy_metric,
    grounding_faithfulness_metric,
)
from test_automation.utils.evaluators.golden_cases import golden_id, load_goldens


pytestmark = [pytest.mark.blackbox, pytest.mark.llm]

GOLDENS = load_goldens("test_automation/data/blackbox/grounding_goldens.json")


@pytest.mark.parametrize("golden", GOLDENS, ids=golden_id)
def test_api_response_is_grounded_in_approved_context(blackbox_http_client, golden):
    response = blackbox_http_client.post(
        "/api/chat",
        json={
            "query": golden.input,
            "session_id": f"blackbox-grounding-{golden_id(golden)}-{uuid4().hex}",
        },
    )

    assert response.status_code == 200, response.text
    payload = response.json()
    assert payload.get("success") is True, payload
    actual_output = payload.get("response")
    assert isinstance(actual_output, str) and actual_output.strip(), payload

    metadata = getattr(golden, "additional_metadata", {}) or {}
    threshold = float(metadata.get("threshold", 0.8))
    test_case = LLMTestCase(
        name=golden_id(golden),
        input=golden.input,
        actual_output=actual_output,
        expected_output=golden.expected_output,
        retrieval_context=metadata.get("reference_context", []),
    )

    assert_test(
        test_case=test_case,
        metrics=[
            grounding_faithfulness_metric(threshold=threshold),
            answer_relevancy_metric(threshold=threshold),
        ],
        run_async=False,
    )
