from app.agents.supervisor import MultiAgentSupervisor
from app.core.executor import AgentExecutor
from app.core.planner import GoalPlanner
from app.llm.provider import NullLlmProvider
from app.tools.registry import build_registry


def test_dry_run_plans_without_observations(tmp_path):
    executor = AgentExecutor(
        GoalPlanner(),
        build_registry(),
        memory=None,
    )
    executor.memory.path = tmp_path / "runs.jsonl"

    run = executor.run("deploy full stack", dry_run=True)

    assert run.final_status == "PLANNED"
    assert run.plan
    assert run.observations == []
    assert executor.memory.path.exists()


def test_multi_agent_dry_run_has_agent_owners(tmp_path):
    executor = AgentExecutor(
        MultiAgentSupervisor(NullLlmProvider()),
        build_registry(),
        memory=None,
    )
    executor.memory.path = tmp_path / "runs.jsonl"

    run = executor.run("install pre dependencies and run phase 2 deployment", dry_run=True)

    assert run.final_status == "PLANNED"
    assert run.plan[0].owner == "dependency_agent"
    assert any(step.owner == "model_agent" for step in run.plan)
