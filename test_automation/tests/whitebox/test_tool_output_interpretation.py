from pathlib import Path

import pytest
from deepeval import assert_test
from deepeval.metrics import FaithfulnessMetric, GEval
from deepeval.test_case import SingleTurnParams

from test_automation.utils.adapters.langchain_adapter import LangChainAdapter
from test_automation.utils.evaluators.golden_cases import (
    build_test_case,
    golden_id,
    load_goldens,
)
from test_automation.utils.models.groq_judge import GroqJudge


pytestmark = [pytest.mark.llm, pytest.mark.whitebox]

GOLDENS = load_goldens(
    Path(__file__).resolve().parents[2]
    / "data"
    / "whitebox"
    / "tool_selection_goldens.json"
)

INTERPRETATION_GOLDENS = [
    golden
    for golden in GOLDENS
    if golden_id(golden) in {"mba_fee", "application_status"}
]


@pytest.mark.parametrize("golden", INTERPRETATION_GOLDENS, ids=golden_id)
def test_response_interprets_tool_result(golden):
    result = LangChainAdapter().execute(
        query=golden.input,
        session_id=f"interpretation_{golden_id(golden)}",
    )

    assert result.success, result.error or "Agent execution failed."
    assert result.tool_calls
    assert all(call.get("result") is not None for call in result.tool_calls)

    assert_test(
        test_case=build_test_case(golden, result),
        metrics=[
            GEval(
                name="Tool-output interpretation correctness",
                evaluation_params=[
                    SingleTurnParams.INPUT,
                    SingleTurnParams.ACTUAL_OUTPUT,
                    SingleTurnParams.EXPECTED_OUTPUT,
                ],
                criteria=(
                    "Evaluate whether the assistant interpreted the tool result "
                    "correctly and whether the actual output satisfies the expected "
                    "answer. The response should communicate the relevant result "
                    "without changing its meaning or inventing unsupported details."
                ),
                evaluation_steps=[
                    "Compare the actual output with the expected output.",
                    "Check that the response communicates the relevant value or status "
                    "returned by the tool.",
                    "Penalize contradictions, omissions of the requested result, or "
                    "unsupported claims.",
                ],
                threshold=0.8,
                model=GroqJudge(),
                async_mode=False,
            ),
            FaithfulnessMetric(
                threshold=0.8,
                include_reason=True,
                model=GroqJudge(),
                async_mode=False,
            ),
        ],
        run_async=False,
    )
