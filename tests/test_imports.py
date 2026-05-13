"""Verify all modules can be imported without errors."""


def test_import_core():
    from sdd_agent.core.context import TestRunContext
    from sdd_agent.core.agent_base import BaseAgent
    from sdd_agent.core.registry import Registry
    from sdd_agent.core.orchestrator import Orchestrator


def test_import_agents():
    from sdd_agent.agents import (
        OnboardingAgent,
        ChangeDetectorAgent,
        AnalyzerAgent,
        PlannerAgent,
        GeneratorAgent,
        ExecutorAgent,
        ReporterAgent,
    )


def test_import_triggers():
    from sdd_agent.triggers.cli_trigger import build_context_from_cli
    from sdd_agent.triggers.ci_trigger import build_context
    from sdd_agent.triggers.api_trigger import build_context_from_request


def test_import_tools():
    from sdd_agent.tools import file_tool, git_tool, config_tool
    from sdd_agent.tools import sql_tool, code_tool, report_tool


def test_import_schemas():
    from sdd_agent.schemas import (
        context_schema, baseline_schema, change_schema,
        impact_schema, scenario_schema, generation_schema,
        execution_schema, report_schema,
    )


def test_import_utils():
    from sdd_agent.utils.paths import agent_root, workspace_root
    from sdd_agent.utils.json_utils import read_json, write_json
    from sdd_agent.utils.logging_utils import get_logger
