from sdd_agent.core.agent_base import BaseAgent
from sdd_agent.core.context import TestRunContext


class AnalyzerAgent(BaseAgent):
    name = "analyzer"
    description = "Analyze requirements changes and impact surface against project baseline"
    input_schema = {"baseline_path": "str", "changed_files_path": "str"}
    output_schema = {"impact_analysis_path": "Path to impact_analysis.json"}

    def run(self, context: TestRunContext) -> dict:
        return {"status": "not_implemented", "agent": "AnalyzerAgent"}
