# test-run-context

## Purpose

提供 `TestRunContext` dataclass，封装单次测试运行所需的全部路径、元数据和运行时信息，支持从 `project_root` 自动推导 workspace 路径并自动生成 `run_id`。

## Requirements

### Requirement: TestRunContext 封装运行时路径和元数据
系统 SHALL 提供 `TestRunContext` dataclass，根据 `project_root` 自动推导所有 workspace 路径，并持有运行所需的全部上下文字段。

#### Scenario: 从 project_root 创建 context 并验证路径
- **WHEN** 以 `project_root="../GoPayLite"` 创建 `TestRunContext`
- **THEN** `project_name` 自动推导为 `GoPayLite`，`workspace_root` 为 `<agent_root>/workspace`，`context_dir` 为 `workspace/projects/GoPayLite/context`，`output_dir` 为 `workspace/projects/GoPayLite/runs/<run_id>`

#### Scenario: run_id 自动生成
- **WHEN** 不传入 `run_id` 创建 `TestRunContext`
- **THEN** `run_id` 自动生成为基于时间戳的唯一字符串

### Requirement: TestRunContext 包含必要字段
`TestRunContext` SHALL 包含以下字段：`project_root`、`project_name`、`repo_url`、`branch`、`base_sha`、`head_sha`、`env`、`trigger_type`、`agent_root`、`workspace_root`、`project_workspace`、`context_dir`、`output_dir`、`config_path`、`run_id`、`metadata`。

#### Scenario: 所有必要字段可访问
- **WHEN** 创建一个 `TestRunContext` 实例
- **THEN** 上述所有字段均可访问，且路径类字段均为字符串或 `Path` 类型

### Requirement: run 命令创建 output_dir
系统 SHALL 在运行开始时自动创建 `output_dir` 对应的目录（若不存在）。

#### Scenario: output_dir 自动创建
- **WHEN** 执行 `sdd-agent run --project ../GoPayLite`
- **THEN** `workspace/projects/GoPayLite/runs/<run_id>/` 目录被创建
