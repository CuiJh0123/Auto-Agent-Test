from __future__ import annotations

from pathlib import Path

_EXCLUDE_DIRS = {".git", "node_modules", "vendor", ".venv", "__pycache__", "dist", "build"}


def scan_spec_capabilities(project_root: Path) -> list[dict]:
    """扫描 openspec/specs/ 目录，提取能力名称和 spec 路径。"""
    specs_dir = project_root / "openspec" / "specs"
    if not specs_dir.exists():
        return []
    results = []
    for d in sorted(specs_dir.iterdir()):
        spec_file = d / "spec.md"
        if d.is_dir() and spec_file.exists():
            results.append({
                "capability": d.name,
                "spec_path": str(spec_file.relative_to(project_root)),
            })
    return results


def scan_config_files(project_root: Path) -> list[dict]:
    """扫描项目中的配置文件（yaml/yml/env/toml），排除无关目录。"""
    _CONFIG_EXTS = {".yaml", ".yml", ".env", ".toml", ".ini"}
    _SKIP_NAMES = {"package.json", "go.sum", "go.mod"}
    results = []
    for path in sorted(project_root.rglob("*")):
        if any(excl in path.parts for excl in _EXCLUDE_DIRS):
            continue
        if path.is_file() and path.suffix.lower() in _CONFIG_EXTS and path.name not in _SKIP_NAMES:
            results.append({
                "path": str(path.relative_to(project_root)),
                "type": path.suffix.lstrip(".").lower(),
            })
    return results


def detect_language(project_root: Path) -> str:
    """根据特征文件推断主要开发语言。"""
    if (project_root / "go.mod").exists() or (project_root / "go.work").exists():
        return "Go"
    if (project_root / "pyproject.toml").exists() or (project_root / "requirements.txt").exists():
        return "Python"
    if (project_root / "package.json").exists():
        return "JavaScript"
    if (project_root / "pom.xml").exists():
        return "Java"
    return "unknown"
