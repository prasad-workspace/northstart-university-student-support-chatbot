from pathlib import Path

import pytest
from deepeval import assert_test

from test_automation.utils.adapters.langchain_adapter import LangChainAdapter
from test_automation.utils.evaluators.golden_cases import (
    build_test_case,
    build_tool_correctness_metric,
    golden_id,
    load_goldens,
)


pytestmark = [pytest.mark.llm, pytest.mark.whitebox]

GOLDENS = load_goldens(
    Path(__file__).resolve().parents[2]
    / "data"
    / "whitebox"
    / "multi_tool_goldens.json"
)


@pytest.mark.parametrize("golden", GOLDENS, ids=golden_id)
def test_multi_tool_orchestration_golden(golden):
    result = LangChainAdapter().execute(
        query=golden.input,
        session_id=f"golden_{golden_id(golden)}",
    )

    assert result.success, result.error or "Agent execution failed."

    assert_test(
        test_case=build_test_case(golden, result),
        metrics=[build_tool_correctness_metric(golden)],
        run_async=False,
    )
