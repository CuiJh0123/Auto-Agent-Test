## Context

OnboardingAgent 当前是占位实现，`run()` 直接返回 `{"status": "not_implemented"}`。目标是实现真实的首次接入逻辑：扫描业务项目（如 GoPayLite-master）的 spec 文档和 SQL 建表语句，生成 `baseline.json` 保存到 `workspace/projects/<name>/context/`。

业务项目约定的扫描路径：
- `openspec/specs/*/` → 每个子目录名即为一个能力名称
- `docs/sql/*.sql` → 包含 `CREATE TABLE` 建表语句

## Goals / Non-Goals

**Goals:**
- 首次接入：扫描 spec 目录和 SQL 文件，生成 baseline.json
- 非首次接入：检测到 baseline.json 已存在，直接加载返回，不重复扫描
- `sdd-agent onboard` 命令：强制重新扫描并覆盖写入（忽略已有 baseline）
- 提取内容：能力列表（capability name + spec 路径）、数据库表结构（表名 + 字段名）

**Non-Goals:**
- 不解析 spec 文件的内部内容（只用目录名作为能力名，不读 md 正文）
- 不解析 SQL 字段类型、注释、索引等（只提取字段名）
- 不扫描代码文件（handler、service 等留给后续版本）
- 不调用 LLM

## Decisions

### 决策 1：首次判断依据是 baseline.json 是否存在

`context.context_dir / "baseline.json"` 存在 → 已接入；不存在 → 首次接入。

简单可靠，不需要额外的状态文件或数据库。

### 决策 2：spec 能力提取只用目录名，不解析文件内容

`openspec/specs/` 下每个子目录名就是一个 capability name（如 `qrcode-payment`），同时记录 spec 文件的相对路径。

原因：第一版目标是建立结构索引，语义理解留给后续 LLM 增强阶段。

### 决策 3：SQL 解析用正则提取表名和字段名

用正则匹配 `CREATE TABLE` 语句，提取表名和括号内的字段名（第一个单词）。不引入 sqlparse 等外部库，保持零额外依赖。

### 决策 4：`onboard` 命令通过 `force=True` 参数区分强制模式

`OnboardingAgent.run(context, force=False)`，CLI 的 `onboard` 子命令传入 `force=True`，跳过存在性检查直接重新扫描。

## Risks / Trade-offs

- **SQL 正则解析脆弱** → 仅针对标准 `CREATE TABLE` 语法，GoPayLite 的 SQL 格式固定，可控；后续可升级为 sqlparse
- **spec 目录结构变化会导致能力列表不准** → 约定业务项目必须遵循 `openspec/specs/<name>/spec.md` 结构，文档中说明
