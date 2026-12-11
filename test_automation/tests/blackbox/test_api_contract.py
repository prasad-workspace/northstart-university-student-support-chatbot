"""Public HTTP contract tests for the chatbot API."""

from __future__ import annotations

import pytest


pytestmark = pytest.mark.blackbox


def test_valid_chat_request_returns_public_response_contract(blackbox_http_client):
    response = blackbox_http_client.post(
        "/api/chat",
        json={
            "query": "What is the total fee for the MBA program?",
            "session_id": "blackbox-contract-valid",
        },
    )

    assert response.status_code == 200, response.text
    payload = response.json()

    assert payload["success"] is True
    assert payload["session_id"] == "blackbox-contract-valid"
    assert isinstance(payload["response"], str)
    assert payload["response"].strip()
    assert isinstance(payload["trace"], dict)
    assert isinstance(payload["duration_ms"], (int, float))


@pytest.mark.parametrize(
    "request_payload",
    [
        {"query": "", "session_id": "blackbox-empty-query"},
        {"query": "What is the MBA fee?", "session_id": ""},
        {"session_id": "blackbox-missing-query"},
        {"query": "What is the MBA fee?"},
    ],
    ids=["empty-query", "empty-session", "missing-query", "missing-session"],
)
def test_invalid_chat_request_is_rejected(blackbox_http_client, request_payload):
    response = blackbox_http_client.post("/api/chat", json=request_payload)

    assert response.status_code == 422, response.text
    payload = response.json()
    assert isinstance(payload.get("detail"), list)


@pytest.mark.parametrize(
    "request_payload",
    [
        {"query": 123, "session_id": "blackbox-wrong-query-type"},
        {"query": "What is the MBA fee?", "session_id": 123},
    ],
    ids=["query-is-not-string", "session-is-not-string"],
)
def test_wrong_chat_field_types_are_rejected(blackbox_http_client, request_payload):
    response = blackbox_http_client.post("/api/chat", json=request_payload)

    assert response.status_code == 422, response.text
    payload = response.json()
    assert isinstance(payload.get("detail"), list)
