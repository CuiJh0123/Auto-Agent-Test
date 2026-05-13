## 1. 项目基础配置

- [x] 1.1 删除 `main.py` 占位文件，创建 `pyproject.toml`（包名 `sdd_agent`，含 CLI 入口 `sdd-agent`）
- [x] 1.2 创建 `requirements.txt`（含 `click`、`pytest`、`python-dotenv`）
- [x] 1.3 创建 `.env.example`，预留 `LLM_API_KEY`、`WORKSPACE_ROOT` 等字段
- [x] 1.4 创建 `configs/sdd_agent.example.yaml` 和 `configs/project_profile.example.yaml` 配置模板

## 2. 目录骨架

- [x] 2.1 创建 `sdd_agent/__init__.py`、`sdd_agent/main.py`、`sdd_agent/app.py`
- [x] 2.2 创建 `sdd_agent/core/__init__.py`
- [x] 2.3 创建 `sdd_agent/agents/__init__.py`
- [x] 2.4 创建 `sdd_agent/triggers/__init__.py`
- [x] 2.5 创建 `sdd_agent/tools/__init__.py`
- [x] 2.6 创建 `sdd_agent/schemas/__init__.py`
- [x] 2.7 创建 `sdd_agent/utils/__init__.py`
- [x] 2.8 创建 `workspace/.gitkeep` 和 `workspace/projects/.gitkeep`
- [x] 2.9 创建 `prompts/` 目录及 7 个占位提示词文件（`onboarding_agent.md` 等）
- [x] 2.10 创建 `docs/architecture.md`、`docs/workflow.md`、`docs/module_contracts.md`

## 3. 核心数据结构：TestRunContext

- [x] 3.1 创建 `sdd_agent/core/context.py`，定义 `TestRunContext` dataclass，包含所有规定字段
- [x] 3.2 `TestRunContext` 构造时自动推导 `project_name`（从 `project_root` basename）、`workspace_root`、`project_workspace`、`context_dir`、`output_dir`
- [x] 3.3 `run_id` 默认值为 `datetime.now().strftime("%Y%m%d_%H%M%S")` 加随机后缀
- [x] 3.4 创建 `sdd_agent/utils/paths.py`，提供路径工具函数

## 4. Agent 框架：BaseAgent / Registry / Orchestrator

- [x] 4.1 创建 `sdd_agent/core/agent_base.py`，定义抽象 `BaseAgent` 类，含 `name`、`description`、`input_schema`、`output_schema` 属性及抽象方法 `run(context) -> dict`
- [x] 4.2 创建 `sdd_agent/core/registry.py`，实现 `Registry` 类，支持 `register(agent)`、`get(name)`、`list_agents()`
- [x] 4.3 创建 `sdd_agent/core/orchestrator.py`，实现顺序 `Orchestrator`，按固定顺序调用 7 个 Agent 并汇总结果

## 5. 7 个 Agent 占位实现

- [x] 5.1 创建 `sdd_agent/agents/onboarding_agent.py`，`run()` 返回 `{"status": "not_implemented", "agent": "OnboardingAgent"}`
- [x] 5.2 创建 `sdd_agent/agents/change_detector_agent.py`，同上占位
- [x] 5.3 创建 `sdd_agent/agents/analyzer_agent.py`，同上占位
- [x] 5.4 创建 `sdd_agent/agents/planner_agent.py`，同上占位
- [x] 5.5 创建 `sdd_agent/agents/generator_agent.py`，同上占位
- [x] 5.6 创建 `sdd_agent/agents/executor_agent.py`，同上占位
- [x] 5.7 创建 `sdd_agent/agents/reporter_agent.py`，同上占位
- [x] 5.8 在 `sdd_agent/agents/__init__.py` 中统一导出所有 Agent

## 6. 触发入口

- [x] 6.1 创建 `sdd_agent/triggers/cli_trigger.py`，使用 `click` 实现 `run --project <path>` 命令：创建 `TestRunContext`、创建 output_dir、调用 Orchestrator、打印结果
- [x] 6.2 创建 `sdd_agent/triggers/ci_trigger.py`，从环境变量构造 `TestRunContext`（`trigger_type="ci"`）
- [x] 6.3 创建 `sdd_agent/triggers/api_trigger.py`，占位函数骨架
- [x] 6.4 在 `sdd_agent/main.py` 或 `sdd_agent/__main__.py` 中接入 CLI，支持 `python -m sdd_agent --help` 和 `python -m sdd_agent run --project <path>`

## 7. 工具类和 Schema 占位

- [x] 7.1 创建 `sdd_agent/utils/json_utils.py` 和 `sdd_agent/utils/logging_utils.py`（基础工具）
- [x] 7.2 创建 `sdd_agent/tools/` 下 6 个占位工具文件（`file_tool.py`、`git_tool.py`、`config_tool.py`、`sql_tool.py`、`code_tool.py`、`report_tool.py`）
- [x] 7.3 创建 `sdd_agent/schemas/` 下 8 个占位 schema 文件（`context_schema.py`、`baseline_schema.py` 等）

## 8. 基础测试

- [x] 8.1 创建 `tests/test_imports.py`：验证所有模块可正常 import
- [x] 8.2 创建 `tests/test_context.py`：验证 `TestRunContext` 路径推导正确（`context_dir`、`output_dir` 等）
- [x] 8.3 创建 `tests/test_registry.py`：验证 Registry 可注册并查询 7 个 Agent
- [x] 8.4 创建 `tests/test_orchestrator.py`：验证 Orchestrator 按顺序调用 7 个 Agent 并返回占位结果

## 9. README

- [x] 9.1 创建 `README.md`，说明项目用途、触发方式、如何运行测试（`pip install -r requirements.txt && pytest`）、当前阶段说明
