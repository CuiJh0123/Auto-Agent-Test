from sdd_agent.core.agent_base import BaseAgent
from sdd_agent.core.context import TestRunContext


class OnboardingAgent(BaseAgent):
    name = "onboarding"
    description = "Build project baseline on first run by scanning spec, SQL, config, and code"
    input_schema = {"project_root": "Path to external business project"}
    output_schema = {"baseline_path": "Path to generated baseline.json"}

    def run(self, context: TestRunContext) -> dict:
        return {"status": "not_implemented", "agent": "OnboardingAgent"}
