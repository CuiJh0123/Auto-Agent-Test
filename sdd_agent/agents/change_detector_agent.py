from sdd_agent.core.agent_base import BaseAgent
from sdd_agent.core.context import TestRunContext


class ChangeDetectorAgent(BaseAgent):
    name = "change_detector"
    description = "Identify what changed in this merge by analyzing git diff"
    input_schema = {"base_sha": "str", "head_sha": "str"}
    output_schema = {"changed_files_path": "Path to changed_files.json"}

    def run(self, context: TestRunContext) -> dict:
        return {"status": "not_implemented", "agent": "ChangeDetectorAgent"}
