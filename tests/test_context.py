"""Verify TestRunContext path derivation."""
from pathlib import Path

from sdd_agent.core.context import TestRunContext


def test_project_name_derived_from_root(tmp_path):
    project = tmp_path / "MyProject"
    project.mkdir()
    ctx = TestRunContext(project_root=project)
    assert ctx.project_name == "MyProject"


def test_workspace_paths_derived(tmp_path):
    project = tmp_path / "GoPayLite"
    project.mkdir()
    ctx = TestRunContext(project_root=project)

    assert ctx.workspace_root == ctx.agent_root / "workspace"
    assert ctx.project_workspace == ctx.workspace_root / "projects" / "GoPayLite"
    assert ctx.context_dir == ctx.project_workspace / "context"
    assert str(ctx.run_id) in str(ctx.output_dir)


def test_run_id_auto_generated(tmp_path):
    project = tmp_path / "Proj"
    project.mkdir()
    ctx1 = TestRunContext(project_root=project)
    ctx2 = TestRunContext(project_root=project)
    assert ctx1.run_id != ctx2.run_id


def test_ensure_output_dir_creates_directory(tmp_path):
    project = tmp_path / "Proj"
    project.mkdir()
    ctx = TestRunContext(project_root=project)
    ctx.ensure_output_dir()
    assert ctx.output_dir.exists()
