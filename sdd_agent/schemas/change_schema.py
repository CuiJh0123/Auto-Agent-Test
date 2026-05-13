"""Schema definitions for change detection output."""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class RawChange:
    file_path: str
    status: str
    insertions: int
    deletions: int


@dataclass
class ClassifiedChange:
    file_path: str
    status: str
    insertions: int
    deletions: int
    hints: dict = field(default_factory=dict)


@dataclass
class ChangeSummary:
    total_files: int = 0
    spec_count: int = 0
    sql_count: int = 0
    config_count: int = 0
    code_count: int = 0
    frontend_count: int = 0
    test_count: int = 0
    other_count: int = 0


@dataclass
class ChangedFilesReport:
    run_id: str
    project_name: str
    base_sha: str
    head_sha: str
    diff_strategy: str
    summary: ChangeSummary
    raw_changes: list[RawChange] = field(default_factory=list)
    changes: dict[str, list[ClassifiedChange]] = field(default_factory=dict)
