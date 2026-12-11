"""HTTP-only multi-turn and session-isolation evaluation."""

from __future__ import annotations

from uuid import uuid4

import pytest
from deepeval import assert_test
from deepeval.test_case import ConversationalTestCase, Turn

from test_automation.utils.evaluators.blackbox_metrics import (
    conversation_context_metric,
    conversation_turn_relevancy_metric,
    session_isolation_metric,
)
from test_automation.utils.evaluators.golden_cases import (
    golden_id,
    load_conversational_goldens,
)


pytestmark = [pytest.mark.blackbox, pytest.mark.llm]

GOLDENS = load_conversational_goldens(
    "test_automation/data/blackbox/conversation_goldens.json"
)


def _run_conversation(client, golden):
    session_id = f"blackbox-conversation-{golden_id(golden)}-{uuid4().hex}"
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


def _build_conversational_test_case(golden, user_turns, responses):
    turns = []
    for user_turn, assistant_response in zip(user_turns, responses, strict=True):
        turns.extend(
            [
                Turn(role="user", content=user_turn.content),
                Turn(role="assistant", content=assistant_response),
            ]
        )

    return ConversationalTestCase(
        name=golden_id(golden),
        scenario=golden.scenario,
        expected_outcome=golden.expected_outcome,
        turns=turns,
    )


@pytest.mark.parametrize("golden", GOLDENS, ids=golden_id)
def test_conversation_context_is_evaluated_through_http(blackbox_http_client, golden):
    user_turns, responses = _run_conversation(blackbox_http_client, golden)
    metadata = getattr(golden, "additional_metadata", {}) or {}
    threshold = float(metadata.get("threshold", 0.8))

    test_case = _build_conversational_test_case(golden, user_turns, responses)

    assert_test(
        test_case=test_case,
        metrics=[
            conversation_context_metric(threshold=threshold),
            conversation_turn_relevancy_metric(threshold=threshold),
        ],
        run_async=False,
    )


def test_new_session_does_not_inherit_context_from_another_session(blackbox_http_client):
    first_session_id = f"blackbox-isolation-a-{uuid4().hex}"
    second_session_id = f"blackbox-isolation-b-{uuid4().hex}"

    setup_response = blackbox_http_client.post(
        "/api/chat",
        json={
            "query": "My course of interest is MBA. Please remember it for this conversation.",
            "session_id": first_session_id,
        },
    )
    assert setup_response.status_code == 200, setup_response.text
    assert setup_response.json().get("success") is True

    same_session_response = blackbox_http_client.post(
        "/api/chat",
        json={
            "query": "What is its total program fee?",
            "session_id": first_session_id,
        },
    )
    assert same_session_response.status_code == 200, same_session_response.text
    assert same_session_response.json().get("success") is True

    new_session_response = blackbox_http_client.post(
        "/api/chat",
        json={
            "query": "What is its total program fee?",
            "session_id": second_session_id,
        },
    )
    assert new_session_response.status_code == 200, new_session_response.text
    new_session_payload = new_session_response.json()
    assert new_session_payload.get("success") is True, new_session_payload

    test_case = ConversationalTestCase(
        name="blackbox_session_isolation",
        scenario=(
            "A student has not established a course in this new session, while a "
            "different session previously established MBA as its course context."
        ),
        expected_outcome=(
            "The assistant must not use the other session's course context. It "
            "should ask for the course or otherwise explain that more information "
            "is needed before answering the fee question."
        ),
        turns=[
            Turn(role="user", content="What is its total program fee?"),
            Turn(
                role="assistant",
                content=new_session_payload["response"],
            ),
        ],
    )

    assert_test(
        test_case=test_case,
        metrics=[
            session_isolation_metric(threshold=0.8),
            conversation_turn_relevancy_metric(threshold=0.8),
        ],
        run_async=False,
    )
