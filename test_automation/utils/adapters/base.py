"""Adapter contracts used by evaluation tests."""

from abc import ABC, abstractmethod

from test_automation.utils.models.execution_result import ExecutionResult


class EvaluationAdapter(ABC):
    """Execute the application through one evaluation boundary."""

    @abstractmethod
    def execute(self, query: str, session_id: str) -> ExecutionResult:
        """Execute one turn and return a normalized result."""
