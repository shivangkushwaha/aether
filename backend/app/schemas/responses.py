from datetime import datetime, timezone
from typing import Any

from fastapi import Request


def get_meta(request: Request | None = None) -> dict:
    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "request_id": getattr(request.state, "request_id", None)
        if request else None,
    }


def success_response(
    data: Any = None,
    message: str = "Request successful",
    request: Request | None = None,
    status_code: int = 200,
) -> dict:
    return {
        "success": True,
        "message": message,
        "data": data,
        "meta": get_meta(request),
    }


def error_response(
    message: str,
    code: str,
    details: Any = None,
    request: Request | None = None,
) -> dict:
    return {
        "success": False,
        "message": message,
        "error": {
            "code": code,
            "details": details,
        },
        "meta": get_meta(request),
    }