from __future__ import annotations

import os

from app.config import get_settings
from app.core.tool_registry import ToolResult
from app.tools.command import run_command


def prepare_models(dry_run: bool = True) -> ToolResult:
    settings = get_settings()
    script = os.path.join(settings.target_dir, "convert_models.sh")

    if dry_run:
        return ToolResult(True, f"Would prepare model assets under {settings.target_dir}.")

    if os.path.exists(script):
        return run_command(["bash", script], cwd=settings.target_dir, timeout=3600)

    models_dir = os.path.join(settings.target_dir, "triton_server", "models_tensorrt")
    if os.path.isdir(models_dir):
        return ToolResult(True, f"Model directory exists: {models_dir}")

    return ToolResult(False, "No model conversion script or prepared model directory found.")
