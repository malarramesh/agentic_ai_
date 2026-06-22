from __future__ import annotations

import requests

from app.config import get_settings
from app.core.tool_registry import ToolResult


def health_check(dry_run: bool = True) -> ToolResult:
    settings = get_settings()
    if dry_run:
        return ToolResult(True, f"Would check {settings.api_base_url}, {settings.dashboard_url}, and Triton.")

    targets = {
        "api": settings.api_base_url,
        "dashboard": settings.dashboard_url,
        "triton": settings.triton_url,
    }
    results = {}
    ok = True

    for name, url in targets.items():
        try:
            response = requests.get(url, timeout=10)
            results[name] = response.status_code
            if response.status_code >= 500:
                ok = False
        except Exception as exc:
            results[name] = str(exc)
            ok = False

    message = "Health checks passed." if ok else "One or more health checks failed."
    return ToolResult(ok, message, results)
