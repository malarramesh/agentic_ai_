from __future__ import annotations

import os
from dataclasses import dataclass

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover
    def load_dotenv() -> None:
        return None


load_dotenv()


@dataclass(frozen=True)
class Settings:
    git_repo_url: str = os.getenv("GIT_REPO_URL", "")
    git_branch: str = os.getenv("GIT_BRANCH", "main")
    target_dir: str = os.path.expanduser(
        os.getenv("TARGET_DIR", "/home/azureuser/New-Deployment-Architecture")
    )
    server_user: str = os.getenv("SERVER_USER", "azureuser")
    api_base_url: str = os.getenv("API_BASE_URL", "http://localhost:3300")
    dashboard_url: str = os.getenv("DASHBOARD_URL", "http://localhost:80")
    triton_url: str = os.getenv("TRITON_URL", "http://localhost:18000/v2/health/ready")
    git_token: str = os.getenv("GIT_TOKEN", "")


def get_settings() -> Settings:
    return Settings()
