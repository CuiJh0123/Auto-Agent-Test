from __future__ import annotations

import json
import os

from sdd_agent.core.context import TestRunContext


def build_context() -> TestRunContext:
    project_root = os.environ.get("CI_PROJECT_DIR", "")
    if not project_root:
        raise ValueError("CI_PROJECT_DIR environment variable is not set")

    return TestRunContext(
        project_root=project_root,
        repo_url=os.environ.get("CI_REPOSITORY_URL", ""),
        branch=os.environ.get("CI_COMMIT_REF_NAME", ""),
        base_sha=os.environ.get("CI_MERGE_REQUEST_DIFF_BASE_SHA", ""),
        head_sha=os.environ.get("CI_COMMIT_SHA", ""),
        env=os.environ.get("SDD_ENV", "qa"),
        trigger_type="ci",
        config_path=os.environ.get("SDD_CONFIG_PATH", ""),
        metadata={"pipeline_id": os.environ.get("CI_PIPELINE_ID", "")},
    )
