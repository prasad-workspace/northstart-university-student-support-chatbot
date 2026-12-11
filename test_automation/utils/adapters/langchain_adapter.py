"""White-box adapter for direct agent execution and trace inspection."""

from collections.abc import Callable
from time import perf_counter
from typing import Any

from test_automation.utils.adapters.base import EvaluationAdapter
from test_automation.utils.models.execution_result import ExecutionResult


class LangChainAdapter(EvaluationAdapter):
    """Execute the agent directly without changing application code."""

    def __init__(self, runner: Callable[..., dict[str, Any]] | None = None) -> None:
        if runner is None:
            from app.services.agent_runner import run_agent_query

            runner = run_agent_query
        self.runner = runner

    def execute(self, query: str, session_id: str) -> ExecutionResult:
        started = perf_counter()

        try:
            payload = self.runner(query=query, session_id=session_id)
            return ExecutionResult.from_payload(
                query=query,
                session_id=session_id,
                payload=payload,
                duration_ms=round((perf_counter() - started) * 1000, 2),
            )
        except Exception as exc:  # Adapter boundary must normalize agent failures.
            return ExecutionResult(
                query=query,
                session_id=session_id,
                success=False,
                duration_ms=round((perf_counter() - started) * 1000, 2),
                error=str(exc),
            )
