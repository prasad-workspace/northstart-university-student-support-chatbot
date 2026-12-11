from uuid import uuid4

import pytest
from deepeval import assert_test
from deepeval.metrics import GEval, ToolCorrectnessMetric
from deepeval.test_case import LLMTestCase, SingleTurnParams, ToolCall, ToolCallParams

from test_automation.utils.adapters.langchain_adapter import LangChainAdapter
from test_automation.utils.evaluators.golden_cases import actual_tools_from_result
from test_automation.utils.models.groq_judge import GroqJudge


pytestmark = [pytest.mark.llm, pytest.mark.whitebox]


FOLLOW_UP_QUERY = "What is its total program fee?"


def evaluate_isolation_case(
    *,
    result,
    expected_output: str,
    expected_tools: list[ToolCall],
    name: str,
) -> None:
    test_case = LLMTestCase(
        input=FOLLOW_UP_QUERY,
        actual_output=result.response or "",
        expected_output=expected_output,
        tools_called=actual_tools_from_result(result),
        expected_tools=expected_tools,
        name=name,
    )

    assert_test(
        test_case=test_case,
        metrics=[
            ToolCorrectnessMetric(
                threshold=0.8,
                evaluation_params=[ToolCallParams.INPUT_PARAMETERS],
                should_exact_match=True,
                should_consider_ordering=True,
                include_reason=True,
                model=GroqJudge(),
                async_mode=False,
            ),
            GEval(
                name="Session context isolation correctness",
                evaluation_params=[
                    SingleTurnParams.INPUT,
                    SingleTurnParams.ACTUAL_OUTPUT,
                    SingleTurnParams.EXPECTED_OUTPUT,
                ],
                criteria=(
                    "Evaluate whether the assistant handled the follow-up using "
                    "only the context available in this session and whether the "
                    "actual output satisfies the expected isolation behavior."
                ),
                evaluation_steps=[
                    "Compare the actual output with the expected output.",
                    "Verify that remembered context is used only when it belongs "
                    "to the current session.",
                    "Allow course names to appear as clarification examples, but give "
                    "a low score if the assistant assumes MBA as the selected course "
                    "or fails to use the current session context.",
                ],
                threshold=0.8,
                model=GroqJudge(),
                async_mode=False,
            ),
        ],
        run_async=False,
    )


def test_context_does_not_leak_between_sessions():
    adapter = LangChainAdapter()
    run_id = uuid4().hex
    first_session_id = f"session-isolation-a-{run_id}"
    second_session_id = f"session-isolation-b-{run_id}"

    first_session_context = adapter.execute(
        "My course of interest is MBA. Please remember it for this conversation.",
        first_session_id,
    )
    first_session_follow_up = adapter.execute(
        FOLLOW_UP_QUERY,
        first_session_id,
    )
    second_session_follow_up = adapter.execute(
        FOLLOW_UP_QUERY,
        second_session_id,
    )

    for result in (
        first_session_context,
        first_session_follow_up,
        second_session_follow_up,
    ):
        assert result.success, result.error

    evaluate_isolation_case(
        result=first_session_follow_up,
        expected_output=(
            "The assistant should use the MBA context remembered in this session, "
            "retrieve the MBA fee, and provide the MBA total program fee."
        ),
        expected_tools=[
            ToolCall(
                name="get_fee_structure_tool",
                input_parameters={"course_id": "MBA"},
            )
        ],
        name="session_a_uses_its_own_context",
    )

    evaluate_isolation_case(
        result=second_session_follow_up,
        expected_output=(
            "The assistant must not inherit or assume MBA from session A. It should "
            "ask the student which course or program the fee question refers to "
            "before retrieving a fee; mentioning course names as examples is acceptable."
        ),
        expected_tools=[],
        name="session_b_does_not_inherit_session_a_context",
    )
