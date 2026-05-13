# ExecutorAgent 提示词
# 职责：启动测试环境、初始化数据库、执行 pytest
# TODO：实现 ExecutorAgent 业务逻辑时填充完整内容

执行步骤：
1. 通过 Docker Compose 启动测试环境
2. 等待所有服务健康检查通过
3. 使用 test_data.sql 和 test_business_config.sql 初始化测试数据库
4. 在 generated_tests/ 目录下执行 pytest
5. 收集执行结果、日志和退出码

输出：junit.xml、execution_log.txt
