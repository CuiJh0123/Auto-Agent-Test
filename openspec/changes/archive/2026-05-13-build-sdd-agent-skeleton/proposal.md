## Why

`sdd-test-agent` 是一个面向 SDD 规范驱动开发的独立测试工具，目标是自动化"开发到 QA 集成测试"的完整链路。当前项目只有 PyCharm 初始模板，需要先搭建可运行的 Agent 化骨架，为后续逐模块实现业务逻辑打下基础。

## What Changes

- 新建独立 Python 项目结构，含 `sdd_agent/` 核心包、`configs/`、`prompts/`、`workspace/`、`tests/` 等目录
- 实现 7 个 Agent 占位类（继承 BaseAgent），每个只返回 `{"status": "not_implemented"}` 占位结果
- 实现 `TestRunContext`：根据 `--project` 参数自动推导所有 workspace 路径
- 实现 `Orchestrator`：按顺序调用 7 个 Agent 并收集占位结果
- 实现 `Registry`：注册和查询所有 Agent
- 实现 3 种触发入口骨架（CLI / CI / API），统一转换为 `TestRunContext`
- 提供基础测试（import 检验、context 路径验证、registry 注册、orchestrator 顺序调用）
- **不调用真实 LLM、不连数据库、不启动 Docker、不执行 pytest 集成测试**

## Capabilities

### New Capabilities

- `agent-framework`: BaseAgent 抽象基类、Registry 注册表、Orchestrator 顺序编排器
- `test-run-context`: TestRunContext 数据类，管理业务项目路径与 workspace 路径推导
- `agent-pipeline`: 7 个 Agent 占位实现（Onboarding / ChangeDetector / Analyzer / Planner / Generator / Executor / Reporter）
- `trigger-interface`: CLI / CI / API 三种触发入口骨架，统一输出 TestRunContext

### Modified Capabilities

## Impact

- 新增整个 `sdd_agent/` Python 包，替换 PyCharm 默认的 `main.py`
- 新增 `pyproject.toml`、`requirements.txt`、`.env.example` 项目配置
- 新增 `tests/` 目录，支持 `pytest` 基础验收
- 不涉及任何外部业务项目（GoPayLite 等）的代码修改
