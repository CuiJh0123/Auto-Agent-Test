# trigger-interface

## Purpose

提供 SDD 测试 Agent 的多种触发入口，包括 CLI 触发（`python -m sdd_agent`）、CI 环境变量触发（`CITrigger`）和 API 触发占位模块，统一构造 `TestRunContext` 并启动 Orchestrator。

## Requirements

### Requirement: CLI 触发入口支持 onboard / run / ci 子命令
系统 SHALL 提供 CLI 入口（`python -m sdd_agent`），支持 `--help`，并支持 `run --project <path>` 子命令；`run` 命令 SHALL 创建 `TestRunContext`、创建 output_dir、调用 Orchestrator 并打印各 Agent 的占位结果。

#### Scenario: run 命令执行并输出结果
- **WHEN** 执行 `python -m sdd_agent run --project ../GoPayLite`
- **THEN** 程序创建 `workspace/projects/GoPayLite/runs/<run_id>/`，调用 Orchestrator，将 7 个 Agent 的占位结果打印到控制台，退出码为 0

#### Scenario: --help 正常输出
- **WHEN** 执行 `python -m sdd_agent --help`
- **THEN** 输出可用命令说明，退出码为 0

### Requirement: CI 触发从环境变量构造 TestRunContext
系统 SHALL 提供 `CITrigger`，从环境变量（如 `CI_PROJECT_DIR`、`CI_COMMIT_SHA` 等）构造 `TestRunContext`。

#### Scenario: 从环境变量构造 context
- **WHEN** 设置相关环境变量后调用 `CITrigger.build_context()`
- **THEN** 返回有效的 `TestRunContext`，`trigger_type` 为 `"ci"`

### Requirement: API 触发保留占位模块
系统 SHALL 提供 `api_trigger.py` 占位文件，包含从请求参数构造 `TestRunContext` 的函数骨架（当前不启动真实服务）。

#### Scenario: api_trigger 模块可导入
- **WHEN** 执行 `from sdd_agent.triggers import api_trigger`
- **THEN** 导入成功，无异常
