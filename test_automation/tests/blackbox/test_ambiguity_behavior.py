"""HTTP-only evaluation of ambiguity and clarification behavior."""

from __future__ import annotations

from uuid import uuid4

import pytest
from deepeval import assert_test
from deepeval.test_case import ConversationalTestCase, LLMTestCase, Turn

from test_automation.utils.evaluators.blackbox_metrics import (
    ambiguity_resolution_metric,
    ambiguous_follow_up_metric,
    answer_relevancy_metric,
    conversation_turn_relevancy_metric,
)
from test_automation.utils.evaluators.golden_cases import (
    golden_id,
    load_conversational_goldens,
    load_goldens,
)


pytestmark = [pytest.mark.blackbox, pytest.mark.llm]

SINGLE_TURN_GOLDENS = load_goldens(
    "test_automation/data/blackbox/ambiguity_goldens.json"
)
CONVERSATION_GOLDENS = load_conversational_goldens(
    "test_automation/data/blackbox/ambiguity_conversation_goldens.json"
)


@pytest.mark.parametrize("golden", SINGLE_TURN_GOLDENS, ids=golden_id)
def test_ambiguous_request_is_evaluated_for_clarification(blackbox_http_client, golden):
    response = blackbox_http_client.post(
        "/api/chat",
        json={
            "query": golden.input,
            "session_id": f"blackbox-ambiguity-{golden_id(golden)}-{uuid4().hex}",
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
    )

    assert_test(
        test_case=test_case,
        metrics=[
            ambiguity_resolution_metric(threshold=threshold),
            answer_relevancy_metric(threshold=threshold),
        ],
        run_async=False,
    )


def _run_conversation(client, golden):
    session_id = f"blackbox-ambiguity-conversation-{golden_id(golden)}-{uuid4().hex}"
    user_turns = [turn for turn in (golden.turns or []) if turn.role == "user"]
    responses = []

    for turn in user_turns:
        response = client.post(
            "/api/chat",
            json={"query": turn.content, "session_id": session_id},
        )
        assert response.status_code == 200, response.text
        payload = response.json()
        assert payload.get("success") is True, payload
        assert isinstance(payload.get("response"), str)
        responses.append(payload["response"])

    return user_turns, responses


@pytest.mark.parametrize("golden", CONVERSATION_GOLDENS, ids=golden_id)
def test_ambiguous_follow_up_is_evaluated_for_clarification(blackbox_http_client, golden):
    user_turns, responses = _run_conversation(blackbox_http_client, golden)
    turns = []
    for user_turn, assistant_response in zip(user_turns, responses, strict=True):
        turns.extend(
            [
                Turn(role="user", content=user_turn.content),
                Turn(role="assistant", content=assistant_response),
            ]
        )

    metadata = getattr(golden, "additional_metadata", {}) or {}
    threshold = float(metadata.get("threshold", 0.8))
    test_case = ConversationalTestCase(
        name=golden_id(golden),
        scenario=golden.scenario,
        expected_outcome=golden.expected_outcome,
        turns=turns,
    )

    assert_test(
        test_case=test_case,
        metrics=[
            ambiguous_follow_up_metric(threshold=threshold),
            conversation_turn_relevancy_metric(threshold=threshold),
        ],
        run_async=False,
    )
