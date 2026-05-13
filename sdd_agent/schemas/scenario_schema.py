"""Scenario schema (placeholder)."""
from dataclasses import dataclass, field


@dataclass
class ScenarioSchema:
    id: str = ""
    capability: str = ""
    description: str = ""
    steps: list = field(default_factory=list)
    expected: str = ""
