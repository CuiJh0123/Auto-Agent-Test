# OnboardingAgent 提示词
# 职责：首次接入时构建项目基线
# TODO：实现 OnboardingAgent 业务逻辑时填充完整内容

你正在分析一个软件项目，目标是为集成测试构建项目基线上下文。

请扫描以下路径下的文件：{project_root}

扫描范围：
- SDD 规范文档（openspec/specs/）
- SQL 迁移文件
- 配置文件
- 代码结构

提取并返回：
- 业务能力列表
- API 接口列表
- 数据库表及字段结构
- 配置参数列表

输出格式：结构化 JSON，保存至 context/baseline.json
