import pytest
from deepeval import assert_test
from fastapi.testclient import TestClient

from app.main import app
from test_automation.utils.adapters.api_adapter import ApiAdapter
from test_automation.utils.clients.api_client import ChatApiClient
from test_automation.utils.evaluators.golden_cases import (
    build_test_case,
    build_tool_correctness_metric,
    golden_id,
    load_goldens,
)


pytestmark = [pytest.mark.llm, pytest.mark.api]


@pytest.fixture
def api_adapter():
    with TestClient(app) as client:
        yield ApiAdapter(ChatApiClient(client=client))


def test_api_mba_fee_golden(api_adapter):
    golden = next(
        item
        for item in load_goldens(
            "test_automation/data/whitebox/tool_selection_goldens.json"
        )
        if golden_id(item) == "mba_fee"
    )
    result = api_adapter.execute(
        query=golden.input,
        session_id=f"golden_api_{golden_id(golden)}",
    )

    assert result.success, result.error or "API execution failed."
    assert_test(
        test_case=build_test_case(golden, result),
        metrics=[build_tool_correctness_metric(golden)],
        run_async=False,
    )
