"""Execution schema (placeholder)."""
from dataclasses import dataclass


@dataclass
class ExecutionSchema:
    junit_xml_path: str = ""
    execution_log_path: str = ""
    exit_code: int = -1
