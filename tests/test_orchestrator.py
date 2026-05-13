"""Verify Orchestrator calls all 7 Agents in order and returns placeholder results."""
from pathlib import Path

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
from sdd_agent.core.orchestrator import Orchestrator, AGENT_ORDER
from sdd_agent.core.registry import Registry


def _make_registry() -> Registry:
    registry = Registry()
    for cls in [
        OnboardingAgent, ChangeDetectorAgent, AnalyzerAgent,
        PlannerAgent, GeneratorAgent, ExecutorAgent, ReporterAgent,
    ]:
        registry.register(cls())
    return registry


def test_orchestrator_returns_results_for_all_agents(tmp_path):
    project = tmp_path / "TestProject"
    project.mkdir()
    ctx = TestRunContext(project_root=project)

    registry = _make_registry()
    orch = Orchestrator(registry)
    results = orch.run(ctx)

    assert set(results.keys()) == set(AGENT_ORDER)


def test_orchestrator_results_shape(tmp_path):
    project = tmp_path / "TestProject"
    project.mkdir()
    ctx = TestRunContext(project_root=project)

    registry = _make_registry()
    orch = Orchestrator(registry)
    results = orch.run(ctx)

    # OnboardingAgent 已有真实实现，其余仍是占位
    assert results["onboarding"]["status"] in ("created", "loaded")
    for name in ["change_detector", "analyzer", "planner", "generator", "executor", "reporter"]:
        assert results[name]["status"] == "not_implemented", f"{name} should be not_implemented"


def test_orchestrator_agent_order():
    assert AGENT_ORDER == [
        "onboarding", "change_detector", "analyzer",
        "planner", "generator", "executor", "reporter",
    ]
