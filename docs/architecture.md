# 架构设计

## 概述

`sdd-test-agent` 是一个独立的 Python 工具，用于自动化面向 SDD 规范驱动开发的跨项目"开发到 QA 集成测试"完整链路。

## 组件图

```
触发入口（CLI / CI / API）
         │
         ▼
   TestRunContext
         │
         ▼
    Orchestrator（编排器）
         │
    ┌────┴────────────────────────────────────────┐
    │         顺序 Agent 流水线                    │
    │                                             │
    │  OnboardingAgent → ChangeDetectorAgent      │
    │  → AnalyzerAgent → PlannerAgent             │
    │  → GeneratorAgent → ExecutorAgent           │
    │  → ReporterAgent                            │
    └─────────────────────────────────────────────┘
         │
         ▼
  workspace/projects/<项目名>/runs/<运行ID>/
```

## 核心设计原则

- **非侵入**：通过 `--project` 参数读取外部业务项目，不修改业务代码
- **工作区隔离**：所有输出保存至 `workspace/projects/<项目名>/`
- **BaseAgent 契约**：每个 Agent 均实现 `run(context) -> dict` 接口
- **触发方式无关的核心**：CLI / CI / API 均生成统一的 `TestRunContext`，Orchestrator 对触发方式无感知
