from pathlib import Path

import pytest
from deepeval import assert_test
from deepeval.metrics import ConversationCompletenessMetric, TurnRelevancyMetric

from test_automation.utils.adapters.langchain_adapter import LangChainAdapter
from test_automation.utils.assertions.evaluation_assertions import (
    assert_expected_tool_calls_by_turn,
)
from test_automation.utils.evaluators.golden_cases import (
    build_conversational_test_case,
    golden_id,
    load_conversational_goldens,
)
from test_automation.utils.models.groq_judge import GroqJudge


pytestmark = [pytest.mark.llm, pytest.mark.whitebox]

GOLDENS = load_conversational_goldens(
    Path(__file__).resolve().parents[2]
    / "data"
    / "whitebox"
    / "context_goldens.json"
)


@pytest.mark.parametrize("golden", GOLDENS, ids=golden_id)
def test_context_memory_golden(golden):
    adapter = LangChainAdapter()
    session_id = f"context_{golden_id(golden)}"
    user_turns = [turn for turn in (golden.turns or []) if turn.role == "user"]

    results = [
        adapter.execute(turn.content, session_id)
        for turn in user_turns
    ]

    assert all(result.success for result in results), [
        result.error for result in results if not result.success
    ]

    assert_expected_tool_calls_by_turn(results, user_turns)

    assert_test(
        test_case=build_conversational_test_case(golden, results),
        metrics=[
            ConversationCompletenessMetric(
                threshold=0.8,
                include_reason=True,
                model=GroqJudge(),
            ),
            TurnRelevancyMetric(
                threshold=0.8,
                include_reason=True,
                model=GroqJudge(),
            ),
        ],
        run_async=False,
    )
