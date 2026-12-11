"""Small HTTP client for the chatbot's public API."""

from __future__ import annotations

import os
from typing import Any

import httpx


class ApiClientError(RuntimeError):
    """Raised when the chatbot API cannot return a usable response."""

    def __init__(self, message: str, *, status_code: int | None = None, payload: Any = None):
        super().__init__(message)
        self.status_code = status_code
        self.payload = payload


class ChatApiClient:
    """Client that supports both a live server and an injected test client."""

    def __init__(
        self,
        *,
        base_url: str | None = None,
        timeout: float = 30.0,
        client: Any | None = None,
    ) -> None:
        self._owns_client = client is None
        self.client = client or httpx.Client(
            base_url=base_url or os.getenv("CHATBOT_API_BASE_URL", "http://127.0.0.1:8000"),
            timeout=timeout,
        )

    def chat(self, *, query: str, session_id: str) -> tuple[int, Any]:
        response = self.client.post(
            "/api/chat",
            json={"query": query, "session_id": session_id},
        )

        try:
            payload = response.json()
        except ValueError as exc:
            raise ApiClientError(
                "Chat API returned a non-JSON response.",
                status_code=response.status_code,
            ) from exc

        if response.status_code >= 400:
            detail = payload.get("detail", payload) if isinstance(payload, dict) else payload
            raise ApiClientError(
                f"Chat API returned HTTP {response.status_code}.",
                status_code=response.status_code,
                payload=detail,
            )

        return response.status_code, payload

    def close(self) -> None:
        if self._owns_client and hasattr(self.client, "close"):
            self.client.close()

    def __enter__(self) -> "ChatApiClient":
        return self

    def __exit__(self, *_: object) -> None:
        self.close()
