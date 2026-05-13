# 模块接口契约

## BaseAgent

```python
class BaseAgent(ABC):
    name: str                  # snake_case 标识符
    description: str           # 可读的职责说明
    input_schema: dict         # 期望从 context 或上游 Agent 输出中读取的字段
    output_schema: dict        # 本 Agent 写入结果的字段

    @abstractmethod
    def run(self, context: TestRunContext) -> dict:
        ...
```

## TestRunContext

核心字段说明：

| 字段 | 类型 | 说明 |
|---|---|---|
| `project_root` | Path | 外部业务项目的绝对路径 |
| `project_name` | str | 由 `project_root.name` 自动推导 |
| `workspace_root` | Path | `<agent_root>/workspace` |
| `context_dir` | Path | `workspace/projects/<项目名>/context` |
| `output_dir` | Path | `workspace/projects/<项目名>/runs/<运行ID>` |
| `run_id` | str | 唯一运行标识符（基于时间戳生成） |
| `trigger_type` | str | `"cli"` / `"ci"` / `"api"` |

## Orchestrator（编排器）

```python
class Orchestrator:
    def run(self, context: TestRunContext) -> dict:
        # 按固定顺序调用所有 Agent，返回 {agent_name: result}
```

## Registry（注册表）

```python
class Registry:
    def register(self, agent: BaseAgent) -> None: ...
    def get(self, name: str) -> BaseAgent | None: ...
    def list_agents(self) -> list[str]: ...
```
