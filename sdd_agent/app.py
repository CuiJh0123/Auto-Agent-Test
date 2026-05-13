from __future__ import annotations

import json

import click

from sdd_agent.agents import (
    AnalyzerAgent,
    ChangeDetectorAgent,
    ExecutorAgent,
    GeneratorAgent,
    OnboardingAgent,
    PlannerAgent,
    ReporterAgent,
)
from sdd_agent.core.context import TestRunContext
from sdd_agent.core.orchestrator import Orchestrator
from sdd_agent.core.registry import Registry


def _build_registry() -> Registry:
    registry = Registry()
    for agent_cls in [
        OnboardingAgent,
        ChangeDetectorAgent,
        AnalyzerAgent,
        PlannerAgent,
        GeneratorAgent,
        ExecutorAgent,
        ReporterAgent,
    ]:
        registry.register(agent_cls())
    return registry


@click.group()
def cli() -> None:
    """SDD Test Agent — automated integration test pipeline."""


@cli.command()
@click.option("--project", required=True, help="Path to the external business project")
@click.option("--branch", default="", help="Branch name")
@click.option("--base-sha", default="", help="Base commit SHA")
@click.option("--head-sha", default="", help="Head commit SHA")
@click.option("--env", default="qa", help="Target environment name")
def run(project: str, branch: str, base_sha: str, head_sha: str, env: str) -> None:
    """Run the full agent pipeline against a business project."""
    context = TestRunContext(
        project_root=project,
        branch=branch,
        base_sha=base_sha,
        head_sha=head_sha,
        env=env,
        trigger_type="cli",
    )
    context.ensure_output_dir()

    click.echo(f"Run ID   : {context.run_id}")
    click.echo(f"Project  : {context.project_name} ({context.project_root})")
    click.echo(f"Output   : {context.output_dir}")
    click.echo("")

    registry = _build_registry()
    orchestrator = Orchestrator(registry)
    results = orchestrator.run(context)

    click.echo(json.dumps(results, indent=2, ensure_ascii=False))


@cli.command()
@click.option("--project", required=True, help="Path to the external business project")
@click.option("--force", is_flag=True, default=False, help="Force rebuild baseline even if one already exists")
def onboard(project: str, force: bool) -> None:
    """Run OnboardingAgent only to build project baseline."""
    context = TestRunContext(
        project_root=project,
        trigger_type="cli",
        metadata={"force_rebuild_baseline": force},
    )
    context.ensure_context_dir()

    registry = _build_registry()
    agent = registry.get("onboarding")
    result = agent.run(context)
    click.echo(json.dumps(result, indent=2, ensure_ascii=False))
