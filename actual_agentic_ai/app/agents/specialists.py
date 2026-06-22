from __future__ import annotations

from app.agents.base import AgentProfile, SpecialistAgent


def build_specialists() -> list[SpecialistAgent]:
    return [
        SpecialistAgent(
            AgentProfile(
                name="dependency_agent",
                mission="Validate the server and install pre-dependencies before deployment.",
                tools=["environment.validate", "environment.install_missing"],
            )
        ),
        SpecialistAgent(
            AgentProfile(
                name="repository_agent",
                mission="Clone or update the deployment repository.",
                tools=["git.prepare_repo"],
            )
        ),
        SpecialistAgent(
            AgentProfile(
                name="model_agent",
                mission="Prepare model assets needed by inference services.",
                tools=["models.prepare"],
            )
        ),
        SpecialistAgent(
            AgentProfile(
                name="container_agent",
                mission="Deploy, restart, and inspect Docker containers.",
                tools=["docker.deploy", "docker.restart", "docker.status"],
            )
        ),
        SpecialistAgent(
            AgentProfile(
                name="health_agent",
                mission="Verify application, dashboard, and inference endpoints.",
                tools=["health.check"],
            )
        ),
    ]
