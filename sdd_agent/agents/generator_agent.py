from sdd_agent.core.agent_base import BaseAgent
from sdd_agent.core.context import TestRunContext


class GeneratorAgent(BaseAgent):
    name = "generator"
    description = "Generate test data SQL, config diff, and pytest integration test code"
    input_schema = {"test_scenarios_path": "str"}
    output_schema = {
        "test_data_sql": "Path to test_data.sql",
        "generated_tests_dir": "Path to generated_tests/",
        "config_diff_path": "Path to config_diff.md",
    }

    def run(self, context: TestRunContext) -> dict:
        return {"status": "not_implemented", "agent": "GeneratorAgent"}
