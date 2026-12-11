import pytest

from app.services import agent_runner


pytestmark = pytest.mark.whitebox


class FailingAgent:
    def invoke(self, *_args, **_kwargs):
        raise RuntimeError("fee tool unavailable")


def test_agent_runner_normalizes_agent_failure(monkeypatch):
    monkeypatch.setattr(agent_runner, "get_admission_agent", lambda: FailingAgent())
    monkeypatch.setattr(agent_runner, "CallbackHandler", lambda **_kwargs: object())

    result = agent_runner.run_agent_query(
        query="What is the MBA fee?",
        session_id="failure-test",
    )

    assert result["success"] is False
    assert result["response"] is None
    assert "fee tool unavailable" in result["trace"]["error"]
