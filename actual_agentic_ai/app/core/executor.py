from __future__ import annotations

from app.core.memory import JsonMemory
from app.core.state import AgentRun, Observation
from app.core.tool_registry import ToolRegistry


class AgentExecutor:
    def __init__(self, planner, registry: ToolRegistry, memory: JsonMemory | None = None):
        self.planner = planner
        self.registry = registry
        self.memory = memory or JsonMemory()

    def run(self, goal: str, dry_run: bool = True) -> AgentRun:
        agent_run = AgentRun(goal=goal, dry_run=dry_run)
        agent_run.plan = self.planner.plan(goal)

        if dry_run:
            agent_run.final_status = "PLANNED"
            agent_run.recommendation = "Run with --execute to perform these actions."
            self.memory.save(agent_run.to_dict())
            return agent_run

        for step in agent_run.plan:
            try:
                tool = self.registry.get(step.tool)
                result = tool(dry_run)
            except Exception as exc:
                result_ok = False
                observation = Observation(step.name, "FAIL", str(exc), {}, agent=step.owner)
            else:
                result_ok = result.ok
                observation = Observation(
                    step=step.name,
                    status="PASS" if result.ok else "FAIL",
                    message=result.message,
                    data=result.data or {},
                    agent=step.owner,
                )

            agent_run.observations.append(observation)
            if not result_ok and step.critical:
                agent_run.final_status = "FAILED"
                agent_run.recommendation = f"Fix failed step and retry: {step.name}"
                self.memory.save(agent_run.to_dict())
                return agent_run

            if step.name == "revalidate_environment" and not result_ok:
                agent_run.final_status = "FAILED"
                agent_run.recommendation = "Pre-dependency gate failed; Phase 2 was not started."
                self.memory.save(agent_run.to_dict())
                return agent_run

        agent_run.final_status = "SUCCESS"
        agent_run.recommendation = "Goal completed."
        self.memory.save(agent_run.to_dict())
        return agent_run
