"""Small DeepEval-native helpers for executing Golden datasets."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from deepeval.dataset import ConversationalGolden, EvaluationDataset, Golden
from deepeval.metrics import ToolCorrectnessMetric
from deepeval.test_case import ConversationalTestCase, LLMTestCase, ToolCall, Turn
from deepeval.test_case import ToolCallParams

from test_automation.utils.models.execution_result import ExecutionResult
from test_automation.utils.models.groq_judge import GroqJudge


def load_goldens(path: str | Path) -> list[Golden]:
    """Load DeepEval Goldens from a local JSON file."""

    dataset = EvaluationDataset()
    dataset.add_goldens_from_json_file(file_path=str(path))
    return list(dataset.goldens)


def load_conversational_goldens(path: str | Path) -> list[ConversationalGolden]:
    """Load DeepEval ConversationalGoldens from a local JSON file."""

    dataset = EvaluationDataset()
    dataset.add_goldens_from_json_file(file_path=str(path))
    return list(dataset.goldens)


def golden_metadata(golden: Golden | ConversationalGolden) -> dict[str, Any]:
    metadata = getattr(golden, "additional_metadata", None)
    return metadata if isinstance(metadata, dict) else {}


def golden_id(golden: Golden | ConversationalGolden) -> str:
    fallback = getattr(golden, "input", None) or getattr(golden, "scenario", "golden")
    return str(
        getattr(golden, "name", None)
        or getattr(golden, "id", None)
        or golden_metadata(golden).get("id")
        or fallback[:40]
    )


def expected_tools_from_golden(golden: Golden) -> list[ToolCall]:
    expected_tools = getattr(golden, "expected_tools", None) or []
    return [
        tool
        if isinstance(tool, ToolCall)
        else ToolCall(
            name=tool["name"],
            input_parameters=tool.get("input_parameters", {}),
        )
        for tool in expected_tools
    ]


def actual_tools_from_result(result: ExecutionResult) -> list[ToolCall]:
    return [
        ToolCall(
            name=call.get("tool_name", ""),
            input_parameters=call.get("arguments", {}),
            output=call.get("result"),
        )
        for call in result.tool_calls
    ]


def build_test_case(golden: Golden, result: ExecutionResult) -> LLMTestCase:
    """Convert a Golden plus live application output into an LLMTestCase."""

    metadata = golden_metadata(golden)
    retrieval_context = [
        str(call["result"])
        for call in result.tool_calls
        if call.get("result") is not None
    ]

    return LLMTestCase(
        input=golden.input,
        actual_output=result.response or "",
        expected_output=getattr(golden, "expected_output", None),
        retrieval_context=retrieval_context or None,
        tools_called=actual_tools_from_result(result),
        expected_tools=expected_tools_from_golden(golden),
        name=golden_id(golden),
        tags=[metadata["category"]] if metadata.get("category") else None,
    )


def build_conversational_test_case(
    golden: ConversationalGolden,
    results: list[ExecutionResult],
) -> ConversationalTestCase:
    """Build a conversational test case from user turns and live results."""

    user_turns = [turn for turn in (golden.turns or []) if turn.role == "user"]
    if len(user_turns) != len(results):
        raise ValueError("A result is required for every conversational user turn.")

    turns: list[Turn] = []
    for user_turn, result in zip(user_turns, results, strict=True):
        turns.append(Turn(role="user", content=user_turn.content))
        turns.append(
            Turn(
                role="assistant",
                content=result.response or "",
                tools_called=actual_tools_from_result(result),
                retrieval_context=[
                    str(call["result"])
                    for call in result.tool_calls
                    if call.get("result") is not None
                ]
                or None,
            )
        )

    metadata = golden_metadata(golden)
    return ConversationalTestCase(
        scenario=golden.scenario,
        expected_outcome=golden.expected_outcome,
        context=golden.context,
        turns=turns,
        name=golden_id(golden),
        tags=[metadata["category"]] if metadata.get("category") else None,
    )


def build_tool_correctness_metric(golden: Golden) -> ToolCorrectnessMetric:
    """Build the shared strict tool metric configured by Golden metadata."""

    metadata = golden_metadata(golden)
    return ToolCorrectnessMetric(
        threshold=float(metadata.get("tool_correctness_threshold", 1.0)),
        evaluation_params=[ToolCallParams.INPUT_PARAMETERS],
        should_consider_ordering=metadata.get("should_consider_ordering", True),
        should_exact_match=metadata.get("should_exact_match", True),
        include_reason=True,
        model=GroqJudge(),
    )
