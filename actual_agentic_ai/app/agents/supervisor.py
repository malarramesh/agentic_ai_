from __future__ import annotations

import json
from typing import List

from app.agents.specialists import build_specialists
from app.core.planner import GoalPlanner
from app.core.state import AgentStep
from app.llm.provider import LlmProvider


class MultiAgentSupervisor:
    """Coordinates LLM planning and specialist ownership."""

    def __init__(self, llm: LlmProvider, fallback_planner: GoalPlanner | None = None):
        self.llm = llm
        self.fallback_planner = fallback_planner or GoalPlanner()
        self.specialists = build_specialists()

    def plan(self, goal: str) -> List[AgentStep]:
        fallback = self.fallback_planner.plan(goal)
        llm_steps = self._plan_with_llm(goal)
        steps = llm_steps or fallback
        return [self._assign_owner(step) for step in steps]

    def _assign_owner(self, step: AgentStep) -> AgentStep:
        for specialist in self.specialists:
            if specialist.can_handle(step):
                return specialist.annotate(step)
        step.owner = "supervisor_agent"
        return step

    def _plan_with_llm(self, goal: str) -> List[AgentStep]:
        system = (
            "You are a deployment supervisor for a multi-agent AI system. "
            "Create only valid JSON. The workflow must install or verify pre-dependencies "
            "before Phase 2 deployment. Allowed tools are: environment.validate, "
            "environment.install_missing, git.prepare_repo, models.prepare, docker.deploy, "
            "docker.restart, docker.status, health.check. Return a JSON array of objects "
            "with name, tool, reason, and critical."
        )
        user = (
            f"Goal: {goal}\n\n"
            "For a deploy goal, produce this order unless the goal clearly says otherwise: "
            "validate, install missing dependencies, revalidate, prepare repo, prepare models, "
            "deploy containers, health check."
        )
        response = self.llm.complete(system=system, user=user)
        if not response.used_llm or not response.content:
            return []

        try:
            raw_steps = json.loads(self._extract_json(response.content))
        except Exception:
            return []

        if not isinstance(raw_steps, list):
            return []

        allowed = {
            "environment.validate",
            "environment.install_missing",
            "git.prepare_repo",
            "models.prepare",
            "docker.deploy",
            "docker.restart",
            "docker.status",
            "health.check",
        }
        steps: List[AgentStep] = []
        for item in raw_steps:
            if not isinstance(item, dict):
                continue
            tool = str(item.get("tool", "")).strip()
            if tool not in allowed:
                continue
            name = str(item.get("name") or tool.replace(".", "_")).strip()
            reason = str(item.get("reason") or "Selected by LLM supervisor.").strip()
            critical = bool(item.get("critical", True))
            steps.append(AgentStep(name=name, tool=tool, reason=reason, critical=critical))

        return self._enforce_dependency_gate(steps)

    @staticmethod
    def _extract_json(content: str) -> str:
        text = content.strip()
        if text.startswith("```"):
            text = text.strip("`")
            if text.startswith("json"):
                text = text[4:]
        start = text.find("[")
        end = text.rfind("]")
        if start >= 0 and end >= start:
            return text[start : end + 1]
        return text

    @staticmethod
    def _enforce_dependency_gate(steps: List[AgentStep]) -> List[AgentStep]:
        deploy_tools = {"git.prepare_repo", "models.prepare", "docker.deploy"}
        has_phase2 = any(step.tool in deploy_tools for step in steps)
        if not has_phase2:
            return steps

        gate = [
            AgentStep(
                name="validate_environment",
                tool="environment.validate",
                reason="Dependency gate before Phase 2 deployment.",
            ),
            AgentStep(
                name="install_missing_dependencies",
                tool="environment.install_missing",
                reason="Install pre-dependencies before Phase 2 deployment.",
            ),
            AgentStep(
                name="revalidate_environment",
                tool="environment.validate",
                reason="Confirm pre-dependencies before Phase 2 deployment.",
            ),
        ]
        existing_gate_tools = [step.tool for step in steps[:3]]
        if existing_gate_tools == [step.tool for step in gate]:
            return steps

        remaining = [
            step
            for step in steps
            if step.tool not in {"environment.validate", "environment.install_missing"}
        ]
        return gate + remaining
