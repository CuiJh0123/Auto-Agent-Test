from __future__ import annotations

from sdd_agent.core.context import TestRunContext


def build_context_from_request(params: dict) -> TestRunContext:
    """Build TestRunContext from API request parameters (placeholder)."""
    project_root = params.get("project_root", "")
    if not project_root:
        raise ValueError("project_root is required")

    return TestRunContext(
        project_root=project_root,
        repo_url=params.get("repo_url", ""),
        branch=params.get("branch", ""),
        base_sha=params.get("base_sha", ""),
        head_sha=params.get("head_sha", ""),
        env=params.get("env", "qa"),
        trigger_type="api",
        config_path=params.get("config_path", ""),
        metadata=params.get("metadata", {}),
    )
