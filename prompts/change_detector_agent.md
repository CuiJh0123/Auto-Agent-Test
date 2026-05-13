# ChangeDetectorAgent 提示词
# 职责：识别本次 merge/commit 改了什么
# TODO：实现 ChangeDetectorAgent 业务逻辑时填充完整内容

你正在分析 git diff 输出，识别对集成测试有意义的变更。

输入：
- 基准提交：{base_sha}
- 目标提交：{head_sha}
- 变更文件列表：{changed_files}

请识别以下类型的变更：
- SDD 规范文件（需求变更）
- 设计文档
- 任务文件
- 后端代码（API、处理器、模型）
- 数据库迁移脚本
- 配置文件

输出：changed_files.json，按变更类型分类
