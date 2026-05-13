## ADDED Requirements

### Requirement: 首次接入时扫描业务项目生成 baseline
OnboardingAgent SHALL 在 `context.context_dir/baseline.json` 不存在时，扫描业务项目的 `openspec/specs/` 目录和 `docs/sql/*.sql` 文件，生成结构化的项目基线并写入 baseline.json。

#### Scenario: 首次接入生成 baseline.json
- **WHEN** 调用 `OnboardingAgent.run(context)` 且 `baseline.json` 不存在
- **THEN** 扫描业务项目，写入 `context.context_dir/baseline.json`，返回 `{"status": "created"}`

#### Scenario: baseline.json 包含能力列表
- **WHEN** 业务项目 `openspec/specs/` 下存在 `qrcode-payment/`、`order-query/` 等子目录
- **THEN** baseline.json 的 `capabilities` 字段包含对应的能力名称和 spec 路径

#### Scenario: baseline.json 包含数据库表结构
- **WHEN** 业务项目 `docs/sql/` 下存在包含 `CREATE TABLE` 语句的 `.sql` 文件
- **THEN** baseline.json 的 `tables` 字段包含表名和字段名列表

### Requirement: 非首次接入时加载已有 baseline
OnboardingAgent SHALL 在 `baseline.json` 已存在时，直接加载并返回，不重复扫描。

#### Scenario: 非首次接入直接加载
- **WHEN** 调用 `OnboardingAgent.run(context)` 且 `baseline.json` 已存在
- **THEN** 返回 `{"status": "loaded"}`，不修改已有 baseline.json，响应速度快

### Requirement: 强制模式下重新扫描覆盖 baseline
OnboardingAgent SHALL 支持 `force=True` 参数，强制重新扫描并覆盖已有 baseline.json。

#### Scenario: 强制模式覆盖已有 baseline
- **WHEN** 调用 `OnboardingAgent.run(context, force=True)` 且 `baseline.json` 已存在
- **THEN** 重新扫描业务项目，覆盖写入 baseline.json，返回 `{"status": "created"}`

### Requirement: spec 目录不存在时优雅降级
OnboardingAgent SHALL 在业务项目没有 `openspec/specs/` 目录时，`capabilities` 返回空列表，不抛出异常。

#### Scenario: spec 目录缺失时正常完成
- **WHEN** 业务项目不存在 `openspec/specs/` 目录
- **THEN** baseline.json 写入成功，`capabilities` 为空列表 `[]`

### Requirement: sql 目录不存在时优雅降级
OnboardingAgent SHALL 在业务项目没有 `docs/sql/` 目录时，`tables` 返回空列表，不抛出异常。

#### Scenario: sql 目录缺失时正常完成
- **WHEN** 业务项目不存在 `docs/sql/` 目录
- **THEN** baseline.json 写入成功，`tables` 为空列表 `[]`
