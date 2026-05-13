"""Verify Registry registers and queries all 7 Agents."""
import pytest

from sdd_agent.agents import (
    AnalyzerAgent,
    ChangeDetectorAgent,
    ExecutorAgent,
    GeneratorAgent,
    OnboardingAgent,
    PlannerAgent,
    ReporterAgent,
)
from sdd_agent.core.registry import Registry

ALL_AGENT_CLASSES = [
    OnboardingAgent,
    ChangeDetectorAgent,
    AnalyzerAgent,
    PlannerAgent,
    GeneratorAgent,
    ExecutorAgent,
    ReporterAgent,
]


def _make_registry() -> Registry:
    registry = Registry()
    for cls in ALL_AGENT_CLASSES:
        registry.register(cls())
    return registry


def test_register_and_list_all_agents():
    registry = _make_registry()
    names = registry.list_agents()
    assert len(names) == 7


def test_get_existing_agent():
    registry = _make_registry()
    agent = registry.get("onboarding")
    assert agent is not None
    assert agent.name == "onboarding"


def test_get_nonexistent_agent_returns_none():
    registry = Registry()
    assert registry.get("nonexistent") is None


def test_all_agent_names_registered():
    registry = _make_registry()
    expected = {
        "onboarding", "change_detector", "analyzer",
        "planner", "generator", "executor", "reporter",
    }
    assert set(registry.list_agents()) == expected
