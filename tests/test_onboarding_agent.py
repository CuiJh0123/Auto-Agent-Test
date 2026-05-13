from pathlib import Path

from sdd_agent.agents.onboarding_agent import OnboardingAgent
from sdd_agent.core.context import TestRunContext


def _make_context(tmp_path: Path, project_name: str = "GoPayLite") -> TestRunContext:
    """
    构造一个测试用 TestRunContext。
    注意：
    TestRunContext 默认会把 workspace 指向真实 sdd-test-agent/workspace。
    测试里我们手动改到 tmp_path 下，避免污染真实 workspace。
    """

    project_root = tmp_path / project_name
    project_root.mkdir(parents=True, exist_ok=True)

    context = TestRunContext(project_root=project_root)

    workspace_root = tmp_path / "agent_workspace"
    project_workspace = workspace_root / "projects" / context.project_name

    context.workspace_root = workspace_root
    context.project_workspace = project_workspace
    context.context_dir = project_workspace / "context"
    context.output_dir = project_workspace / "runs" / context.run_id

    return context


def test_onboarding_creates_baseline(tmp_path: Path) -> None:
    context = _make_context(tmp_path)
    agent = OnboardingAgent()

    result = agent.run(context)

    assert result["status"] == "created"
    assert context.context_dir.exists()

    required_files = [
        "baseline_manifest.json",
        "project_profile.json",
        "spec_index.json",
        "capability_inventory.json",
        "api_inventory.json",
        "db_schema.json",
        "db_config_inventory.json",
        "config_inventory.json",
        "test_env_template.json",
    ]

    for file_name in required_files:
        assert (context.context_dir / file_name).exists()


def test_onboarding_loads_existing_baseline(tmp_path: Path) -> None:
    context = _make_context(tmp_path)
    agent = OnboardingAgent()

    first_result = agent.run(context)
    second_result = agent.run(context)

    assert first_result["status"] == "created"
    assert second_result["status"] == "loaded"


def test_onboarding_failed_when_project_missing(tmp_path: Path) -> None:
    missing_project = tmp_path / "MissingProject"
    context = TestRunContext(project_root=missing_project)

    workspace_root = tmp_path / "agent_workspace"
    project_workspace = workspace_root / "projects" / context.project_name

    context.workspace_root = workspace_root
    context.project_workspace = project_workspace
    context.context_dir = project_workspace / "context"
    context.output_dir = project_workspace / "runs" / context.run_id

    agent = OnboardingAgent()
    result = agent.run(context)

    assert result["status"] == "failed"
    assert "project_root not found" in result["reason"]