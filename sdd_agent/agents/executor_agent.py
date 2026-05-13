from sdd_agent.core.agent_base import BaseAgent
from sdd_agent.core.context import TestRunContext


class ExecutorAgent(BaseAgent):
    name = "executor"
    description = "Start test environment, initialize DB, and execute pytest (placeholder)"
    input_schema = {"generated_tests_dir": "str", "test_data_sql": "str"}
    output_schema = {"junit_xml_path": "str", "execution_log_path": "str"}

    def run(self, context: TestRunContext) -> dict:
        return {"status": "not_implemented", "agent": "ExecutorAgent"}
