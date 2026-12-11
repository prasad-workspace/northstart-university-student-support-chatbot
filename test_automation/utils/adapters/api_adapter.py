"""Black-box adapter for the chatbot HTTP API."""

from time import perf_counter

from test_automation.utils.adapters.base import EvaluationAdapter
from test_automation.utils.clients.api_client import ApiClientError, ChatApiClient
from test_automation.utils.models.execution_result import ExecutionResult


class ApiAdapter(EvaluationAdapter):
    """Execute chatbot turns through ``POST /api/chat``."""

    def __init__(self, client: ChatApiClient) -> None:
        self.client = client

    def execute(self, query: str, session_id: str) -> ExecutionResult:
        started = perf_counter()

        try:
            status_code, payload = self.client.chat(
                query=query,
                session_id=session_id,
            )
            return ExecutionResult.from_payload(
                query=query,
                session_id=session_id,
                payload=payload,
                status_code=status_code,
                duration_ms=round((perf_counter() - started) * 1000, 2),
            )
        except ApiClientError as exc:
            return ExecutionResult.from_payload(
                query=query,
                session_id=session_id,
                payload=exc.payload,
                status_code=exc.status_code,
                duration_ms=round((perf_counter() - started) * 1000, 2),
            )
        except Exception as exc:  # Adapter boundary must normalize transport failures.
            return ExecutionResult(
                query=query,
                session_id=session_id,
                success=False,
                duration_ms=round((perf_counter() - started) * 1000, 2),
                error=str(exc),
            )
