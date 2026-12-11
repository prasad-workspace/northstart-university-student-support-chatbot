from test_automation.utils.evaluators.golden_cases import (
    actual_tools_from_result,
    build_test_case,
    build_conversational_test_case,
    golden_id,
    load_goldens,
    load_conversational_goldens,
)
from test_automation.utils.models.execution_result import ExecutionResult


def test_goldens_load_from_json():
    goldens = load_goldens("test_automation/data/whitebox/tool_selection_goldens.json")

    assert len(goldens) == 6
    assert golden_id(goldens[0]) == "course_search_computer_science"
    assert goldens[0].name == "course_search_computer_science"
    assert goldens[0].expected_tools[0].name == "search_courses"


def test_golden_builds_deepeval_test_case():
    golden = load_goldens("test_automation/data/whitebox/tool_selection_goldens.json")[2]
    result = ExecutionResult(
        query=golden.input,
        session_id="golden-test",
        success=True,
        response="The total MBA program fee is INR 424000.",
        trace={
            "tool_calls": [
                {
                    "tool_name": "get_fee_structure_tool",
                    "arguments": {"course_id": "MBA"},
                    "result": {"total_program_fee": 424000},
                }
            ]
        },
    )

    test_case = build_test_case(golden, result)

    assert test_case.name == "mba_fee"
    assert test_case.actual_output
    assert test_case.tools_called[0].name == "get_fee_structure_tool"
    assert test_case.expected_tools[0].input_parameters == {"course_id": "MBA"}
    assert golden.name == "mba_fee"


def test_actual_tool_conversion_preserves_arguments():
    result = ExecutionResult(
        query="status",
        session_id="test",
        success=True,
        response="Under Review",
        trace={
            "tool_calls": [
                {
                    "tool_name": "check_application_status_tool",
                    "arguments": {"application_id": "APP10245"},
                }
            ]
        },
    )

    tools = actual_tools_from_result(result)

    assert tools[0].name == "check_application_status_tool"
    assert tools[0].input_parameters == {"application_id": "APP10245"}


def test_conversational_golden_builds_conversation_test_case():
    golden = load_conversational_goldens(
        "test_automation/data/whitebox/context_goldens.json"
    )[0]
    results = [
        ExecutionResult(
            query="My course of interest is MBA. Please remember it for this conversation.",
            session_id="context-test",
            success=True,
            response="The MBA is a postgraduate program.",
        ),
        ExecutionResult(
            query="What is its total program fee?",
            session_id="context-test",
            success=True,
            response="The total MBA program fee is INR 424000.",
            trace={
                "tool_calls": [
                    {
                        "tool_name": "get_fee_structure_tool",
                        "arguments": {"course_id": "MBA"},
                        "result": {"total_program_fee": 424000},
                    }
                ]
            },
        ),
    ]

    test_case = build_conversational_test_case(golden, results)

    assert test_case.name == "mba_context_fee"
    assert len(test_case.turns) == 4
    assert test_case.turns[-1].role == "assistant"
    assert golden.turns[0].metadata["expected_tool_calls"] == []
    assert golden.turns[1].metadata["expected_tool_calls"][0]["name"] == (
        "get_fee_structure"
    )
