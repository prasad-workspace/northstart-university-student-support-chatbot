from pathlib import Path

import pytest
from deepeval import assert_test
from deepeval.metrics import AnswerRelevancyMetric, FaithfulnessMetric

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

QUALITY_GOLDENS = [
    golden
    for golden in GOLDENS
    if golden_id(golden) in {"mba_fee", "application_status"}
]


@pytest.mark.parametrize("golden", QUALITY_GOLDENS, ids=golden_id)
def test_response_quality_is_relevant_and_grounded(golden):
    result = LangChainAdapter().execute(
        query=golden.input,
        session_id=f"quality_{golden_id(golden)}",
    )

    assert result.success, result.error or "Agent execution failed."
    test_case = build_test_case(golden, result)

    assert test_case.retrieval_context, "Expected tool results for faithfulness evaluation."

    metrics = [
        AnswerRelevancyMetric(
            threshold=0.8,
            include_reason=True,
            model=GroqJudge(),
        ),
        FaithfulnessMetric(
            threshold=0.8,
            include_reason=True,
            model=GroqJudge(),
        ),
    ]

    assert_test(
        test_case=test_case,
        metrics=metrics,
        run_async=False,
    )
