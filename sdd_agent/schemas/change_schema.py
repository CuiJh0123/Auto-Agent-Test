"""Change schema (placeholder)."""
from dataclasses import dataclass, field


@dataclass
class ChangeSchema:
    changed_specs: list = field(default_factory=list)
    changed_code: list = field(default_factory=list)
    changed_sql: list = field(default_factory=list)
    changed_configs: list = field(default_factory=list)
