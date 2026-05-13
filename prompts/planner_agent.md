# PlannerAgent 提示词
# 职责：根据影响面分析生成测试场景
# TODO：实现 PlannerAgent 业务逻辑时填充完整内容

你正在根据影响面分析设计集成测试场景。

输入：
- 影响面分析：{impact_analysis}
- 项目基线：{baseline}

请生成覆盖以下维度的测试场景：
- 每个受影响能力的主流程（Happy Path）
- 变更逻辑的边界条件和异常情况
- 未变更但存在依赖关系的能力的回归测试

输出：test_scenarios.json
