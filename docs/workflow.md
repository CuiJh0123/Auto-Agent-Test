# 工作流程

## 首次接入

```
sdd-agent onboard --project ../GoPayLite
         │
         ▼
   OnboardingAgent
   ├─ 扫描规范文档（spec）
   ├─ 扫描 SQL 迁移文件
   ├─ 扫描配置文件
   ├─ 扫描代码结构
         │
         ▼
   workspace/projects/GoPayLite/context/
   ├─ baseline.json              （业务能力、接口、数据库表、配置项）
   └─ test_env_template.yaml     （测试环境配置模板）
```

## merge 后的运行流程

```
merge 到 QA 分支
         │
         ▼
GitLab CI 触发 sdd-agent ci --project ../GoPayLite
         │
         ▼
ChangeDetectorAgent  →  changed_files.json
         │
         ▼
AnalyzerAgent        →  impact_analysis.json
         │
         ▼
PlannerAgent         →  test_scenarios.json
         │
         ▼
GeneratorAgent       →  test_data.sql、pytest 测试文件、config_diff.md
         │
         ▼
ExecutorAgent        →  执行 pytest，收集 junit.xml
         │
         ▼
ReporterAgent        →  test_report.md
```
