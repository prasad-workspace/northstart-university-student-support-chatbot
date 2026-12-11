from test_automation.utils.adapters.api_adapter import ApiAdapter
from test_automation.utils.adapters.langchain_adapter import LangChainAdapter
from test_automation.utils.assertions.evaluation_assertions import (
    assert_execution_succeeded,
    assert_max_tool_calls,
    assert_tool_arguments,
    assert_tool_sequence,
)
from test_automation.utils.clients.api_client import ChatApiClient
from test_automation.utils.models.execution_result import ExecutionResult


def fee_payload(session_id: str = "session-1") -> dict:
    return {
        "success": True,
        "session_id": session_id,
        "response": "The total MBA program fee is INR 424000.",
        "trace": {
            "tool_calls": [
                {
                    "tool_name": "get_fee_structure_tool",
                    "arguments": {"course_id": "MBA"},
                    "result": {"total_program_fee": 424000},
                }
            ]
        },
    }


class FakeHttpClient:
    def post(self, path, json):
        assert path == "/api/chat"
        assert json["query"] == "What is the MBA fee?"
        return FakeHttpResponse(200, fee_payload(json["session_id"]))


class FakeHttpResponse:
    def __init__(self, status_code, payload):
        self.status_code = status_code
        self._payload = payload

    def json(self):
        return self._payload


def test_api_adapter_normalizes_api_payload():
    adapter = ApiAdapter(ChatApiClient(client=FakeHttpClient()))

    result = adapter.execute("What is the MBA fee?", "session-1")

    assert_execution_succeeded(result)
    assert result.status_code == 200
    assert result.tool_calls[0]["tool_name"] == "get_fee_structure_tool"


def test_langchain_adapter_normalizes_runner_payload():
    adapter = LangChainAdapter(
        runner=lambda query, session_id: fee_payload(session_id)
    )

    result = adapter.execute("What is the MBA fee?", "session-1")

    assert_execution_succeeded(result)
    assert result.session_id == "session-1"


def test_trace_assertions_support_requirement_tool_names():
    result = ExecutionResult.from_payload(
        query="What is the MBA fee?",
        session_id="session-1",
        payload=fee_payload(),
    )

    assert_tool_sequence(result, ["get_fee_structure"], exact=True)
    assert_tool_arguments(result, "get_fee_structure", {"course_id": "MBA"})
    assert_max_tool_calls(result, 1)

