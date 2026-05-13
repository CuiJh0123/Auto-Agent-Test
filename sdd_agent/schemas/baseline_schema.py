"""Baseline schema (placeholder)."""
from dataclasses import dataclass, field


@dataclass
class BaselineSchema:
    project_name: str = ""
    capabilities: list = field(default_factory=list)
    interfaces: list = field(default_factory=list)
    tables: list = field(default_factory=list)
    configs: list = field(default_factory=list)
