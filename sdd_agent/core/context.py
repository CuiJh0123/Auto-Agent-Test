from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path


def _make_run_id() -> str:
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    suffix = uuid.uuid4().hex[:6]
    return f"{ts}_{suffix}"


@dataclass
class TestRunContext:
    project_root: Path
    repo_url: str = ""
    branch: str = ""
    base_sha: str = ""
    head_sha: str = ""
    env: str = "qa"
    trigger_type: str = "cli"
    config_path: str = ""
    run_id: str = field(default_factory=_make_run_id)
    metadata: dict = field(default_factory=dict)

    # Derived — set in __post_init__
    project_name: str = field(init=False)
    agent_root: Path = field(init=False)
    workspace_root: Path = field(init=False)
    project_workspace: Path = field(init=False)
    context_dir: Path = field(init=False)
    output_dir: Path = field(init=False)

    def __post_init__(self) -> None:
        self.project_root = Path(self.project_root).resolve()
        self.project_name = self.project_root.name
        self.agent_root = Path(__file__).resolve().parents[2]
        self.workspace_root = self.agent_root / "workspace"
        self.project_workspace = self.workspace_root / "projects" / self.project_name
        self.context_dir = self.project_workspace / "context"
        self.output_dir = self.project_workspace / "runs" / self.run_id

    def ensure_output_dir(self) -> None:
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def ensure_context_dir(self) -> None:
        self.context_dir.mkdir(parents=True, exist_ok=True)
