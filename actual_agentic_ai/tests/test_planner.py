from app.agents.supervisor import MultiAgentSupervisor
from app.core.planner import GoalPlanner
from app.llm.provider import NullLlmProvider


def test_deploy_goal_includes_full_pipeline():
    steps = GoalPlanner().plan("prepare server and deploy full stack")
    names = [step.name for step in steps]

    assert names == [
        "validate_environment",
        "install_missing_dependencies",
        "revalidate_environment",
        "prepare_repository",
        "prepare_models",
        "deploy_containers",
        "health_check",
    ]


def test_status_goal_checks_containers_and_health():
    steps = GoalPlanner().plan("show status")
    names = [step.name for step in steps]

    assert names == ["validate_environment", "container_status", "health_check"]


def test_multi_agent_supervisor_assigns_specialists():
    supervisor = MultiAgentSupervisor(NullLlmProvider())
    steps = supervisor.plan("install pre dependencies and run phase 2 deployment")

    assert [step.tool for step in steps[:3]] == [
        "environment.validate",
        "environment.install_missing",
        "environment.validate",
    ]
    assert steps[0].owner == "dependency_agent"
    assert any(step.owner == "repository_agent" for step in steps)
    assert any(step.owner == "container_agent" for step in steps)
    assert steps[-1].owner == "health_agent"
