# sdd-test-agent

一个独立的 SDD 测试 Agent 工具，用于自动化面向 SDD 规范驱动开发项目的"开发到 QA 集成测试"完整链路。

## 功能概述

接入外部业务项目（如 GoPayLite）后，本工具将依次执行：

1. **接入（Onboard）**：扫描规范文档、SQL、配置文件和代码，构建项目基线
2. **变更检测（Change Detection）**：从 merge/commit diff 中识别本次变更
3. **影响面分析（Impact Analysis）**：对照项目基线分析受影响的能力和接口
4. **测试规划（Planning）**：生成测试场景
5. **用例生成（Generation）**：生成测试数据 SQL、配置 diff 和 pytest 集成测试代码
6. **执行（Execution）**：在测试环境中运行集成测试
7. **报告（Reporting）**：生成测试报告

> **当前阶段**：仅包含 Agent 骨架，所有 Agent 返回 `{"status": "not_implemented"}`，后续将逐模块实现业务逻辑。

## 设计原则

- **非侵入**：通过 `--project` 参数读取外部业务项目，不修改业务代码
- **输出隔离**：所有产物保存至 `workspace/projects/<项目名>/`
- **触发方式无关**：CLI、CI、API 三种触发方式统一转换为 `TestRunContext`

## 安装

```bash
pip install -r requirements.txt
pip install -e .
```

## 使用方式

### CLI（命令行）

```bash
# 运行完整流水线（当前为占位）
python -m sdd_agent run --project ../GoPayLite

# 或通过安装后的入口点运行
sdd-agent run --project ../GoPayLite

# 仅执行接入阶段（构建项目基线）
sdd-agent onboard --project ../GoPayLite

# 查看帮助
sdd-agent --help
```

### CI（GitLab）

设置环境变量后执行：

```bash
CI_PROJECT_DIR=/path/to/GoPayLite \
CI_COMMIT_SHA=abc123 \
python -m sdd_agent run --project $CI_PROJECT_DIR
```

## 输出目录结构

```
workspace/
└─ projects/
   └─ <项目名>/
      ├─ context/               # 项目基线（接入阶段产物）
      └─ runs/<运行ID>/         # 每次运行的产物
         ├─ changed_files.json
         ├─ impact_analysis.json
         ├─ test_scenarios.json
         ├─ test_data.sql
         ├─ generated_tests/
         └─ test_report.md
```

## 触发方式

| 类型 | 入口 | 适用场景 |
|---|---|---|
| CLI | `sdd-agent run --project <路径>` | 本地开发、手动触发 |
| CI | 环境变量 | GitLab CI 流水线 |
| API | `triggers/api_trigger.py` | Webhook / API 触发（待实现） |

## Agent 流水线

| Agent | 职责 |
|---|---|
| `OnboardingAgent` | 扫描规范/SQL/配置/代码，构建项目基线 |
| `ChangeDetectorAgent` | 识别本次 merge 变更的文件 |
| `AnalyzerAgent` | 将变更映射到受影响的业务能力 |
| `PlannerAgent` | 生成测试场景 |
| `GeneratorAgent` | 生成测试数据、配置 diff 和 pytest 测试代码 |
| `ExecutorAgent` | 启动测试环境并执行 pytest |
| `ReporterAgent` | 生成测试报告 |

## 运行测试

```bash
pip install -r requirements.txt
pytest
```

骨架阶段所有测试均通过（占位结果已验证）。
