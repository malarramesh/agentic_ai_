from __future__ import annotations

from app.config import get_settings
from app.core.tool_registry import ToolResult
from app.tools.command import run_command


CORE_SERVICES = [
    "mysql_db",
    "multi-tenant-server",
    "sql_api",
    "triton_server",
    "ffserver",
    "multi-tenant-pythonServer",
    "multi-tenant-ui",
]


def deploy_containers(dry_run: bool = True) -> ToolResult:
    settings = get_settings()
    if dry_run:
        return ToolResult(True, "Would run docker compose up for core services, then deepstream_pipeline.")

    first = run_command(["docker", "compose", "up", "-d"] + CORE_SERVICES, cwd=settings.target_dir, timeout=900)
    if not first.ok:
        return first

    second = run_command(["docker", "compose", "up", "-d", "deepstream_pipeline"], cwd=settings.target_dir, timeout=300)
    if not second.ok:
        return second

    return ToolResult(True, "Containers deployed in expected order.")


def restart_containers(dry_run: bool = True) -> ToolResult:
    settings = get_settings()
    if dry_run:
        return ToolResult(True, "Would restart all docker compose services.")

    down = run_command(["docker", "compose", "down"], cwd=settings.target_dir, timeout=300)
    if not down.ok:
        return down
    return deploy_containers(dry_run=False)


def container_status(dry_run: bool = True) -> ToolResult:
    return run_command(["docker", "ps", "--format", "table {{.Names}}\t{{.Status}}"], timeout=60)
