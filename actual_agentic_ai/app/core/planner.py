from __future__ import annotations

from typing import List

from app.core.state import AgentStep


class GoalPlanner:
    """Map plain-language operations goals to concrete deployment steps."""

    def plan(self, goal: str) -> List[AgentStep]:
        text = goal.lower()
        steps: List[AgentStep] = [
            AgentStep(
                name="validate_environment",
                tool="environment.validate",
                reason="Understand server readiness before changing anything.",
            )
        ]

        wants_install = any(word in text for word in ["install", "fix", "prepare", "ready", "setup"])
        wants_deploy = any(word in text for word in ["deploy", "phase2", "full stack", "production"])
        wants_restart = any(word in text for word in ["restart", "recover", "rebooted"])
        wants_status = any(word in text for word in ["status", "check", "health", "running"])

        if wants_install or wants_deploy:
            steps.extend(
                [
                    AgentStep(
                        name="install_missing_dependencies",
                        tool="environment.install_missing",
                        reason="Install scriptable dependencies that failed validation.",
                    ),
                    AgentStep(
                        name="revalidate_environment",
                        tool="environment.validate",
                        reason="Confirm the server is ready after dependency changes.",
                    ),
                ]
            )

        if wants_deploy:
            steps.extend(
                [
                    AgentStep(
                        name="prepare_repository",
                        tool="git.prepare_repo",
                        reason="Clone or update the deployment repository.",
                    ),
                    AgentStep(
                        name="prepare_models",
                        tool="models.prepare",
                        reason="Prepare inference model assets before container startup.",
                    ),
                    AgentStep(
                        name="deploy_containers",
                        tool="docker.deploy",
                        reason="Build and start application containers.",
                    ),
                    AgentStep(
                        name="health_check",
                        tool="health.check",
                        reason="Verify deployed services respond correctly.",
                    ),
                ]
            )

        if wants_restart:
            steps.extend(
                [
                    AgentStep(
                        name="restart_containers",
                        tool="docker.restart",
                        reason="Recover services by restarting the container stack.",
                    ),
                    AgentStep(
                        name="health_check",
                        tool="health.check",
                        reason="Confirm service recovery.",
                    ),
                ]
            )

        if wants_status and not wants_deploy and not wants_restart:
            steps.extend(
                [
                    AgentStep(
                        name="container_status",
                        tool="docker.status",
                        reason="Show currently running containers.",
                        critical=False,
                    ),
                    AgentStep(
                        name="health_check",
                        tool="health.check",
                        reason="Check application endpoints.",
                        critical=False,
                    ),
                ]
            )

        return steps
