from __future__ import annotations

import subprocess
from typing import List

from app.core.tool_registry import ToolResult


def run_command(cmd: List[str], cwd: str | None = None, timeout: int = 300) -> ToolResult:
    try:
        result = subprocess.run(
            cmd,
            cwd=cwd,
            timeout=timeout,
            capture_output=True,
            text=True,
            check=False,
        )
    except Exception as exc:
        return ToolResult(False, str(exc), {"cmd": cmd})

    output = (result.stdout or result.stderr or "").strip()
    return ToolResult(
        ok=result.returncode == 0,
        message=output[-1000:] if output else f"Command exited with {result.returncode}",
        data={"cmd": cmd, "returncode": result.returncode},
    )
