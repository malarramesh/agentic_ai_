from __future__ import annotations

import argparse
import json

from app.agents.supervisor import MultiAgentSupervisor
from app.core.executor import AgentExecutor
from app.core.planner import GoalPlanner
from app.llm.provider import build_llm_provider
from app.tools.registry import build_registry


def format_console(agent_run) -> str:
    lines = [
        "=" * 72,
        "MULTI-AGENT LLM DEPLOYMENT AI",
        "=" * 72,
        f"Goal        : {agent_run.goal}",
        f"Mode        : {'dry-run' if agent_run.dry_run else 'execute'}",
        f"Final status: {agent_run.final_status}",
        f"Next step   : {agent_run.recommendation}",
        "-" * 72,
        "Plan:",
    ]
    for index, step in enumerate(agent_run.plan, 1):
        lines.append(f"{index}. {step.name}")
        lines.append(f"   Agent : {step.owner}")
        lines.append(f"   Tool  : {step.tool}")
        lines.append(f"   Reason: {step.reason}")

    if agent_run.observations:
        lines.extend(["-" * 72, "Observations:"])
        for obs in agent_run.observations:
            lines.append(f"{obs.agent:<20} {obs.step:<28} {obs.status:<5} {obs.message}")

    lines.append("=" * 72)
    return "\n".join(lines)


def build_planner(use_llm: bool):
    if not use_llm:
        return GoalPlanner()
    return MultiAgentSupervisor(build_llm_provider(), fallback_planner=GoalPlanner())


def main() -> int:
    parser = argparse.ArgumentParser(description="Multi-agent LLM AI for Intelligent Bot tasks.")
    parser.add_argument("goal", nargs="*", help="Plain-language goal for the agent.")
    parser.add_argument("--execute", action="store_true", help="Run real tools instead of only planning.")
    parser.add_argument("--json", action="store_true", help="Print JSON output.")
    parser.add_argument("--no-llm", action="store_true", help="Use deterministic planner even when an LLM key is configured.")
    args = parser.parse_args()

    goal = " ".join(args.goal).strip() or "install pre dependencies and run phase 2 deployment"
    executor = AgentExecutor(build_planner(use_llm=not args.no_llm), build_registry())
    agent_run = executor.run(goal=goal, dry_run=not args.execute)

    if args.json:
        print(json.dumps(agent_run.to_dict(), indent=2))
    else:
        print(format_console(agent_run))

    return 0 if agent_run.final_status in {"PLANNED", "SUCCESS"} else 1
