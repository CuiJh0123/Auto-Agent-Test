# GeneratorAgent 提示词
# 职责：生成测试数据、业务配置 SQL、配置 diff 和 pytest 测试代码
# TODO：实现 GeneratorAgent 业务逻辑时填充完整内容

你正在生成集成测试所需的各类产物。

输入：
- 测试场景：{test_scenarios}
- 项目基线：{baseline}

请生成以下产物：
1. test_data.sql — 业务测试数据的 INSERT 语句
2. test_business_config.sql — 业务配置数据（如 appid、game_id、支付渠道配置）
3. config.test.yaml — 测试环境配置文件
4. config_diff.md — 生产环境与测试环境配置的差异说明
5. generated_tests/*.py — pytest 集成测试文件

每个测试文件需遵循 pytest 规范，测试函数命名清晰、语义明确。
