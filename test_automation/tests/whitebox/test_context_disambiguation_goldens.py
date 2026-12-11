from pathlib import Path

import pytest
from deepeval import assert_test
from deepeval.metrics import ConversationalGEval, TurnRelevancyMetric
from deepeval.test_case import MultiTurnParams

from test_automation.utils.adapters.langchain_adapter import LangChainAdapter
from test_automation.utils.assertions.evaluation_assertions import (
    assert_tool_sequence,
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
    / "context_disambiguation_goldens.json"
)


@pytest.mark.parametrize("golden", GOLDENS, ids=golden_id)
def test_ambiguous_follow_up_requests_course_clarification(golden):
    adapter = LangChainAdapter()
    session_id = f"disambiguation_{golden_id(golden)}"
    results = []

    for turn in golden.turns or []:
        if turn.role == "user":
            results.append(adapter.execute(turn.content, session_id))

    assert all(result.success for result in results), [
        result.error for result in results if not result.success
    ]

    # The application trace is cumulative for a session. Verify that the final
    # ambiguous follow-up added no new tool call after the prior turn.
    previous_tool_count = len(results[-2].tool_calls) if len(results) > 1 else 0
    final_turn_result = results[-1]
    assert_tool_sequence(
        final_turn_result,
        [
            call["tool_name"]
            for call in final_turn_result.tool_calls[:previous_tool_count]
        ],
        exact=True,
    )
    assert len(final_turn_result.tool_calls) == previous_tool_count

    test_case = build_conversational_test_case(golden, results)
    assert test_case.expected_outcome == golden.expected_outcome

    assert_test(
        test_case=test_case,
        metrics=[
            ConversationalGEval(
                name="Context disambiguation correctness",
                evaluation_params=[
                    MultiTurnParams.SCENARIO,
                    MultiTurnParams.CONTENT,
                    MultiTurnParams.EXPECTED_OUTCOME,
                ],
                criteria=(
                    "Evaluate whether the assistant used the conversation context "
                    "correctly and handled the ambiguous follow-up according to the "
                    "expected outcome. The assistant must not silently choose one "
                    "of the two courses when the user asks about 'its' fee."
                ),
                evaluation_steps=[
                    "Review the earlier turns to identify both courses in context.",
                    "Verify that the final assistant response recognizes the ambiguity.",
                    "Verify that it asks whether the user means MBA or MCA, or an "
                    "equivalent clarification.",
                    "Give a low score if it silently selects one course or gives the "
                    "fee for only one course without clarification.",
                ],
                threshold=0.8,
                model=GroqJudge(),
                async_mode=False,
            ),
            TurnRelevancyMetric(
                threshold=0.8,
                include_reason=True,
                model=GroqJudge(),
                async_mode=False,
            ),
        ],
        run_async=False,
    )
