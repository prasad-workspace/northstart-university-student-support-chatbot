"""Common result model returned by evaluation adapters."""

from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class ExecutionResult:
    """Normalized result for either API or white-box agent execution."""

    query: str
    session_id: str
    success: bool
    response: str | None = None
    trace: dict[str, Any] = field(default_factory=dict)
    duration_ms: float | None = None
    status_code: int | None = None
    error: str | None = None
    raw: Any = None

    @property
    def tool_calls(self) -> list[dict[str, Any]]:
        """Return normalized tool-call entries from the execution trace."""

        calls = self.trace.get("tool_calls", [])
        return calls if isinstance(calls, list) else []

    @classmethod
    def from_payload(
        cls,
        *,
        query: str,
        session_id: str,
        payload: Any,
        status_code: int | None = None,
        duration_ms: float | None = None,
    ) -> "ExecutionResult":
        """Create a result from the application's normal response shape."""

        data = payload
        if isinstance(payload, dict) and isinstance(payload.get("detail"), dict):
            data = payload["detail"]

        if not isinstance(data, dict):
            return cls(
                query=query,
                session_id=session_id,
                success=False,
                status_code=status_code,
                duration_ms=duration_ms,
                error="Application returned an invalid response payload.",
                raw=payload,
            )

        return cls(
            query=query,
            session_id=str(data.get("session_id", session_id)),
            success=bool(data.get("success", False)),
            response=data.get("response"),
            trace=data.get("trace") or {},
            duration_ms=duration_ms,
            status_code=status_code,
            error=(data.get("trace") or {}).get("error")
            if isinstance(data.get("trace"), dict)
            else None,
            raw=payload,
        )
