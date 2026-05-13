from __future__ import annotations

from typing import TYPE_CHECKING

from sdd_agent.core.registry import Registry

if TYPE_CHECKING:
    from sdd_agent.core.context import TestRunContext

AGENT_ORDER = [
    "onboarding",
    "change_detector",
    "analyzer",
    "planner",
    "generator",
    "executor",
    "reporter",
]


class Orchestrator:
    def __init__(self, registry: Registry) -> None:
        self._registry = registry

    def run(self, context: "TestRunContext") -> dict:
        results: dict[str, dict] = {}
        for name in AGENT_ORDER:
            agent = self._registry.get(name)
            if agent is None:
                results[name] = {"status": "not_registered", "agent": name}
                continue
            results[name] = agent.run(context)
        return results
