from __future__ import annotations

import json
import re
from pathlib import Path

from sdd_agent.core.agent_base import BaseAgent
from sdd_agent.core.context import TestRunContext
from sdd_agent.schemas.change_schema import (
    ChangeSummary,
    ClassifiedChange,
    RawChange,
)
from sdd_agent.tools import git_tool


class ChangeDetectorAgent(BaseAgent):
    name = "change_detector"
    description = "Identify what changed in this merge by analyzing git diff"
    input_schema = {"base_sha": "str", "head_sha": "str"}
    output_schema = {"changed_files": "Path to changed_files.json"}

    _ROUTE_METHODS = ["GET", "POST", "PUT", "DELETE", "PATCH"]

    def run(self, context: TestRunContext) -> dict:
        try:
            strategy, base, head = self._resolve_diff_strategy(context)
        except ValueError as exc:
            return {"status": "failed", "agent": self.__class__.__name__, "reason": str(exc)}

        try:
            raw_changes = self._build_raw_changes(context.project_root, base, head)
        except RuntimeError as exc:
            return {"status": "failed", "agent": self.__class__.__name__, "reason": str(exc)}

        classified = self._classify_and_enrich(raw_changes, context.project_root, base, head)
        summary = self._build_summary(raw_changes, classified)

        report = {
            "run_id": context.run_id,
            "project_name": context.project_name,
            "base_sha": base,
            "head_sha": head,
            "diff_strategy": strategy,
            "summary": {
                "total_files": summary.total_files,
                "spec_count": summary.spec_count,
                "sql_count": summary.sql_count,
                "config_count": summary.config_count,
                "code_count": summary.code_count,
                "frontend_count": summary.frontend_count,
                "test_count": summary.test_count,
                "other_count": summary.other_count,
            },
            "raw_changes": [
                {
                    "file_path": rc.file_path,
                    "status": rc.status,
                    "insertions": rc.insertions,
                    "deletions": rc.deletions,
                }
                for rc in raw_changes
            ],
            "changes": {
                cat: [
                    {
                        "file_path": cc.file_path,
                        "status": cc.status,
                        "insertions": cc.insertions,
                        "deletions": cc.deletions,
                        "hints": cc.hints,
                    }
                    for cc in items
                ]
                for cat, items in classified.items()
            },
        }

        context.ensure_output_dir()
        output_path = context.output_dir / "changed_files.json"
        output_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

        return {
            "status": "success",
            "agent": self.__class__.__name__,
            "diff_strategy": strategy,
            "total_files": summary.total_files,
            "changed_files": str(output_path),
        }

    # ── diff strategy ────────────────────────────────────────────────────────

    def _resolve_diff_strategy(self, context: TestRunContext) -> tuple[str, str, str]:
        base = context.base_sha.strip()
        head = context.head_sha.strip()

        # GitLab sets CI_COMMIT_BEFORE_SHA to all zeros on first push — treat as empty
        if base and len(base) >= 7 and all(c == "0" for c in base):
            base = ""

        if base and head:
            return "base_to_head", base, head

        if base and not head:
            # base provided but head omitted → diff base..HEAD
            current_head = git_tool.get_head_sha(context.project_root)
            return "base_to_head", base, current_head

        # base empty → fall back to HEAD~1..HEAD
        parent = git_tool.get_head_parent_sha(context.project_root)
        if parent is None:
            raise ValueError("HEAD~1 not available, please provide --base explicitly")

        current_head = head or git_tool.get_head_sha(context.project_root)
        return "head_to_parent", parent, current_head

    # ── raw changes ──────────────────────────────────────────────────────────

    def _build_raw_changes(self, project_root: Path, base: str, head: str) -> list[RawChange]:
        name_status = git_tool.get_name_status(project_root, base, head)
        numstat = git_tool.get_numstat(project_root, base, head)
        numstat_map = {item["file"]: item for item in numstat}

        raw: list[RawChange] = []
        for ns in name_status:
            fp = ns["file"]
            ns_entry = numstat_map.get(fp, {"insertions": 0, "deletions": 0})
            raw.append(RawChange(
                file_path=fp,
                status=ns["status"],
                insertions=ns_entry["insertions"],
                deletions=ns_entry["deletions"],
            ))
        return raw

    # ── classification ───────────────────────────────────────────────────────

    def _classify_and_enrich(
        self,
        raw_changes: list[RawChange],
        project_root: Path,
        base: str,
        head: str,
    ) -> dict[str, list[ClassifiedChange]]:
        buckets: dict[str, list[ClassifiedChange]] = {
            "specs": [], "sql": [], "configs": [], "code": [],
            "frontend": [], "tests": [], "others": [],
        }
        for rc in raw_changes:
            category = self._classify(rc.file_path)
            hints = self._extract_hints(rc.file_path, category, project_root, base, head)
            buckets[category].append(ClassifiedChange(
                file_path=rc.file_path,
                status=rc.status,
                insertions=rc.insertions,
                deletions=rc.deletions,
                hints=hints,
            ))
        return buckets

    def _classify(self, file_path: str) -> str:
        fp = file_path.replace("\\", "/").lower()
        parts = fp.split("/")
        name = parts[-1]
        suffix = ("." + name.rsplit(".", 1)[1]) if ("." in name and not name.startswith(".")) else ""

        # tests (highest priority)
        if any(p in ("tests", "test") for p in parts[:-1]):
            return "tests"
        if (
            name.endswith("_test.go")
            or (name.startswith("test_") and suffix == ".py")
            or name.endswith("_test.py")
            or name.endswith(".test.ts")
            or name.endswith(".spec.ts")
            or name.endswith(".test.tsx")
            or name.endswith(".spec.tsx")
            or name.endswith(".test.jsx")
            or name.endswith(".spec.jsx")
            or name.endswith(".test.js")
            or name.endswith(".spec.js")
        ):
            return "tests"

        # specs
        if suffix == ".md" and ("openspec" in parts or "docs" in parts):
            return "specs"

        # sql
        if suffix == ".sql":
            return "sql"

        # configs
        if name in (".env", ".env.example") or suffix == ".env":
            return "configs"
        if suffix in (".yaml", ".yml", ".toml"):
            return "configs"
        if any(p in ("config", "configs") for p in parts[:-1]):
            return "configs"
        if "backend" in parts and "config" in parts:
            return "configs"
        if suffix == ".json" and name in ("config.json", "settings.json"):
            return "configs"
        if suffix == ".json" and any(p in ("config", "configs", "deploy") for p in parts[:-1]):
            return "configs"

        # frontend
        if "frontend" in parts[:-1]:
            return "frontend"
        if suffix in (".vue", ".jsx", ".tsx"):
            return "frontend"

        # code
        if "backend" in parts[:-1]:
            return "code"
        if suffix in (".go", ".py", ".java", ".js", ".ts"):
            return "code"

        return "others"

    # ── hints extraction ─────────────────────────────────────────────────────

    def _extract_hints(
        self, file_path: str, category: str, project_root: Path, base: str, head: str
    ) -> dict:
        if category == "specs":
            return self._extract_spec_hints(file_path)
        if category in ("sql", "configs", "code"):
            diff_text = git_tool.get_file_diff(project_root, base, head, file_path)
            if category == "sql":
                return self._extract_sql_hints(diff_text)
            if category == "configs":
                return self._extract_config_hints(diff_text)
            if category == "code":
                return self._extract_code_hints(diff_text)
        return {}

    def _extract_spec_hints(self, file_path: str) -> dict:
        fp = file_path.replace("\\", "/")
        parts = fp.split("/")
        capability_hint = ""

        if "specs" in parts:
            idx = parts.index("specs")
            parts_lower = [p.lower() for p in parts]
            if "changes" not in parts_lower[:idx] and "archive" not in parts_lower[:idx]:
                if idx + 1 < len(parts):
                    capability_hint = parts[idx + 1]

        name = parts[-1].lower()
        if name == "spec.md":
            doc_type_hint = "spec"
        elif name == "proposal.md":
            doc_type_hint = "proposal"
        elif name == "design.md":
            doc_type_hint = "design"
        elif name == "tasks.md":
            doc_type_hint = "tasks"
        else:
            doc_type_hint = "unknown"

        return {"capability_hint": capability_hint, "doc_type_hint": doc_type_hint}

    def _extract_sql_hints(self, diff_text: str) -> dict:
        tables: set[str] = set()
        statement_types: set[str] = set()

        ddl_re = re.compile(
            r"(CREATE\s+TABLE|ALTER\s+TABLE|DROP\s+TABLE"
            r"|INSERT\s+INTO|UPDATE|DELETE\s+FROM)"
            r"\s+(?:IF\s+(?:NOT\s+)?EXISTS\s+)?"
            r"(?:[`\"]?[A-Za-z0-9_]+[`\"]?\.)?[`\"]?([A-Za-z0-9_]+)[`\"]?",
            re.IGNORECASE,
        )

        for line in diff_text.splitlines():
            if line.startswith(("+++", "---", "@@")):
                continue
            content = line.lstrip("+-").strip()
            for m in ddl_re.finditer(content):
                stmt = re.sub(r"\s+", " ", m.group(1)).upper()
                statement_types.add(stmt)
                tables.add(m.group(2))

        return {
            "tables_hint": sorted(tables),
            "statement_types_hint": sorted(statement_types),
        }

    def _extract_config_hints(self, diff_text: str) -> dict:
        keys: set[str] = set()
        for line in diff_text.splitlines():
            if not line or line[0] not in ("+", "-"):
                continue
            if line.startswith(("+++", "---")):
                continue
            content = line[1:].strip()
            m = re.match(r"^([A-Za-z0-9_.\-]+)\s*[:=]", content)
            if m:
                key = m.group(1)
                if key and not key.startswith("#"):
                    keys.add(key)
        return {"config_keys_hint": sorted(keys)}

    def _extract_code_hints(self, diff_text: str) -> dict:
        routes: list[dict] = []
        functions: list[str] = []
        seen_routes: set[tuple] = set()
        seen_funcs: set[str] = set()

        route_re = re.compile(
            r"\.(" + "|".join(self._ROUTE_METHODS) + r")\s*\(\s*\"([^\"]+)\"",
            re.MULTILINE,
        )
        go_func_re = re.compile(r"^func\s+(?:\([^)]+\)\s+)?([A-Za-z][A-Za-z0-9_]*)\s*\(")
        py_func_re = re.compile(r"^def\s+([A-Za-z][A-Za-z0-9_]*)\s*\(")

        for line in diff_text.splitlines():
            if not line.startswith("+") or line.startswith("+++"):
                continue
            content = line[1:]

            for m in route_re.finditer(content):
                key = (m.group(1), m.group(2))
                if key not in seen_routes:
                    seen_routes.add(key)
                    routes.append({"method": m.group(1), "path": m.group(2)})

            stripped = content.lstrip()
            for func_re in (go_func_re, py_func_re):
                m = func_re.match(stripped)
                if m:
                    fn = m.group(1)
                    if fn not in seen_funcs:
                        seen_funcs.add(fn)
                        functions.append(fn)
                    break

        return {"routes_hint": routes, "functions_hint": functions}

    # ── summary ──────────────────────────────────────────────────────────────

    def _build_summary(
        self, raw_changes: list[RawChange], classified: dict[str, list[ClassifiedChange]]
    ) -> ChangeSummary:
        return ChangeSummary(
            total_files=len(raw_changes),
            spec_count=len(classified.get("specs", [])),
            sql_count=len(classified.get("sql", [])),
            config_count=len(classified.get("configs", [])),
            code_count=len(classified.get("code", [])),
            frontend_count=len(classified.get("frontend", [])),
            test_count=len(classified.get("tests", [])),
            other_count=len(classified.get("others", [])),
        )
