## 1. baseline_schema 数据结构

- [ ] 1.1 重写 `sdd_agent/schemas/baseline_schema.py`：用 dataclass 定义 `CapabilityInfo`（name、spec_path）、`TableInfo`（table、columns）、`BaselineSchema`（project_name、scanned_at、capabilities、tables）
- [ ] 1.2 为 `BaselineSchema` 添加 `to_dict()` 和 `from_dict()` 方法，支持与 JSON 互转

## 2. file_tool 扫描 spec 目录

- [ ] 2.1 实现 `sdd_agent/tools/file_tool.py` 中的 `scan_spec_capabilities(project_root: Path) -> list[dict]`：遍历 `openspec/specs/` 子目录，提取目录名和 spec.md 相对路径；目录不存在时返回空列表

## 3. sql_tool 解析建表语句

- [ ] 3.1 实现 `sdd_agent/tools/sql_tool.py` 中的 `parse_create_tables(project_root: Path) -> list[dict]`：扫描 `docs/sql/*.sql`，用正则提取每个 `CREATE TABLE` 的表名和字段名列表；目录不存在时返回空列表
- [ ] 3.2 正则要求：能正确处理字段行缩进、逗号、PRIMARY KEY / INDEX 等非字段行的排除

## 4. OnboardingAgent 核心实现

- [ ] 4.1 重写 `sdd_agent/agents/onboarding_agent.py` 的 `run(context, force=False)` 方法
- [ ] 4.2 实现首次接入路径：调用 `scan_spec_capabilities` + `parse_create_tables`，组装 `BaselineSchema`，调用 `write_json` 写入 `context.context_dir/baseline.json`，返回 `{"status": "created", "baseline_path": ...}`
- [ ] 4.3 实现非首次接入路径：`baseline.json` 存在且 `force=False` 时，调用 `read_json` 加载，返回 `{"status": "loaded", "baseline_path": ...}`
- [ ] 4.4 实现强制模式：`force=True` 时跳过存在性检查，直接重新扫描并覆盖写入

## 5. CLI 强制接入命令

- [ ] 5.1 修改 `sdd_agent/app.py` 中的 `onboard` 命令：传入 `force=True` 调用 OnboardingAgent

## 6. 测试

- [ ] 6.1 新增 `tests/test_onboarding_agent.py`：使用 `tmp_path` 模拟业务项目目录，构造 spec 和 sql 文件，验证首次接入生成 baseline.json 且内容正确
- [ ] 6.2 测试非首次接入：baseline.json 已存在时返回 `{"status": "loaded"}` 且文件未被修改
- [ ] 6.3 测试强制模式：`force=True` 时重新写入 baseline.json
- [ ] 6.4 测试降级场景：spec 目录不存在时 capabilities 为空；sql 目录不存在时 tables 为空
- [ ] 6.5 运行 `pytest` 确认全部测试通过（含原有 17 个测试）
