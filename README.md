# DecisionFlow Helpdesk

一个用于学习 **LangChain 1.x Agent 核心体系**的企业 IT 服务台项目。

这个项目刻意选择了容易理解的业务：

> 员工遇到 VPN、邮箱、Wi-Fi 或账号问题后，可以向 Agent 求助。
> Agent 自己判断是否查询服务状态、搜索知识库，或者在员工确认后创建 IT 工单。

项目只包含 Python 后端和终端入口，不包含前端、HTTP API、数据库部署和 Docker。

---

## 1. 项目要解决什么问题

用户可能输入：

```text
VPN 一直连接超时，我现在应该怎么办？
```

Agent 的处理流程是：

```text
员工消息
  ↓
模型理解问题
  ↓
决定是否调用 check_service_status
  ↓
决定是否调用 search_knowledge_base
  ↓
读取工具结果
  ↓
生成排障建议
  ↓
如果员工要求创建工单
  ↓
Human-in-the-loop 暂停并等待确认
  ↓
批准后调用 create_support_ticket
```

这条业务链可以自然学习 LangChain 1.x 的主要知识：

- Chat Model
- Messages
- Tools 与 Tool Calling
- `create_agent`
- Agent Loop
- Runtime Context
- Short-term Memory
- Long-term Store
- Middleware
- Human-in-the-loop
- Runnable 的 `invoke`

RAG、Multi-agent 和直接编写 LangGraph 暂时不放进第一版。

---

## 2. 为什么选择 IT 服务台

IT 服务台同时满足两个条件：

1. 业务容易理解。
2. 具备真实企业流程。

每个 LangChain 能力都有清楚的业务含义：

| LangChain 能力 | 项目中的作用 |
|---|---|
| Model | 理解员工问题并决定下一步 |
| Message | 保存员工、模型和工具之间的对话 |
| Tool | 查询状态、搜索知识库、创建工单 |
| Context | 提供可信的员工编号和部门 |
| Checkpointer | 保存同一个会话的消息历史 |
| Store | 保存当前进程内创建的工单 |
| Middleware | 动态 Prompt、工具次数限制、人工确认 |
| HITL | 创建工单前暂停并等待员工批准 |

---

## 3. 项目结构

```text
decision-flow/
├── backend/
│   └── app/
│       ├── agents/
│       │   └── helpdesk_agent.py
│       ├── core/
│       │   ├── config.py
│       │   ├── exceptions.py
│       │   └── logging.py
│       ├── data/
│       │   ├── knowledge_base.json
│       │   └── service_status.json
│       ├── middleware/
│       │   └── helpdesk_prompt.py
│       ├── models/
│       │   └── chat.py
│       ├── schemas/
│       │   └── helpdesk_context.py
│       ├── tools/
│       │   ├── check_service_status.py
│       │   ├── create_support_ticket.py
│       │   ├── list_my_tickets.py
│       │   └── search_knowledge_base.py
│       ├── cli.py
│       └── main.py
├── .env.example
├── pyproject.toml
└── uv.lock
```

推荐阅读顺序：

1. `schemas/helpdesk_context.py`
2. `tools/check_service_status.py`
3. `tools/search_knowledge_base.py`
4. `tools/create_support_ticket.py`
5. `middleware/helpdesk_prompt.py`
6. `agents/helpdesk_agent.py`
7. `cli.py`
8. `main.py`

---

## 4. 安装与配置

### 4.1 安装 uv

```bash
python -m pip install uv
```

### 4.2 安装项目依赖

```bash
cd decision-flow
uv sync
```

### 4.3 创建环境变量文件

```bash
cp .env.example .env
```

OpenAI 示例：

```dotenv
MODEL_PROVIDER=openai
MODEL_NAME=gpt-4o-mini
MODEL_BASE_URL=
MODEL_API_KEY=你的_API_Key
```

OpenAI-compatible Provider 示例：

```dotenv
MODEL_PROVIDER=dashscope
MODEL_NAME=你实际使用的模型
MODEL_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
MODEL_API_KEY=你的_API_Key
```

程序读取的是项目统一变量 `MODEL_API_KEY`，不会在代码中硬编码密钥。

LangSmith 默认关闭。如果需要 Trace：

```dotenv
LANGSMITH_TRACING=True
LANGSMITH_API_KEY=你的_LangSmith_Key
LANGSMITH_PROJECT=decisionflow-helpdesk-dev
```

---

## 5. 启动项目

### 5.1 交互模式

```bash
PYTHONPATH=backend uv run python -m app.main
```

可以尝试：

```text
VPN 一直连接超时，我应该怎么办？
```

```text
我已经重新登录过了，请检查 VPN 状态并查询解决办法。
```

```text
还是不行，请创建一张高优先级工单。
```

创建工单时，程序会暂停：

```text
需要人工确认：

动作：create_support_ticket
参数：...

是否批准执行 create_support_ticket？[y/N]
```

输入 `y` 才会真正执行工具。

交互命令：

```text
/new   开始一个没有历史记录的新会话
/exit  退出程序
```

### 5.2 单次消息模式

```bash
PYTHONPATH=backend uv run python -m app.main \
  --message "请检查 VPN 状态并查询连接超时的解决办法"
```

单次模式适合调试和自动化验证。

为了安全，单次模式不会自动批准创建工单。如果 Agent 请求写操作，程序只展示待确认内容，不会继续执行。

### 5.3 指定员工 Context

```bash
PYTHONPATH=backend uv run python -m app.main \
  --employee-id E20001 \
  --employee-name 李雷 \
  --department 财务部 \
  --office 北京办公室
```

---

## 6. 第一个核心概念：Model

模型由 `models/chat.py` 创建：

```python
model = create_chat_model()
```

函数返回的是 `BaseChatModel`：

```text
ChatOpenAI
    ↓ 实现
BaseChatModel
```

业务 Agent 只依赖 `BaseChatModel`，因此不会把具体 Provider 写死在 Agent 中。

模型同时也是 Runnable，因此拥有：

```python
invoke()
ainvoke()
stream()
astream()
batch()
abatch()
```

在当前项目中，主要通过 Agent 的 `invoke()` 间接调用模型。

---

## 7. 第二个核心概念：Messages

Agent 的输入：

```python
{
    "messages": [
        {
            "role": "user",
            "content": "VPN 一直连接超时",
        }
    ]
}
```

Agent 调用工具时，内部消息会逐渐变成：

```text
HumanMessage
  员工提出问题

AIMessage
  模型产生 tool_calls

ToolMessage
  Python 工具返回执行结果

AIMessage
  模型阅读工具结果并给出最终回答
```

这就是最重要的 Agent Loop。

如果工具调用一次，模型通常至少执行两次：

```text
模型调用 1：决定调用哪个工具
工具执行：普通 Python 代码
模型调用 2：读取工具结果并回答
```

工具本身不等于模型调用。

---

## 8. 第三个核心概念：Tools

工具是模型可以选择调用的 Python 函数。

例如：

```python
@tool
def check_service_status(service_name: str) -> dict[str, Any]:
    """查询企业 IT 服务状态，例如 VPN、邮箱、Wi-Fi 或代码托管平台。"""
```

`@tool` 会读取：

- 函数名：工具名称。
- Docstring：工具描述。
- 参数名：工具参数名。
- 类型注解：工具参数 Schema。

模型看到的结构大致是：

```json
{
  "name": "check_service_status",
  "description": "查询企业 IT 服务状态",
  "parameters": {
    "service_name": {
      "type": "string"
    }
  }
}
```

模型只负责产生调用请求：

```json
{
  "name": "check_service_status",
  "args": {
    "service_name": "VPN"
  }
}
```

LangChain 负责找到对应 Python 函数并执行。

当前项目有四个工具：

| 工具 | 类型 | 是否需要人工确认 |
|---|---|---|
| `check_service_status` | 只读 | 否 |
| `search_knowledge_base` | 只读 | 否 |
| `list_my_tickets` | 只读 | 否 |
| `create_support_ticket` | 写入 | 是 |

---

## 9. `create_agent` 做了什么

`agents/helpdesk_agent.py` 中：

```python
return create_agent(
    model=model,
    tools=[...],
    middleware=[...],
    context_schema=HelpdeskContext,
    checkpointer=checkpointer,
    store=store,
)
```

可以把它理解为：

```text
Agent
= Model
+ Tools
+ System Prompt
+ Middleware
+ Context
+ Short-term Memory
+ Long-term Store
```

`create_agent` 返回的 Agent 仍然是 Runnable：

```python
result = agent.invoke(...)
```

LangChain Agent 内部运行在 LangGraph Runtime 上，但第一阶段不需要直接编写 `StateGraph`。

---

## 10. Runtime Context

`HelpdeskContext` 是应用传入的可信员工信息：

```python
@dataclass
class HelpdeskContext:
    employee_id: str
    employee_name: str
    department: str
    office: str
```

调用 Agent：

```python
agent.invoke(
    {"messages": [...]},
    context=HelpdeskContext(
        employee_id="E10086",
        employee_name="小明",
        department="研发部",
    ),
)
```

Context 不会自动完整发送给模型。

Middleware 可以选择部分字段加入 System Prompt，工具也可以通过 `ToolRuntime` 在本地直接读取：

```python
runtime.context.employee_id
```

`create_support_ticket` 的公开参数只有：

```text
title
description
priority
```

`employee_id` 不由模型填写，而是从 Context 读取。这样可以避免模型伪造员工身份。

---

## 11. Short-term Memory

项目使用：

```python
checkpointer = InMemorySaver()
```

调用时传入：

```python
config = {
    "configurable": {
        "thread_id": "helpdesk-demo"
    }
}
```

相同 `thread_id` 会恢复之前的消息：

```text
员工：VPN 连不上
助手：是否重新登录过？
员工：已经重试过了
```

第二轮不需要重复说明完整背景。

输入 `/new` 会生成新的 `thread_id`，相当于开始新会话。

`InMemorySaver` 只适合学习和本地开发。程序重启后，会话状态会消失。

---

## 12. Long-term Store

项目使用：

```python
store = InMemoryStore()
```

工单按照 namespace 保存：

```python
("support_tickets", employee_id)
```

工单编号是 Store 的 key，工单内容是 value：

```python
store.put(namespace, ticket_id, ticket)
```

Store 与 Checkpointer 的区别：

| 能力 | 作用域 |
|---|---|
| Checkpointer | 同一 thread 的会话状态 |
| Store | 可以跨 thread 共享的数据 |

当前 `InMemoryStore` 在进程退出后会清空。真实项目可以替换为数据库 Store。

---

## 13. Dynamic Prompt Middleware

`middleware/helpdesk_prompt.py` 使用：

```python
@dynamic_prompt
def build_helpdesk_prompt(request: ModelRequest) -> str:
    ...
```

它在每次模型调用前运行，并从 Runtime Context 读取：

- 员工姓名
- 员工编号
- 部门
- 办公地点
- 当前时间

因此 System Prompt 不是写死的一段字符串，而是根据当前请求动态生成。

这是 Context Engineering 的一个典型场景。

---

## 14. Tool Call Limit Middleware

项目设置：

```python
ToolCallLimitMiddleware(
    run_limit=6,
    exit_behavior="continue",
)
```

作用：

> 限制一次 Agent 请求最多执行多少次工具，避免模型反复搜索或陷入循环。

这不是为了实现业务能力，而是约束 Agent 的运行边界。

---

## 15. Human-in-the-loop

创建工单会改变系统状态，因此不能像查询知识库一样自动执行。

项目配置：

```python
HumanInTheLoopMiddleware(
    interrupt_on={
        "create_support_ticket": {
            "allowed_decisions": ["approve", "reject"],
        }
    }
)
```

运行过程：

```text
模型产生 create_support_ticket Tool Call
  ↓
HITL Middleware 拦截
  ↓
保存当前 Agent 状态
  ↓
返回 __interrupt__
  ↓
CLI 展示工具名称和参数
  ↓
用户 approve 或 reject
  ↓
Command(resume=...)
  ↓
从原位置恢复
```

批准：

```python
Command(
    resume={
        "decisions": [
            {"type": "approve"}
        ]
    }
)
```

拒绝：

```python
Command(
    resume={
        "decisions": [
            {
                "type": "reject",
                "message": "暂时不要创建工单",
            }
        ]
    }
)
```

HITL 必须搭配 Checkpointer，因为暂停后需要恢复先前状态。

---

## 16. 当前模拟数据

本项目的状态中心和知识库是教学数据：

- `data/service_status.json`
- `data/knowledge_base.json`

它们不代表真实企业状态。

这样设计的原因：

1. 项目无需额外 API Key。
2. 工具行为稳定，方便观察 Agent 决策。
3. 将来接入真实 API 或 RAG 时，只替换工具内部实现。
4. Agent、Middleware 和 CLI 无需跟着修改。

例如，将来可以把：

```python
search_knowledge_base(query)
```

内部替换成：

```text
Embedding
→ Vector Store
→ Retriever
→ Documents
```

对于 Agent 而言，它仍然只是一个检索工具。

---

## 17. 常见疑问

### `invoke()` 是否一定调用模型？

不是。

`invoke()` 是 Runnable 的统一执行接口：

- Model 的 `invoke()` 会调用模型。
- Prompt 的 `invoke()` 只格式化 Prompt。
- Tool 的 `invoke()` 只执行 Python 函数。
- Agent 的 `invoke()` 可能在内部多次调用模型和工具。

### HTTP 请求最终是不是 JSON？

通常是，但模型不会直接看到完整的 HTTP 请求对象。

SDK 先将 Messages、Tools 和参数序列化成 HTTP JSON，Provider 再解析请求。模型主要处理消息内容和工具 Schema。

### Python Context 会不会直接发送给模型？

不会自动发送。

Middleware 和 Tools 决定哪些 Context 字段在本地使用，哪些需要进入模型上下文。

### 为什么不直接让模型创建工单？

模型只能提出 Tool Call，真实写操作由 Python 工具执行。HITL 会在工具执行前暂停，确保用户拥有最终决定权。

---

## 18. 验证命令

编译全部 Python 文件：

```bash
uv run python -m compileall -q backend/app
```

检查 Git Diff 中的空白错误：

```bash
git diff --check
```

测试只读工具：

```bash
PYTHONPATH=backend uv run python - <<'PY'
from app.tools.check_service_status import check_service_status
from app.tools.search_knowledge_base import search_knowledge_base

print(check_service_status.invoke({"service_name": "VPN"}))
print(search_knowledge_base.invoke({"query": "VPN 连接超时"}))
PY
```

端到端 Agent：

```bash
PYTHONPATH=backend uv run python -m app.main \
  --message "我已经重试过了，请检查 VPN 状态并查询解决办法"
```

---

## 19. 当前边界

第一版有意不实现：

- FastAPI
- Web 前端
- PostgreSQL
- 持久化 Checkpointer 和 Store
- 用户认证
- 真正的企业状态 API
- 向量数据库 RAG
- Multi-agent
- 自定义 LangGraph
- Docker 与云部署

这些都可以后续添加，但不是理解 LangChain Agent Loop 的前提。

---

## 20. 下一步建议

建议先完整阅读并运行当前版本，重点回答下面的问题：

1. Agent 为什么会调用某个工具？
2. Tool 的参数 Schema 从哪里来？
3. ToolRuntime 为什么不会暴露给模型？
4. Checkpointer 与 Store 有什么区别？
5. HITL 为什么必须配合 thread_id？
6. Agent 的一次请求为什么可能调用模型多次？

理解以后，再按顺序扩展：

```text
Streaming
→ 工具错误 Middleware
→ 持久化 Memory
→ 真实知识库/RAG
→ FastAPI
→ LangSmith Evaluation
→ LangGraph 第二期
```

---

## 21. 官方文档

- [LangChain Agents](https://docs.langchain.com/oss/python/langchain/agents)
- [LangChain Tools](https://docs.langchain.com/oss/python/langchain/tools)
- [LangChain Runtime](https://docs.langchain.com/oss/python/langchain/runtime)
- [LangChain Middleware](https://docs.langchain.com/oss/python/langchain/middleware/overview)
- [LangChain Human-in-the-loop](https://docs.langchain.com/oss/python/langchain/human-in-the-loop)
- [LangChain Short-term Memory](https://docs.langchain.com/oss/python/langchain/short-term-memory)
- [LangChain Long-term Memory](https://docs.langchain.com/oss/python/langchain/long-term-memory)
