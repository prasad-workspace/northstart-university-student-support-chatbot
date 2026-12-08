
from fastapi.testclient import TestClient

from app.main import app
from app.api import chat as chat_api


client = TestClient(app)


def test_chat_api_success(monkeypatch):
    def mock_run_agent_query(query, session_id):
        return {
            "success": True,
            "session_id": session_id,
            "response": "The total MBA program fee is INR 424000.",
            "trace": {
                "tool_calls": [
                    {
                        "tool_call_id": "call_123",
                        "tool_name": "get_fee_structure_tool",
                        "arguments": {"course_id": "MBA"},
                        "result": {
                            "success": True,
                            "total_program_fee": 424000
                        }
                    }
                ]
            },
            "duration_ms": 1200.5
        }

    monkeypatch.setattr(
        chat_api,
        "run_agent_query",
        mock_run_agent_query
    )

    response = client.post(
        "/api/chat",
        json={
            "query": "What is the total MBA fee?",
            "session_id": "api_test_001"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["success"] is True
    assert data["session_id"] == "api_test_001"
    assert "424000" in data["response"]

    tool_call = data["trace"]["tool_calls"][0]

    assert tool_call["tool_name"] == "get_fee_structure_tool"
    assert tool_call["arguments"]["course_id"] == "MBA"


def test_chat_api_agent_failure(monkeypatch):
    def mock_run_agent_query(query, session_id):
        return {
            "success": False,
            "session_id": session_id,
            "response": None,
            "trace": {
                "tool_calls": [],
                "error": "Agent execution failed."
            },
            "duration_ms": 100.0
        }

    monkeypatch.setattr(
        chat_api,
        "run_agent_query",
        mock_run_agent_query
    )

    response = client.post(
        "/api/chat",
        json={
            "query": "Tell me about MBA.",
            "session_id": "api_test_002"
        }
    )

    assert response.status_code == 502
    assert response.json()["detail"]["success"] is False


def test_chat_api_validation_error():
    response = client.post(
        "/api/chat",
        json={
            "query": "Tell me about MBA."
        }
    )

    assert response.status_code == 422


def test_chat_api_empty_query():
    response = client.post(
        "/api/chat",
        json={
            "query": "",
            "session_id": "api_test_003"
        }
    )

    assert response.status_code == 422
