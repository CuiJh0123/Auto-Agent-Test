from sdd_agent.core.agent_base import BaseAgent
from sdd_agent.core.context import TestRunContext


class ReporterAgent(BaseAgent):
    name = "reporter"
    description = "Generate final test report from execution results"
    input_schema = {"junit_xml_path": "str", "execution_log_path": "str"}
    output_schema = {"report_path": "Path to test_report.md"}

    def run(self, context: TestRunContext) -> dict:
        return {"status": "not_implemented", "agent": "ReporterAgent"}
