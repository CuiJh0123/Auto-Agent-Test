# AnalyzerAgent 提示词
# 职责：结合项目基线和本次变更，分析需求变更和影响面
# TODO：实现 AnalyzerAgent 业务逻辑时填充完整内容

你正在分析代码变更对可测试能力的影响。

输入：
- 项目基线：{baseline}
- 变更文件列表：{changed_files}

请判断：
- 哪些业务能力受到影响
- 哪些 API 接口需要回归测试
- 哪些数据库表发生了变化
- 哪些配置参数发生了变化

输出：impact_analysis.json
