"""Generation schema (placeholder)."""
from dataclasses import dataclass


@dataclass
class GenerationSchema:
    test_data_sql: str = ""
    config_diff: str = ""
    generated_tests_dir: str = ""
