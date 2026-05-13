## Why

OnboardingAgent 目前是占位实现，无法真正接入业务项目。需要实现其核心逻辑：首次接入时扫描业务项目的 spec 文档和 SQL 建表语句，生成结构化的项目基线（baseline.json），作为后续所有 Agent 的上下文基础。

## What Changes

- 实现 `OnboardingAgent.run()`：判断是首次接入还是已接入，分别走创建或加载两条路径
- 实现 `sdd_agent/tools/file_tool.py`：扫描 `openspec/specs/` 目录，提取能力列表
- 实现 `sdd_agent/tools/sql_tool.py`：解析 `docs/sql/*.sql` 中的 `CREATE TABLE` 语句，提取表名和字段
- 实现 `sdd_agent/schemas/baseline_schema.py`：定义 baseline.json 的数据结构
- 新增 `tests/test_onboarding_agent.py`：验证首次接入创建 baseline、再次接入加载 baseline

## Capabilities

### New Capabilities

- `onboarding-agent`：OnboardingAgent 真实实现，包含首次接入扫描和非首次加载两种行为

### Modified Capabilities

- `agent-pipeline`：OnboardingAgent 从占位升级为真实实现（行为变化，需更新 spec）

## Impact

- 修改 `sdd_agent/agents/onboarding_agent.py`
- 修改 `sdd_agent/tools/file_tool.py`、`sdd_agent/tools/sql_tool.py`
- 修改 `sdd_agent/schemas/baseline_schema.py`
- 新增 `tests/test_onboarding_agent.py`
- 不影响其他 Agent、Orchestrator、触发层
