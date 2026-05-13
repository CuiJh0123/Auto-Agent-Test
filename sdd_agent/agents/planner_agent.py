from sdd_agent.core.agent_base import BaseAgent
from sdd_agent.core.context import TestRunContext


class PlannerAgent(BaseAgent):
    name = "planner"
    description = "Generate test scenarios from impact analysis"
    input_schema = {"impact_analysis_path": "str"}
    output_schema = {"test_scenarios_path": "Path to test_scenarios.json"}

    def run(self, context: TestRunContext) -> dict:
        return {"status": "not_implemented", "agent": "PlannerAgent"}
