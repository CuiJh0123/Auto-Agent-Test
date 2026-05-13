from __future__ import annotations

import re
from pathlib import Path


def parse_create_tables(project_root: Path) -> list[dict]:
    """扫描 docs/sql/*.sql，解析 CREATE TABLE 语句，提取表名和字段名。"""
    sql_dir = project_root / "docs" / "sql"
    if not sql_dir.exists():
        return []
    tables = []
    for sql_file in sorted(sql_dir.glob("*.sql")):
        content = sql_file.read_text(encoding="utf-8")
        source = str(sql_file.relative_to(project_root))
        tables.extend(_parse_file(content, source))
    return tables


def _parse_file(sql: str, source_file: str) -> list[dict]:
    pattern = re.compile(
        r"CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?`?(\w+)`?\s*\((.+?)\)\s*(?:ENGINE|;|$)",
        re.IGNORECASE | re.DOTALL,
    )
    results = []
    for match in pattern.finditer(sql):
        table_name = match.group(1)
        columns = _extract_columns(match.group(2))
        results.append({
            "table": table_name,
            "columns": columns,
            "source_file": source_file,
        })
    return results


def _extract_columns(block: str) -> list[str]:
    """从字段定义块中提取字段名，排除 PRIMARY KEY / INDEX / UNIQUE 等约束行。"""
    _SKIP_PREFIXES = ("PRIMARY", "UNIQUE", "INDEX", "KEY", "CONSTRAINT", "FOREIGN", "CHECK")
    columns = []
    for line in block.splitlines():
        line = line.strip().rstrip(",")
        if not line:
            continue
        if any(line.upper().startswith(kw) for kw in _SKIP_PREFIXES):
            continue
        col_match = re.match(r"`?(\w+)`?", line)
        if col_match:
            columns.append(col_match.group(1))
    return columns


def identify_config_tables(tables: list[dict]) -> list[dict]:
    """从表列表中启发式识别业务配置表（表名含 config/setting/param 等关键字）。"""
    _CONFIG_KEYWORDS = ("config", "setting", "param", "profile", "preference")
    results = []
    for t in tables:
        name_lower = t["table"].lower()
        if any(kw in name_lower for kw in _CONFIG_KEYWORDS):
            results.append({"table": t["table"], "source_file": t["source_file"]})
    return results
