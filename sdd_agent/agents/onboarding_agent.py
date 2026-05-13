from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any
from sdd_agent.core.agent_base import BaseAgent
from sdd_agent.core.context import TestRunContext

class OnboardingAgent(BaseAgent):
    name = "onboarding"
    description = "Build or load project baseline by scanning spec, SQL, config, and code"

    input_schema = {
        "project_root": "Path to external business project"
    }

    output_schema = {
        "status": "created | loaded | failed",
        "context_dir": "Path to project context directory",
        "baseline_manifest": "Path to baseline_manifest.json"
    }

    REQUIRED_BASELINE_FILES = [
        "baseline_manifest.json",
        "project_profile.json",
        "spec_index.json",
        "capability_inventory.json",
        "api_inventory.json",
        "db_schema.json",
        "db_config_inventory.json",
        "config_inventory.json",
        "test_env_template.json",
    ]

    CONFIG_TABLE_KEYWORDS = {
        "appid",
        "app_id",
        "game_id",
        "seller_id",
        "sdkid",
        "sdk_id",
        "channel",
        "config",
        "extra_columns",
        "secret",
        "secret_key",
        "private_key",
        "app_key",
        "access_key",
        "api_key",
        "sign_key",
        "merchant_key",
        "token",
    }

    SENSITIVE_KEYWORDS = {
        "password",
        "passwd",
        "secret",
        "secret_key",
        "private_key",
        "token",
        "app_key",
        "appkey",
        "access_key",
        "accesskey",
        "api_key",
        "apikey",
        "sign_key",
        "signkey",
        "merchant_key",
        "merchantkey",
    }

    ROUTE_METHODS = ["GET", "POST", "PUT", "DELETE", "PATCH"]

    def run(self, context: TestRunContext) -> dict:
        """
        OnboardingAgent 职责：
        1. 校验外部业务项目路径是否存在。
        2. 判断该项目是否已经在 sdd-test-agent 的 workspace 中完成首次接入。
        3. 如果已有完整 baseline，则直接 loaded。
        4. 如果没有完整 baseline，则扫描外部业务项目并创建 baseline。
        注意：
        - project_root 不存在 = 外部业务项目路径错误。
        - context_dir / baseline_manifest.json 不存在 = 项目首次接入。
        """

        if not context.project_root.exists():
            return {
                "status": "failed",
                "agent": self.__class__.__name__,
                "reason": f"external project_root not found: {context.project_root}",
            }

        context.ensure_context_dir()

        force_rebuild = bool(context.metadata.get("force_rebuild_baseline", False))

        if self._baseline_ready(context) and not force_rebuild:
            return {
                "status": "loaded",
                "agent": self.__class__.__name__,
                "project_name": context.project_name,
                "context_dir": str(context.context_dir),
                "baseline_manifest": str(context.context_dir / "baseline_manifest.json"),
                "message": "Existing project baseline loaded.",
            }

        self._build_baseline(context)

        return {
            "status": "created",
            "agent": self.__class__.__name__,
            "project_name": context.project_name,
            "context_dir": str(context.context_dir),
            "baseline_manifest": str(context.context_dir / "baseline_manifest.json"),
            "message": "Project baseline created.",
        }

    def _baseline_ready(self, context: TestRunContext) -> bool:
        """
        判断项目基线是否完整。

        不只判断 workspace/projects/<project_name> 目录是否存在；
        必须判断 context 目录下核心基线文件是否齐全，并且 baseline_manifest.status = ready。
        """

        for file_name in self.REQUIRED_BASELINE_FILES:
            file_path = context.context_dir / file_name
            if not file_path.exists():
                return False

        manifest_path = context.context_dir / "baseline_manifest.json"

        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return False

        if manifest.get("status") != "ready":
            return False

        return True

    def _build_baseline(self, context: TestRunContext) -> None:
        created_at = datetime.now().isoformat(timespec="seconds")

        project_profile = self._build_project_profile(context, created_at)
        spec_index = self._scan_specs(context)
        capability_inventory = self._build_capability_inventory(spec_index)
        api_inventory = self._scan_go_routes(context)
        db_schema = self._scan_sql(context)
        db_config_inventory = self._build_db_config_inventory(db_schema)
        config_inventory = self._scan_configs(context)
        test_env_template = self._build_test_env_template(context)

        self._write_json(context.context_dir / "project_profile.json", project_profile)
        self._write_json(context.context_dir / "spec_index.json", spec_index)
        self._write_json(context.context_dir / "capability_inventory.json", capability_inventory)
        self._write_json(context.context_dir / "api_inventory.json", api_inventory)
        self._write_json(context.context_dir / "db_schema.json", db_schema)
        self._write_json(context.context_dir / "db_config_inventory.json", db_config_inventory)
        self._write_json(context.context_dir / "config_inventory.json", config_inventory)
        self._write_json(context.context_dir / "test_env_template.json", test_env_template)

        summary = {
            "spec_count": len(spec_index.get("items", [])),
            "capability_count": len(capability_inventory.get("capabilities", [])),
            "api_count": len(api_inventory.get("apis", [])),
            "table_count": len(db_schema.get("tables", [])),
            "config_file_count": len(config_inventory.get("config_files", [])),
            "config_table_count": len(db_config_inventory.get("config_tables", [])),
        }

        self._write_json(
            context.context_dir / "baseline_manifest.json",
            {
                "project_name": context.project_name,
                "project_root": str(context.project_root),
                "baseline_version": "v1",
                "status": "ready",
                "created_at": created_at,
                "updated_at": created_at,
                "files": self.REQUIRED_BASELINE_FILES,
                "summary": summary,
            },
        )

    def _build_project_profile(self, context: TestRunContext, created_at: str) -> dict:
        root = context.project_root

        main_directories = []
        for name in ["backend", "frontend", "deploy", "openspec", "scripts", "docs", "config"]:
            if (root / name).exists():
                main_directories.append(name)

        detected_languages = []
        if self._has_file(root, "*.go"):
            detected_languages.append("go")
        if self._has_file(root, "*.py"):
            detected_languages.append("python")
        if self._has_file(root, "*.js") or self._has_file(root, "*.ts"):
            detected_languages.append("javascript/typescript")

        return {
            "project_name": context.project_name,
            "project_root": str(context.project_root),
            "detected_languages": detected_languages,
            "main_directories": main_directories,
            "status": "initialized",
            "created_at": created_at,
        }

    def _scan_specs(self, context: TestRunContext) -> dict:
        root = context.project_root
        items = []

        md_files = []
        for base in ["openspec", "docs"]:
            base_dir = root / base
            if base_dir.exists():
                md_files.extend(base_dir.rglob("*.md"))

        for path in sorted(set(md_files)):
            if self._should_skip_path(path):
                continue

            rel_path = self._rel(path, root)
            text = self._read_text(path)
            title = self._extract_markdown_title(text) or path.stem
            doc_type = self._infer_doc_type(rel_path)
            capability_hint = self._infer_capability_hint(rel_path)

            items.append(
                {
                    "file_path": rel_path,
                    "title": title,
                    "doc_type": doc_type,
                    "capability_hint": capability_hint,
                    "size_bytes": path.stat().st_size,
                }
            )

        return {
            "items": items,
            "note": "Rule-based scanner for openspec/**/*.md and docs/**/*.md.",
        }

    def _build_capability_inventory(self, spec_index: dict) -> dict:
        capability_map: dict[str, dict[str, Any]] = {}

        for item in spec_index.get("items", []):
            capability = item.get("capability_hint")
            if not capability:
                continue

            if capability not in capability_map:
                capability_map[capability] = {
                    "name": capability,
                    "sources": [],
                    "confidence": "rule_based",
                }

            capability_map[capability]["sources"].append(item.get("file_path"))

        return {
            "capabilities": list(capability_map.values()),
            "note": "Capabilities are inferred only from openspec/specs/<capability>/ paths.",
        }

    def _scan_sql(self, context: TestRunContext) -> dict:
        root = context.project_root
        sql_files = []

        for base in ["deploy", "scripts", "docs"]:
            base_dir = root / base
            if base_dir.exists():
                sql_files.extend(base_dir.rglob("*.sql"))

        for path in root.rglob("*.sql"):
            if self._should_skip_path(path):
                continue

            if "database" in [part.lower() for part in path.parts]:
                sql_files.append(path)

        tables = []
        for path in sorted(set(sql_files)):
            sql_text = self._read_text(path)
            rel_path = self._rel(path, root)

            for table in self._extract_create_tables(sql_text):
                table["source_file"] = rel_path
                tables.append(table)

        return {
            "tables": tables,
            "note": "Rule-based SQL scanner. It supports common CREATE TABLE statements and database.table syntax.",
        }

    def _build_db_config_inventory(self, db_schema: dict) -> dict:
        config_tables = []

        for table in db_schema.get("tables", []):
            table_name = table.get("table_name", "")
            fields = table.get("fields", [])

            haystack = " ".join([table_name] + fields).lower()
            matched_keywords = sorted(
                keyword for keyword in self.CONFIG_TABLE_KEYWORDS
                if keyword in haystack
            )

            sensitive_fields = [
                field for field in fields
                if self._is_sensitive_key(field)
            ]

            if matched_keywords:
                config_tables.append(
                    {
                        "table_name": table_name,
                        "source_file": table.get("source_file", ""),
                        "matched_keywords": matched_keywords,
                        "sensitive_fields": sensitive_fields,
                    }
                )

        return {
            "config_tables": config_tables,
            "note": "Business config tables are inferred by matching table/field names against payment/config keywords.",
        }

    def _scan_configs(self, context: TestRunContext) -> dict:
        root = context.project_root
        candidates = []

        for path in root.rglob("*"):
            if not path.is_file():
                continue

            if self._should_skip_path(path):
                continue

            if self._is_config_candidate(path):
                candidates.append(path)

        config_files = []
        for path in sorted(set(candidates)):
            rel_path = self._rel(path, root)
            items = self._parse_config_items(path)

            config_files.append(
                {
                    "file_path": rel_path,
                    "format": self._infer_config_format(path),
                    "items": items,
                }
            )

        return {
            "config_files": config_files,
            "note": "Config scanner supports yaml/yml/toml/json/env with key flattening and sensitive value masking.",
        }

    def _scan_go_routes(self, context: TestRunContext) -> dict:
        root = context.project_root
        backend_dir = root / "backend"
        go_files = []

        if backend_dir.exists():
            go_files.extend(backend_dir.rglob("*.go"))
        else:
            go_files.extend(root.rglob("*.go"))

        apis = []

        route_pattern = re.compile(
            rf"\.({'|'.join(self.ROUTE_METHODS)})\s*\(\s*\"([^\"]+)\"\s*(?:,\s*([A-Za-z0-9_\.]+))?",
            re.MULTILINE,
        )

        for path in sorted(set(go_files)):
            if self._should_skip_path(path):
                continue

            text = self._read_text(path)
            rel_path = self._rel(path, root)

            for match in route_pattern.finditer(text):
                method = match.group(1)
                route_path = match.group(2)
                handler = match.group(3) or ""

                apis.append(
                    {
                        "method": method,
                        "path": route_path,
                        "source_file": rel_path,
                        "handler": handler,
                    }
                )

        return {
            "apis": apis,
            "note": "Current route scanner supports direct Gin route declarations only. Group route prefix resolution is not implemented yet.",
        }

    def _build_test_env_template(self, context: TestRunContext) -> dict:
        return {
            "env": context.env,
            "database": {
                "host": "${QA_DB_HOST}",
                "user": "${QA_DB_USER}",
                "password": "${QA_DB_PASSWORD}",
                "database": "${QA_DB_NAME}",
            },
            "backend": {
                "base_url": "${QA_BACKEND_BASE_URL}",
            },
            "business_config": {
                "appid": "${TEST_APPID}",
                "seller_id": "${TEST_SELLER_ID}",
                "game_id": "${TEST_GAME_ID}",
                "channel": "netease",
            },
        }

    def _extract_create_tables(self, sql_text: str) -> list[dict]:
        """
        解析 CREATE TABLE 语句。

        相比单纯正则：
        - 支持字段类型里的括号，例如 decimal(10,2)、varchar(64)
        - 支持库名前缀，例如 `sdkdb`.`SDKPayConfig`
        - 支持多行 CREATE TABLE
        """

        tables = []

        create_re = re.compile(
            r"CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?"
            r"(?:[`\"]?[A-Za-z0-9_]+[`\"]?\.)?"
            r"[`\"]?([A-Za-z0-9_]+)[`\"]?\s*\(",
            re.IGNORECASE,
        )

        for match in create_re.finditer(sql_text):
            table_name = match.group(1)
            open_paren_index = match.end() - 1
            close_paren_index = self._find_matching_paren(sql_text, open_paren_index)

            if close_paren_index == -1:
                continue

            statement_end = sql_text.find(";", close_paren_index)
            if statement_end == -1:
                statement_end = close_paren_index + 1
            else:
                statement_end += 1

            body = sql_text[open_paren_index + 1:close_paren_index]
            raw_create_table = sql_text[match.start():statement_end].strip()
            field_defs = self._split_sql_definitions(body)

            fields = []
            for field_def in field_defs:
                field_def = field_def.strip()
                if not field_def:
                    continue

                if self._is_sql_constraint_line(field_def):
                    continue

                field_match = re.match(r"[`\"]?([A-Za-z0-9_]+)[`\"]?\s+", field_def)
                if field_match:
                    fields.append(field_match.group(1))

            tables.append(
                {
                    "table_name": table_name,
                    "fields": fields,
                    "raw_create_table": raw_create_table,
                }
            )

        return tables

    def _find_matching_paren(self, text: str, open_index: int) -> int:
        depth = 0
        in_single_quote = False
        in_double_quote = False
        escaped = False

        for index in range(open_index, len(text)):
            char = text[index]

            if escaped:
                escaped = False
                continue

            if char == "\\":
                escaped = True
                continue

            if char == "'" and not in_double_quote:
                in_single_quote = not in_single_quote
                continue

            if char == '"' and not in_single_quote:
                in_double_quote = not in_double_quote
                continue

            if in_single_quote or in_double_quote:
                continue

            if char == "(":
                depth += 1
            elif char == ")":
                depth -= 1
                if depth == 0:
                    return index

        return -1

    def _split_sql_definitions(self, body: str) -> list[str]:
        definitions = []
        start = 0
        depth = 0
        in_single_quote = False
        in_double_quote = False
        escaped = False

        for index, char in enumerate(body):
            if escaped:
                escaped = False
                continue

            if char == "\\":
                escaped = True
                continue

            if char == "'" and not in_double_quote:
                in_single_quote = not in_single_quote
                continue

            if char == '"' and not in_single_quote:
                in_double_quote = not in_double_quote
                continue

            if in_single_quote or in_double_quote:
                continue

            if char == "(":
                depth += 1
            elif char == ")":
                depth -= 1
            elif char == "," and depth == 0:
                definitions.append(body[start:index].strip())
                start = index + 1

        tail = body[start:].strip()
        if tail:
            definitions.append(tail)

        return definitions

    def _is_sql_constraint_line(self, line: str) -> bool:
        return bool(
            re.match(
                r"^\s*(PRIMARY\s+KEY|UNIQUE(\s+KEY)?|KEY\s+|INDEX\s+|CONSTRAINT\s+|FOREIGN\s+KEY|CHECK\s+)",
                line,
                re.IGNORECASE,
            )
        )

    def _parse_config_items(self, path: Path) -> list[dict]:
        fmt = self._infer_config_format(path)
        text = self._read_text(path)

        if not text.strip():
            return []

        try:
            if fmt in {"yaml", "yml"}:
                parsed = self._parse_yaml(text)
            elif fmt == "json":
                parsed = json.loads(text)
            elif fmt == "toml":
                parsed = self._parse_toml(text)
            elif fmt == "env":
                parsed = self._parse_env(text)
            else:
                parsed = {}
        except Exception as exc:
            return [
                {
                    "key": "__parse_error__",
                    "value_type": "unknown",
                    "sensitive": False,
                    "value_preview": f"failed to parse config file: {exc.__class__.__name__}",
                }
            ]

        if not isinstance(parsed, dict):
            return []

        flattened = self._flatten_dict(parsed)

        items = []
        for key, value in flattened.items():
            sensitive = self._is_sensitive_key(key)
            items.append(
                {
                    "key": key,
                    "value_type": type(value).__name__,
                    "sensitive": sensitive,
                    "value_preview": "***MASKED***" if sensitive else self._preview_value(value),
                }
            )

        return items

    def _parse_yaml(self, text: str) -> dict:
        try:
            import yaml  # type: ignore
        except ImportError:
            return {"__parse_warning__": "PyYAML is not installed"}

        data = yaml.safe_load(text)
        return data if isinstance(data, dict) else {}

    def _parse_toml(self, text: str) -> dict:
        try:
            import tomllib  # Python 3.11+
        except ImportError:
            try:
                import tomli as tomllib  # type: ignore
            except ImportError:
                return {"__parse_warning__": "tomli is not installed"}

        data = tomllib.loads(text)
        return data if isinstance(data, dict) else {}

    def _parse_env(self, text: str) -> dict:
        data = {}

        for line in text.splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue

            key, value = line.split("=", 1)
            data[key.strip()] = value.strip().strip("\"'")

        return data

    def _flatten_dict(self, data: dict, prefix: str = "") -> dict:
        result = {}

        for key, value in data.items():
            full_key = f"{prefix}.{key}" if prefix else str(key)

            if isinstance(value, dict):
                result.update(self._flatten_dict(value, full_key))
            else:
                result[full_key] = value

        return result

    def _extract_markdown_title(self, text: str) -> str:
        for line in text.splitlines():
            line = line.strip()
            if line.startswith("#"):
                return line.lstrip("#").strip()
        return ""

    def _infer_doc_type(self, rel_path: str) -> str:
        normalized = rel_path.replace("\\", "/").lower()

        if "/specs/" in normalized or normalized.endswith("/spec.md"):
            return "spec"
        if "proposal.md" in normalized:
            return "proposal"
        if "design.md" in normalized:
            return "design"
        if "tasks.md" in normalized:
            return "tasks"

        return "unknown"

    def _infer_capability_hint(self, rel_path: str) -> str:
        normalized = rel_path.replace("\\", "/")
        parts = normalized.split("/")

        if "specs" in parts:
            idx = parts.index("specs")

            # 只把 openspec/specs/<capability>/ 视为稳定能力。
            # openspec/changes/**/specs/** 属于变更草稿，不作为项目已有能力。
            if "changes" in parts[:idx] or "archive" in parts[:idx]:
                return ""

            if idx + 1 < len(parts):
                return parts[idx + 1]

        return ""

    def _infer_config_format(self, path: Path) -> str:
        name = path.name.lower()
        suffix = path.suffix.lower()

        if name in {".env", ".env.example"} or suffix == ".env":
            return "env"
        if suffix in {".yaml", ".yml"}:
            return suffix.lstrip(".")
        if suffix == ".toml":
            return "toml"
        if suffix == ".json":
            return "json"

        return "unknown"

    def _is_config_candidate(self, path: Path) -> bool:
        name = path.name.lower()
        suffix = path.suffix.lower()
        parts = [part.lower() for part in path.parts]

        if name in {".env", ".env.example"}:
            return True

        if suffix in {".yaml", ".yml", ".toml"}:
            return True

        if suffix == ".json":
            # JSON 文件噪声很大，只收敛到更像配置的 JSON。
            if "config" in name or "settings" in name:
                return True
            if any(part in {"config", "configs", "deploy", "deployment"} for part in parts):
                return True
            return False

        if suffix == ".env":
            return True

        return False

    def _is_sensitive_key(self, key: str) -> bool:
        key_lower = key.lower()

        if any(keyword in key_lower for keyword in self.SENSITIVE_KEYWORDS):
            return True

        parts = re.split(r"[.\-_/]", key_lower)

        if "key" in parts and any(
            prefix in parts
            for prefix in ["private", "secret", "access", "api", "app", "sign", "merchant"]
        ):
            return True

        return False

    def _preview_value(self, value: Any) -> str:
        text = str(value)
        if len(text) > 80:
            return text[:77] + "..."
        return text

    def _should_skip_path(self, path: Path) -> bool:
        parts = {part.lower() for part in path.parts}
        return bool(
            parts
            & {
                ".git",
                ".idea",
                ".vscode",
                ".sdd-agent",
                "workspace",
                "node_modules",
                ".venv",
                "venv",
                "__pycache__",
                "dist",
                "build",
                "target",
                "coverage",
                ".pytest_cache",
                ".mypy_cache",
            }
        )

    def _has_file(self, root: Path, pattern: str) -> bool:
        for path in root.rglob(pattern):
            if not self._should_skip_path(path):
                return True
        return False

    def _read_text(self, path: Path) -> str:
        try:
            return path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            return path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            return ""

    def _rel(self, path: Path, root: Path) -> str:
        try:
            return str(path.relative_to(root)).replace("\\", "/")
        except ValueError:
            return str(path).replace("\\", "/")

    @staticmethod
    def _write_json(path: Path, data: dict[str, Any]) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps(data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )