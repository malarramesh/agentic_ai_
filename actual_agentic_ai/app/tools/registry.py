from __future__ import annotations

from app.core.tool_registry import ToolRegistry
from app.tools.docker_tools import container_status, deploy_containers, restart_containers
from app.tools.environment_tools import install_missing_dependencies, validate_environment
from app.tools.git_tools import prepare_repo
from app.tools.health_tools import health_check
from app.tools.model_tools import prepare_models


def build_registry() -> ToolRegistry:
    registry = ToolRegistry()
    registry.register("environment.validate", validate_environment)
    registry.register("environment.install_missing", install_missing_dependencies)
    registry.register("git.prepare_repo", prepare_repo)
    registry.register("models.prepare", prepare_models)
    registry.register("docker.deploy", deploy_containers)
    registry.register("docker.restart", restart_containers)
    registry.register("docker.status", container_status)
    registry.register("health.check", health_check)
    return registry
