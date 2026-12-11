"""Fixtures for tests that exercise the running chatbot HTTP service."""

from __future__ import annotations

import json
import logging
import os
from time import perf_counter
from typing import Any

import allure
import httpx
import pytest


LOGGER_NAME = "test_automation.blackbox.http"
logger = logging.getLogger(LOGGER_NAME)


_SENSITIVE_HEADERS = {
    "authorization",
    "proxy-authorization",
    "x-api-key",
    "x-auth-token",
}


def _base_url() -> str:
    return os.getenv("CHATBOT_API_BASE_URL", "http://127.0.0.1:8000").rstrip("/")


def _safe_headers(headers: httpx.Headers) -> dict[str, str]:
    return {
        key: "<redacted>" if key.lower() in _SENSITIVE_HEADERS else value
        for key, value in headers.items()
    }


def _format_body(body: bytes) -> str:
    if not body:
        return "<empty>"

    try:
        decoded = body.decode("utf-8")
    except UnicodeDecodeError:
        return f"<binary body: {len(body)} bytes>"

    try:
        value: Any = json.loads(decoded)
    except json.JSONDecodeError:
        return decoded

    return json.dumps(value, ensure_ascii=False, indent=2, default=str)


def _log_request(request: httpx.Request) -> None:
    request.extensions["blackbox_started_at"] = perf_counter()
    logger.info(
        "========== BLACKBOX HTTP REQUEST ==========\n"
        "Method: %s\n"
        "URL: %s\n"
        "Headers:\n%s\n"
        "Request body:\n%s\n"
        "===========================================",
        request.method,
        request.url,
        json.dumps(_safe_headers(request.headers), indent=2),
        _format_body(request.content),
    )


def _log_response(response: httpx.Response) -> None:
    response.read()
    started_at = response.request.extensions.get("blackbox_started_at")
    elapsed_ms = (
        round((perf_counter() - started_at) * 1000, 2)
        if isinstance(started_at, float)
        else None
    )
    logger.info(
        "========== BLACKBOX HTTP RESPONSE ==========\n"
        "Method: %s\n"
        "URL: %s\n"
        "Status: %s\n"
        "Elapsed: %s ms\n"
        "Headers:\n%s\n"
        "Response body:\n%s\n"
        "============================================",
        response.request.method,
        response.request.url,
        response.status_code,
        elapsed_ms if elapsed_ms is not None else "unknown",
        json.dumps(_safe_headers(response.headers), indent=2),
        _format_body(response.content),
    )


@pytest.fixture(autouse=True)
def attach_blackbox_http_logs(caplog):
    """Attach formatted HTTP request/response logs to each Allure test."""

    caplog.set_level(logging.INFO, logger=LOGGER_NAME)
    yield

    records = [record for record in caplog.records if record.name == LOGGER_NAME]
    if records:
        allure.attach(
            "\n".join(record.getMessage() for record in records),
            name="blackbox-http-logs",
            attachment_type=allure.attachment_type.TEXT,
        )


@pytest.fixture(scope="session")
def blackbox_http_client() -> httpx.Client:
    """Return an HTTP client connected to the configured chatbot service.

    Black-box tests intentionally skip when the service is not running. This
    keeps normal unit and white-box runs independent of a separately started
    application process.
    """

    client = httpx.Client(
        base_url=_base_url(),
        timeout=30.0,
        event_hooks={
            "request": [_log_request],
            "response": [_log_response],
        },
    )
    try:
        response = client.get("/openapi.json")
        response.raise_for_status()
    except (httpx.HTTPError, httpx.RequestError) as exc:
        client.close()
        pytest.skip(
            "Black-box chatbot service is unavailable at "
            f"{_base_url()}: {exc}"
        )

    try:
        yield client
    finally:
        client.close()
