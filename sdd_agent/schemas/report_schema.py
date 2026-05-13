"""Report schema (placeholder)."""
from dataclasses import dataclass


@dataclass
class ReportSchema:
    report_path: str = ""
    total: int = 0
    passed: int = 0
    failed: int = 0
    skipped: int = 0
