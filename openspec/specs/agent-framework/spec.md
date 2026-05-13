# agent-framework

## Purpose

提供 SDD 测试 Agent 的统一抽象框架，包括 `BaseAgent` 抽象基类、`Registry` 注册中心和 `Orchestrator` 编排器，支持多 Agent 顺序执行流水线。

## Requirements

### Requirement: BaseAgent 定义统一 Agent 接口
系统 SHALL 提供抽象基类 `BaseAgent`，所有 Agent 必须继承它并实现 `name`、`description`、`input_schema`、`output_schema` 属性以及 `run(context: TestRunContext) -> dict` 方法。

#### Scenario: Agent 继承 BaseAgent 并实现接口
- **WHEN** 一个 Agent 类继承 `BaseAgent` 并实现所有必要属性和 `run()` 方法
- **THEN** 该 Agent 可被实例化，且 `run(context)` 返回一个 `dict`

#### Scenario: 未实现 run() 的 Agent 无法实例化
- **WHEN** 一个类继承 `BaseAgent` 但未实现 `run()` 方法
- **THEN** 实例化时抛出 `TypeError`（抽象方法约束）

### Requirement: Registry 支持注册和查询 Agent
系统 SHALL 提供 `Registry` 类，支持按名称注册 Agent 实例、按名称查找 Agent、列举所有已注册 Agent。

#### Scenario: 注册并查询 Agent
- **WHEN** 调用 `registry.register(agent)` 注册一个 Agent 实例
- **THEN** `registry.get(agent.name)` 返回该 Agent 实例

#### Scenario: 查询未注册的 Agent 返回 None 或抛出异常
- **WHEN** 调用 `registry.get("nonexistent")`
- **THEN** 系统返回 `None` 或抛出 `KeyError`

#### Scenario: list_agents 返回所有已注册 Agent
- **WHEN** 注册了 7 个 Agent 后调用 `registry.list_agents()`
- **THEN** 返回包含 7 个 Agent 名称的列表

### Requirement: Orchestrator 按顺序调用所有已注册 Agent
系统 SHALL 提供 `Orchestrator` 类，按固定顺序依次调用 7 个 Agent 的 `run(context)` 方法，收集每个 Agent 的返回结果并汇总返回。

#### Scenario: 顺序执行并收集结果
- **WHEN** 调用 `orchestrator.run(context)` 且 7 个 Agent 均已注册
- **THEN** 返回一个包含 7 个 Agent 名称和各自结果的字典

#### Scenario: 执行顺序固定
- **WHEN** 调用 `orchestrator.run(context)`
- **THEN** Agent 调用顺序为：onboarding → change_detector → analyzer → planner → generator → executor → reporter
