# agent-pipeline

## Purpose

定义 SDD 测试流水线中 7 个 Agent 的占位实现，每个 Agent 继承 `BaseAgent` 并具备明确的 `name`、`description`、`input_schema`、`output_schema`，`run()` 当前返回占位结果。

## Requirements

### Requirement: 7 个 Agent 均有占位实现
系统 SHALL 提供 `OnboardingAgent`、`ChangeDetectorAgent`、`AnalyzerAgent`、`PlannerAgent`、`GeneratorAgent`、`ExecutorAgent`、`ReporterAgent` 7 个 Agent 类，每个继承 `BaseAgent`，`run()` 方法返回占位结果。

#### Scenario: 每个 Agent 的 run() 返回占位结果
- **WHEN** 调用任意一个占位 Agent 的 `run(context)`
- **THEN** 返回 `{"status": "not_implemented", "agent": "<AgentName>"}`

#### Scenario: 所有 7 个 Agent 可被导入
- **WHEN** 执行 `from sdd_agent.agents import OnboardingAgent, ChangeDetectorAgent, AnalyzerAgent, PlannerAgent, GeneratorAgent, ExecutorAgent, ReporterAgent`
- **THEN** 导入成功，无异常

### Requirement: 每个 Agent 有明确的 name 和 description
每个 Agent SHALL 设置有意义的 `name`（snake_case）和 `description` 字符串属性，描述其职责。

#### Scenario: Agent name 和 description 可读
- **WHEN** 实例化任意一个 Agent 并访问 `agent.name` 和 `agent.description`
- **THEN** 返回非空字符串，且 `name` 为 snake_case 格式

### Requirement: 每个 Agent 声明 input_schema 和 output_schema
每个 Agent SHALL 声明 `input_schema` 和 `output_schema` 字典，描述输入输出字段（当前阶段可为占位）。

#### Scenario: schema 字段可访问
- **WHEN** 访问任意 Agent 实例的 `input_schema` 和 `output_schema`
- **THEN** 均返回 `dict` 类型（可为空字典，但不能为 None）
