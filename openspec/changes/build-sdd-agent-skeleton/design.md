## Context

当前 `sdd-test-agent` 是一个空的 PyCharm Python 项目（只有 `main.py` 占位）。目标是在第一阶段搭建完整的 Agent 化骨架：项目结构、模块接口、类继承体系和最小可验收测试。所有 Agent 的业务逻辑均为占位，不调用真实 LLM、不连数据库、不启动 Docker。

外部业务项目（如 GoPayLite）通过 `--project` 参数传入，工具本身不侵入业务仓库。

## Goals / Non-Goals

**Goals:**
- 建立清晰的目录结构和模块边界，后续按模块逐步实现
- 定义统一的 `BaseAgent` 接口，所有 Agent 遵循相同契约
- 实现 `TestRunContext`，自动推导 workspace 路径
- 实现顺序 `Orchestrator`，串联 7 个 Agent
- 支持 3 种触发入口骨架（CLI / CI / API），统一转为 `TestRunContext`
- 通过基础 `pytest` 验收（import、context 路径、registry、orchestrator）

**Non-Goals:**
- 不实现真实 LLM 调用
- 不实现跨项目依赖分析
- 不连接数据库或启动 Docker
- 不做条件分支编排（首次接入判断等，后续迭代加入）
- 不实现真实的 CI/API 服务

## Decisions

### 决策 1：Agent 采用继承 BaseAgent 的类模式，而非函数式

**选择**：每个 Agent 是一个类，继承 `BaseAgent`，实现 `run(context)` 方法。

**理由**：
- 便于 Registry 按名称注册和查找
- 后续可在 BaseAgent 中统一注入 LLM client、日志、重试逻辑
- 类比 LangChain Agent 模式，便于未来接入

**备选**：函数式（每个 Agent 是一个函数）→ 缺乏统一管理，扩展性差。

### 决策 2：Orchestrator 第一版为纯顺序调用，不做条件分支

**选择**：Orchestrator 按固定顺序调用 7 个 Agent，收集每个 Agent 的返回结果。

**理由**：
- 第一阶段目标是验证 Agent 接口契约，顺序调用已足够
- 首次接入 vs 增量变更的条件分支逻辑，等 Onboarding / ChangeDetector 有真实实现后再加
- 避免过早引入状态机复杂度

**备选**：LangGraph 有向图编排 → 过重，当前阶段不需要。

### 决策 3：TestRunContext 用 dataclass 实现，路径全部在构造时推导

**选择**：`TestRunContext` 是一个 Python `dataclass`，构造时根据 `project_root` 自动推导 `workspace_root`、`context_dir`、`output_dir` 等所有路径。

**理由**：
- 所有路径有统一的来源（`project_root`），避免散落在各处
- dataclass 自带 `__repr__`，便于调试
- 后续三种触发方式都转为同一个 `TestRunContext`，保持一致性

### 决策 4：触发入口统一转换为 TestRunContext

**选择**：CLI / CI / API 三种触发方式各自解析输入，最终都构造出 `TestRunContext` 传给 Orchestrator。

**理由**：
- Orchestrator 和 Agent 对触发方式无感知，便于测试和解耦
- CI 触发从环境变量读取参数，API 触发从请求参数读取，统一转换层

## Risks / Trade-offs

- **顺序流水线无条件分支** → 后续加分支时需要修改 Orchestrator，但改动局部，风险可控
- **BaseAgent.run() 入参只有 context** → 如果 Agent 之间需要传递中间结果，需要约定通过 context 的 metadata 字段传递（后续设计时明确）
- **占位 Agent 无真实逻辑** → 验收测试只能验证接口和路径，无法验证业务正确性，属预期内
