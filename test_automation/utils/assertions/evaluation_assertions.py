"""Deterministic assertions for agent responses and execution traces."""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from typing import Any

from test_automation.utils.models.execution_result import ExecutionResult


TOOL_NAME_ALIASES = {
    "get_fee_structure": "get_fee_structure_tool",
    "get_admission_deadline": "get_admission_deadline_tool",
    "get_admission_requirements": "get_admission_requirements_tool",
    "check_application_status": "check_application_status_tool",
}


def normalize_tool_name(name: str) -> str:
    return TOOL_NAME_ALIASES.get(name, name)


def assert_execution_succeeded(result: ExecutionResult) -> None:
    assert result.success, result.error or "Application execution failed."
    assert result.response, "Application returned an empty response."


def assert_tool_sequence(
    result: ExecutionResult,
    expected_tools: Iterable[str],
    *,
    exact: bool = True,
) -> None:
    actual = [normalize_tool_name(call.get("tool_name", "")) for call in result.tool_calls]
    expected = [normalize_tool_name(name) for name in expected_tools]

    if exact:
        assert actual == expected, f"Expected tool sequence {expected}, got {actual}."
    else:
        missing = [name for name in expected if name not in actual]
        assert not missing, f"Expected tools not called: {missing}; actual: {actual}."


def assert_no_unexpected_tools(
    result: ExecutionResult,
    allowed_tools: Iterable[str],
) -> None:
    allowed = {normalize_tool_name(name) for name in allowed_tools}
    actual = [normalize_tool_name(call.get("tool_name", "")) for call in result.tool_calls]
    unexpected = [name for name in actual if name not in allowed]
    assert not unexpected, f"Unexpected tools called: {unexpected}."


def assert_max_tool_calls(result: ExecutionResult, maximum: int) -> None:
    actual_count = len(result.tool_calls)
    assert actual_count <= maximum, (
        f"Expected at most {maximum} tool calls, got {actual_count}."
    )


def assert_no_repeated_tools(result: ExecutionResult) -> None:
    names = [normalize_tool_name(call.get("tool_name", "")) for call in result.tool_calls]
    repeated = sorted({name for name in names if names.count(name) > 1})
    assert not repeated, f"Repeated tools called without an allowed retry: {repeated}."


def assert_response_contains_any(
    result: ExecutionResult,
    expected_phrases: Iterable[str],
) -> None:
    response = (result.response or "").lower()
    phrases = tuple(expected_phrases)
    assert any(phrase.lower() in response for phrase in phrases), (
        f"Expected response to contain one of {phrases!r}, got {result.response!r}."
    )


def assert_tool_arguments(
    result: ExecutionResult,
    tool_name: str,
    expected_arguments: dict[str, Any],
) -> None:
    expected_name = normalize_tool_name(tool_name)
    matching_calls = [
        call
        for call in result.tool_calls
        if normalize_tool_name(call.get("tool_name", "")) == expected_name
    ]
    assert matching_calls, f"Tool was not called: {expected_name}."

    actual_arguments = matching_calls[0].get("arguments", {})
    assert actual_arguments == expected_arguments, (
        f"Expected arguments {expected_arguments}, got {actual_arguments}."
    )


def assert_expected_tool_calls_by_turn(
    results: Sequence[ExecutionResult],
    turns: Sequence[Any],
) -> None:
    """Compare each result's tool calls with its turn-level expectations."""

    assert len(results) == len(turns), (
        f"Expected {len(turns)} results, got {len(results)}."
    )

    for turn_index, (result, turn) in enumerate(zip(results, turns, strict=True)):
        metadata = getattr(turn, "metadata", None) or {}
        assert isinstance(metadata, dict), (
            f"Turn {turn_index} metadata must be an object."
        )
        assert "expected_tool_calls" in metadata, (
            f"Turn {turn_index} is missing expected_tool_calls."
        )

        expected_calls = metadata["expected_tool_calls"]
        assert isinstance(expected_calls, list), (
            f"Turn {turn_index} expected_tool_calls must be a list."
        )

        expected = [
            {
                "name": normalize_tool_name(call["name"]),
                "arguments": call.get("arguments", {}),
            }
            for call in expected_calls
        ]
        actual = [
            {
                "name": normalize_tool_name(call.get("tool_name", "")),
                "arguments": call.get("arguments", {}),
            }
            for call in result.tool_calls
        ]

        assert actual == expected, (
            f"Turn {turn_index}: expected tool calls {expected}, got {actual}."
        )
