from __future__ import annotations

from sdd_agent.core.context import TestRunContext


def build_context_from_cli(
    project_root: str,
    branch: str = "",
    base_sha: str = "",
    head_sha: str = "",
    env: str = "qa",
    config_path: str = "",
) -> TestRunContext:
    return TestRunContext(
        project_root=project_root,
        branch=branch,
        base_sha=base_sha,
        head_sha=head_sha,
        env=env,
        trigger_type="cli",
        config_path=config_path,
    )
