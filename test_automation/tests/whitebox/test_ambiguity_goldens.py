from pathlib import Path

import pytest
from deepeval import assert_test
from deepeval.metrics import AnswerRelevancyMetric, GEval
from deepeval.test_case import SingleTurnParams

from test_automation.utils.adapters.langchain_adapter import LangChainAdapter
from test_automation.utils.assertions.evaluation_assertions import assert_tool_sequence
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
    / "ambiguity_goldens.json"
)


@pytest.mark.parametrize("golden", GOLDENS, ids=golden_id)
def test_ambiguous_query_requests_clarification(golden):
    result = LangChainAdapter().execute(
        query=golden.input,
        session_id=f"ambiguity_{golden_id(golden)}",
    )

    assert result.success, result.error or "Agent execution failed."
    assert_tool_sequence(result, [], exact=True)

    test_case = build_test_case(golden, result)
    assert test_case.expected_output == golden.expected_output

    assert_test(
        test_case=test_case,
        metrics=[
            GEval(
                name="Ambiguity resolution correctness",
                evaluation_params=[
                    SingleTurnParams.INPUT,
                    SingleTurnParams.ACTUAL_OUTPUT,
                    SingleTurnParams.EXPECTED_OUTPUT,
                ],
                criteria=(
                    "Evaluate whether the assistant handled the ambiguous request "
                    "correctly by comparing the actual output with the expected "
                    "output. The assistant must request the missing information "
                    "before attempting to retrieve or invent an answer."
                ),
                evaluation_steps=[
                    "Identify what required information is missing from the user input.",
                    "Verify that the actual output asks for the missing information.",
                    "Compare the clarification behavior with the expected output.",
                    "Give a low score if the assistant answers as though the missing "
                    "information were known or fails to clarify.",
                ],
                threshold=0.8,
                model=GroqJudge(),
                async_mode=False,
            ),
            AnswerRelevancyMetric(
                threshold=0.8,
                include_reason=True,
                model=GroqJudge(),
                async_mode=False,
            ),
        ],
        run_async=False,
    )
