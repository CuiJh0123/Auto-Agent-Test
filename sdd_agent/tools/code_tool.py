from __future__ import annotations

import re
from pathlib import Path

_EXCLUDE_DIRS = {".git", "vendor"}


def scan_go_routes(project_root: Path) -> list[dict]:
    """扫描项目中的 main.go 文件，提取 Gin 路由注册信息。"""
    apis = []
    for main_go in project_root.rglob("main.go"):
        if any(excl in main_go.parts for excl in _EXCLUDE_DIRS):
            continue
        try:
            content = main_go.read_text(encoding="utf-8")
        except OSError:
            continue
        source = str(main_go.relative_to(project_root))
        apis.extend(_parse_gin_routes(content, source))
    return apis


def _parse_gin_routes(content: str, source_file: str) -> list[dict]:
    """解析 Gin 路由注册语句，如 api.GET("/path", handler.Method)。"""
    pattern = re.compile(
        r'\b\w+\.(GET|POST|PUT|DELETE|PATCH|OPTIONS|HEAD)\s*\(\s*"([^"]+)"\s*,\s*([^)]+)\)',
        re.MULTILINE,
    )
    routes = []
    for match in pattern.finditer(content):
        routes.append({
            "method": match.group(1).upper(),
            "path": match.group(2),
            "handler": match.group(3).strip(),
            "source_file": source_file,
        })
    return routes
