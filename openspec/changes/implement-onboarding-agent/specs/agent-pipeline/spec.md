## MODIFIED Requirements

### Requirement: 7 个 Agent 均有占位实现
系统 SHALL 提供 7 个 Agent 类，每个继承 `BaseAgent`。其中 OnboardingAgent 的 `run()` 方法已实现真实业务逻辑，不再返回占位结果；其余 6 个 Agent 的 `run()` 方法仍返回占位结果。

#### Scenario: OnboardingAgent 返回真实结果
- **WHEN** 调用 `OnboardingAgent.run(context)`
- **THEN** 返回 `{"status": "created"}` 或 `{"status": "loaded"}`，不再返回 `{"status": "not_implemented"}`

#### Scenario: 其余 6 个 Agent 仍返回占位结果
- **WHEN** 调用 ChangeDetectorAgent、AnalyzerAgent 等其余 6 个 Agent 的 `run(context)`
- **THEN** 仍返回 `{"status": "not_implemented", "agent": "<AgentName>"}`
