"""Impact schema (placeholder)."""
from dataclasses import dataclass, field


@dataclass
class ImpactSchema:
    affected_capabilities: list = field(default_factory=list)
    affected_interfaces: list = field(default_factory=list)
    affected_tables: list = field(default_factory=list)
