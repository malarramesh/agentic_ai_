from __future__ import annotations

import os

from app.config import get_settings
from app.core.tool_registry import ToolResult
from app.tools.command import run_command


def _repo_url_with_token(url: str, token: str) -> str:
    if not token:
        return url
    if url.startswith("https://"):
        return url.replace("https://", f"https://{token}@", 1)
    if url.startswith("http://"):
        return url.replace("http://", f"http://{token}@", 1)
    return url


def prepare_repo(dry_run: bool = True) -> ToolResult:
    settings = get_settings()
    if not settings.git_repo_url:
        return ToolResult(False, "GIT_REPO_URL is not configured.")

    git_dir = os.path.join(settings.target_dir, ".git")
    if dry_run:
        action = "pull latest" if os.path.isdir(git_dir) else "clone repository"
        return ToolResult(True, f"Would {action} into {settings.target_dir}.")

    if os.path.isdir(git_dir):
        return run_command(["git", "pull", "origin", settings.git_branch], cwd=settings.target_dir)

    parent = os.path.dirname(settings.target_dir)
    if parent:
        os.makedirs(parent, exist_ok=True)

    url = _repo_url_with_token(settings.git_repo_url, settings.git_token)
    return run_command(
        ["git", "clone", "--branch", settings.git_branch, "--depth", "1", url, settings.target_dir],
        timeout=900,
    )
