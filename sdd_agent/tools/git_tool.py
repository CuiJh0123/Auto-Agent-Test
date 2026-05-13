"""Git diff utilities using subprocess + git CLI."""
from __future__ import annotations

import subprocess
from pathlib import Path


def _run_git(project_root: Path, args: list[str]) -> tuple[int, str, str]:
    result = subprocess.run(
        ["git"] + args,
        cwd=str(project_root),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    return result.returncode, result.stdout, result.stderr


def get_name_status(project_root: Path, base: str, head: str) -> list[dict]:
    """Return list of {"file": str, "status": str} with status normalized."""
    rc, output, err = _run_git(project_root, ["diff", "--name-status", base, head])
    if rc != 0:
        raise RuntimeError(f"git diff --name-status failed (exit {rc}): {err.strip()}")

    status_map = {"A": "added", "M": "modified", "D": "deleted", "C": "added", "T": "modified"}
    results = []
    for line in output.splitlines():
        if not line.strip():
            continue
        parts = line.split("\t")
        if len(parts) < 2:
            continue
        code = parts[0][0].upper()
        if code == "R":
            file_path = parts[-1]
            status = "renamed"
        else:
            file_path = parts[1]
            status = status_map.get(code, "modified")
        results.append({"file": file_path.replace("\\", "/"), "status": status})

    return results


def get_numstat(project_root: Path, base: str, head: str) -> list[dict]:
    """Return list of {"file": str, "insertions": int, "deletions": int}."""
    rc, output, err = _run_git(project_root, ["diff", "--numstat", base, head])
    if rc != 0:
        raise RuntimeError(f"git diff --numstat failed (exit {rc}): {err.strip()}")

    results = []
    for line in output.splitlines():
        if not line.strip():
            continue
        parts = line.split("\t")
        if len(parts) < 3:
            continue
        ins_str, del_str, file_path = parts[0], parts[1], parts[2]
        insertions = 0 if ins_str == "-" else int(ins_str)
        deletions = 0 if del_str == "-" else int(del_str)
        results.append({
            "file": file_path.replace("\\", "/"),
            "insertions": insertions,
            "deletions": deletions,
        })

    return results


def get_file_diff(project_root: Path, base: str, head: str, file_path: str) -> str:
    """Return diff text for a specific file; empty string on failure."""
    rc, output, _err = _run_git(project_root, ["diff", base, head, "--", file_path])
    if rc != 0:
        return ""
    return output


def get_head_parent_sha(project_root: Path) -> str | None:
    """Return HEAD~1 SHA, or None if not available (e.g. initial commit)."""
    rc, output, _err = _run_git(project_root, ["rev-parse", "HEAD~1"])
    if rc != 0:
        return None
    sha = output.strip()
    return sha if sha else None


def get_head_sha(project_root: Path) -> str:
    """Return current HEAD SHA."""
    rc, output, err = _run_git(project_root, ["rev-parse", "HEAD"])
    if rc != 0:
        raise RuntimeError(f"git rev-parse HEAD failed (exit {rc}): {err.strip()}")
    return output.strip()
