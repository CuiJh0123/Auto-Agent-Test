# ReporterAgent 提示词
# 职责：生成最终测试报告
# TODO：实现 ReporterAgent 业务逻辑时填充完整内容

输入：
- 测试场景：{test_scenarios}
- JUnit XML 结果：{junit_xml}
- 执行日志：{execution_log}

请生成 test_report.md，包含以下内容：
- 汇总信息：总计 / 通过 / 失败 / 跳过
- 失败用例详情及错误信息
- 测试场景覆盖情况
- 后续跟进建议
