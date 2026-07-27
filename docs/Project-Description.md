# 项目结论：做一个「AI 技术调研与决策助手」

项目暂定名：

> **DecisionFlow：基于 Agentic RAG 的智能调研与决策工作台**

它不是普通知识库，也不是“上传 PDF 后聊天”，而是围绕一个完整任务展开：

> 用户提出一个需要调研、比较和决策的问题，系统自动拆解任务、检索资料、调用工具、评估证据、生成结构化决策报告，并在关键操作前请求用户确认。

例如：

- “对比 Milvus、Qdrant、pgvector，给一个中小型 AI 项目的选型建议。”
- “根据我上传的产品资料，分析三个方案的优缺点。”
- “调研 LangChain 和 LlamaIndex 在 Agentic RAG 场景中的差异。”
- “根据技术文档，生成一份带引用、风险和实施计划的决策报告。”

这个项目与特定工作场景无关，但具备明确业务价值，也适合写入简历。

---

## 一、为什么选择这个项目

LangChain 1.x 的核心已经不是过去的 `LLMChain`、`SequentialChain` 等 Chain 组合，而是围绕：

```text
Agent = Model + Prompt + Tools + State + Middleware
```

通过 `create_agent` 构建可配置的 Agent Harness；LangChain Agent 本身运行在 LangGraph 之上，可以获得状态持久化、暂停恢复和人机协同能力。citeturn403561view0turn568367view0

因此，你现在最需要的不是再写十几个知识点 Demo，而是完成一次真正的：

```text
需求定义
→ 数据建模
→ RAG 构建
→ 工具设计
→ Agent 编排
→ 状态与记忆
→ 流式交互
→ 安全控制
→ 评估测试
→ 部署上线
```

这个项目能够让官方文档中的知识点自然出现，而不是为了“使用 API”强行堆砌。

---

# 二、项目的最终形态

## 1. 用户输入

用户创建一个调研项目，并提供：

- 调研问题
- 目标和约束
- 上传的 PDF、Markdown、网页资料
- 输出偏好，例如技术报告、选型表或实施方案

例如：

```text
问题：
我们准备开发一个中型企业知识库，
请对比 pgvector、Milvus 和 Qdrant。

约束：
1. 初期数据量不超过 100 万条
2. 运维人员较少
3. 需要支持混合检索
4. 希望控制部署成本
```

---

## 2. Agent 输出

最终生成一个严格的结构化对象：

```python
class DecisionReport(BaseModel):
    title: str
    executive_summary: str
    requirements: list[str]
    compared_options: list[OptionAnalysis]
    recommendation: str
    recommendation_reasons: list[str]
    risks: list[RiskItem]
    implementation_plan: list[ImplementationStep]
    unknowns: list[str]
    sources: list[Citation]
    confidence_score: float
```

前端将其渲染为：

- 执行摘要
- 对比矩阵
- 证据引用
- 推荐结论
- 风险列表
- 实施计划
- 置信度
- 尚未确认的问题

LangChain 的结构化输出可以使用 Pydantic、dataclass、TypedDict 或 JSON Schema，并由 `create_agent` 通过 Provider Strategy 或 Tool Strategy 返回经过校验的数据。citeturn824193view8

---

# 三、完整业务流程

```text
创建调研项目
     ↓
上传文档并建立知识库
     ↓
输入调研问题
     ↓
需求分析 Agent 提取目标与约束
     ↓
生成调研计划
     ↓
等待用户批准计划
     ↓
执行本地知识库检索、网络搜索和数据分析
     ↓
评估检索结果是否充分
     ↓
证据不足则改写查询并重新检索
     ↓
多个专业 Agent 分析不同子问题
     ↓
主 Agent 汇总结果
     ↓
Critic Agent 检查引用、逻辑和遗漏
     ↓
生成结构化决策报告
     ↓
用户批准、修改或驳回
     ↓
保存报告和长期偏好
```

这条链路能形成一个真正的“从需求到交付”的 AI 应用闭环。

---

# 四、整体架构

```text
┌─────────────────────────────────────────────┐
│                 Next.js 前端                 │
│                                             │
│ 对话 │ 调研计划 │ 工具调用 │ HITL │ 决策报告 │
└───────────────────┬─────────────────────────┘
                    │ SSE / Stream API
┌───────────────────▼─────────────────────────┐
│              FastAPI / Agent Server          │
│                                             │
│  Research Coordinator Agent                 │
│    ├── Requirement Analyzer                 │
│    ├── Document Researcher                  │
│    ├── Web Researcher                       │
│    ├── Decision Analyst                     │
│    └── Report Critic                        │
│                                             │
│  Middleware                                 │
│    ├── Dynamic Prompt                       │
│    ├── Summarization                        │
│    ├── Retry / Fallback                     │
│    ├── Tool Call Limit                      │
│    ├── PII Guardrail                        │
│    └── Human In The Loop                    │
└───────────────┬──────────────┬──────────────┘
                │              │
       ┌────────▼──────┐ ┌─────▼─────────────┐
       │ PostgreSQL    │ │ Vector Store      │
       │               │ │                   │
       │ 项目/报告      │ │ 文档 Chunk        │
       │ Checkpoint    │ │ Embedding         │
       │ Long Memory   │ │ Metadata          │
       └───────────────┘ └───────────────────┘

                  ┌────────────────┐
                  │ LangSmith      │
                  │ Trace / Eval   │
                  └────────────────┘
```

建议第一版使用：

- Python + FastAPI
- LangChain 1.x
- LangGraph Checkpointer / Store
- PostgreSQL
- pgvector 或 Qdrant
- Next.js
- Docker Compose
- LangSmith

---

# 五、官方文档知识点覆盖设计

## 1. Models

项目中设计两个模型层级：

```text
主模型：
负责规划、推理、报告生成

轻量模型：
负责查询改写、分类、摘要、相关性判断
```

具体实践：

- `init_chat_model`
- `invoke`
- `stream`
- `batch`
- 模型参数
- Tool Calling
- Structured Output
- 模型重试
- 模型降级
- 动态模型选择

LangChain 模型接口统一了不同提供商的调用方式，并支持 `invoke`、`stream`、`batch`、工具调用、结构化输出和多模态等能力。citeturn824193view4

不要只调用一次模型。至少实现：

```python
primary_model = init_chat_model(...)
fallback_model = init_chat_model(...)
small_model = init_chat_model(...)
```

例如：

- 简单分类走便宜模型
- 报告生成走强模型
- 主模型失败时切换备用模型

---

## 2. Messages

需要实际处理：

- `SystemMessage`
- `HumanMessage`
- `AIMessage`
- `ToolMessage`
- Tool Call
- Message ID
- Token Usage
- Message Metadata
- Streaming Chunks
- Content Blocks

Messages 是 LangChain 模型上下文的基础单元，除了角色和文本，还可以包含工具调用、文档、图片、token 使用量和其他元数据。citeturn824193view5

项目中不要把消息简单存成字符串，要保留标准消息对象及其元数据。

---

## 3. Tools

至少实现以下工具：

```python
@tool
def search_local_knowledge(query: str, project_id: str): ...

@tool
def search_web(query: str): ...

@tool
def read_document(document_id: str): ...

@tool
def compare_options(options: list[str], criteria: list[str]): ...

@tool
def save_research_note(title: str, content: str): ...

@tool
def save_final_report(report: DecisionReport): ...

@tool
def remember_user_preference(preference: str): ...

@tool
def ask_user(question: str): ...
```

工具部分需要覆盖：

- `@tool`
- Pydantic 参数 Schema
- 字符串返回
- 对象返回
- ToolMessage
- Command
- ToolRuntime
- 读取 State
- 修改 State
- 读取 Store
- 写入 Store
- Tool Error
- Tool Retry
- 动态工具选择

工具不仅用于查询数据，也可以读取或修改 Agent 状态、访问长期记忆，并返回结构化对象或 `Command`。citeturn824193view6turn475208search7

---

## 4. Agents

核心使用：

```python
agent = create_agent(
    model=primary_model,
    tools=tools,
    system_prompt=system_prompt,
    state_schema=ResearchState,
    context_schema=ResearchContext,
    response_format=DecisionReport,
    middleware=middlewares,
    checkpointer=checkpointer,
    store=store,
)
```

自定义状态：

```python
class ResearchState(AgentState):
    project_id: str
    research_plan: list[str]
    completed_tasks: list[str]
    gathered_evidence: list[Evidence]
    candidate_options: list[str]
    current_stage: str
    report_draft: dict | None
```

自定义运行上下文：

```python
@dataclass
class ResearchContext:
    user_id: str
    project_id: str
    preferred_language: str
    model_tier: str
```

---

## 5. Runtime

在工具和 Middleware 中通过 Runtime 获取：

- 当前用户
- 当前项目
- Thread ID
- Run ID
- Store
- 自定义流式输出 Writer
- 数据库连接或配置

Runtime 负责向工具和中间件注入 Context、Store、Stream Writer、执行信息等依赖，使工具不必依赖全局变量。citeturn862556view0

例如：

```python
@tool
def search_project_documents(
    query: str,
    runtime: ToolRuntime[ResearchContext],
) -> list[DocumentResult]:
    project_id = runtime.context.project_id
    ...
```

这是非常值得写进简历的工程化设计。

---

## 6. Short-term Memory

每个调研任务对应一个 `thread_id`：

```text
project_id + conversation_id → thread_id
```

使用数据库 Checkpointer 保存：

- 消息历史
- Agent 状态
- 工具执行结果
- Interrupt 状态
- 当前调研阶段

短期记忆是 Thread 级状态，需要通过 Checkpointer 持久化，从而在不同调用之间恢复同一个会话。citeturn568367view1

同时实现三种上下文管理方式：

- trim：裁剪较旧消息
- delete：删除无意义工具消息
- summarize：摘要旧对话

---

## 7. Long-term Memory

跨会话保存：

```text
用户喜欢的报告格式
用户常用的评价指标
用户历史上接受过的方案
用户对成本、性能、易维护性的偏好
```

Store Namespace：

```python
("users", user_id, "preferences")
("users", user_id, "accepted_decisions")
("projects", project_id, "research_notes")
```

长期记忆通过 Store 持久化，按 namespace 和 key 组织，可以跨 Thread 和 Session 访问。citeturn824193view2

注意：不要把所有聊天内容都存入长期记忆，只保存经过用户确认的稳定偏好。

---

## 8. Retrieval 与 RAG

这是项目的数据基础。

### 文档处理流程

```text
上传文件
→ Document Loader
→ 文本清洗
→ Text Splitter
→ Embedding
→ Vector Store
→ Metadata 保存
```

Metadata 至少包含：

```python
{
    "project_id": "...",
    "document_id": "...",
    "filename": "...",
    "page": 10,
    "section": "...",
    "source_url": "...",
    "created_at": "..."
}
```

LangChain 官方把 Retrieval 分为知识库构建、检索流水线和 RAG 架构，并区分 2-Step RAG、Agentic RAG 与 Hybrid RAG。citeturn824193view0turn475208search1

你的项目建议实现 **Hybrid RAG**：

```text
用户问题
  ↓
查询分类
  ↓
查询改写
  ↓
向量检索 + 关键词检索
  ↓
结果去重
  ↓
相关性评分
  ↓
证据是否充分？
  ├── 否：生成新查询并再次检索
  └── 是：交给分析 Agent
```

第一版可以只做向量检索，第二版再加入 BM25 和 Reranker。

---

## 9. Structured Output

至少设计四个 Schema：

```python
ResearchRequirement
ResearchPlan
EvidenceAssessment
DecisionReport
```

例如：

```python
class EvidenceAssessment(BaseModel):
    relevant: bool
    sufficient: bool
    missing_information: list[str]
    suggested_queries: list[str]
```

这样 Agent 不只是生成自然语言，而是驱动程序继续执行：

```python
if not assessment.sufficient:
    retry_queries = assessment.suggested_queries
```

这是从“聊天机器人”进化为“AI 应用”的关键。

---

## 10. Streaming

前端应同时展示三种信息：

```text
messages：模型正在生成的文本
updates：Agent 当前执行到了哪一步
custom：工具自定义进度
```

例如：

```text
正在分析用户需求……
已生成 5 个调研子任务
正在检索本地知识库……
已找到 18 条候选资料
正在验证证据相关性……
正在生成最终报告……
```

LangChain Streaming 支持 Agent 状态更新、模型 token 和自定义事件，也支持流式展示工具调用、HITL 和子 Agent 状态。当前文档对新应用推荐使用 typed event streaming。citeturn824193view7

---

## 11. Middleware

这是这个项目最值得深入学习的部分。

### 使用的预置 Middleware

建议真正接入：

- `SummarizationMiddleware`
- `HumanInTheLoopMiddleware`
- `ModelCallLimitMiddleware`
- `ToolCallLimitMiddleware`
- `ModelFallbackMiddleware`
- `PIIMiddleware`
- `ToolRetryMiddleware`
- `ModelRetryMiddleware`
- `ContextEditingMiddleware`

官方目前提供了摘要、HITL、调用次数限制、模型降级、PII 检测、工具选择、错误处理和重试等大量预置 Middleware。没有必要全部使用，选择与项目真实问题相关的即可。citeturn862556view1

### 自定义 Middleware

实现三个：

#### DynamicPromptMiddleware

根据用户、项目和任务阶段动态生成提示词。

#### ResearchAuditMiddleware

记录：

- 模型调用次数
- 工具调用次数
- 检索次数
- Token 使用量
- 当前阶段
- 异常信息

#### EvidenceGuardMiddleware

在输出报告前检查：

- 是否存在推荐结论
- 推荐是否有证据支撑
- 引用是否为空
- 置信度是否合理

自定义 Middleware 应分别体验 Node-style Hook 和 Wrap-style Hook；前者适合特定生命周期节点，后者适合包裹模型调用或工具调用。citeturn824193view3

---

## 12. Guardrails

至少实现三层：

### 输入层

- Prompt Injection 关键词检测
- 敏感信息检测
- 文件类型和大小限制

### 工具层

- 限制搜索次数
- 限制读取文档范围
- 阻止任意文件路径访问
- 所有写操作进行权限检查

### 输出层

- 引用完整性检查
- 结构化输出校验
- 敏感信息脱敏
- 禁止无证据的强结论

LangChain Guardrails 可以使用确定性规则，也可以使用模型分类器，并通过 Middleware 在 Agent、模型或工具执行前后拦截。citeturn568367view2

---

## 13. Human-in-the-loop

设置三个需要人工确认的节点：

### 节点一：批准调研计划

```text
Agent：我准备从以下五个方向展开调研，是否继续？
用户：批准 / 修改 / 拒绝
```

### 节点二：高成本操作

例如：

- 超过一定次数的网络搜索
- 批量读取大量文档
- 使用高成本模型

### 节点三：保存最终报告

```text
批准：保存当前报告
编辑：修改标题或推荐结论
拒绝：返回 Agent 重新生成
```

HITL Middleware 会暂停 Agent 执行并保存状态，用户可以 `approve`、`edit`、`reject` 或直接提供响应，然后从中断位置恢复。citeturn568367view4

---

## 14. Context Engineering

在这个项目里，你需要明确区分：

```text
Model Context
模型看到的提示词、消息、工具和输出格式

Tool Context
工具能访问的 State、Store、用户、项目和数据库

Lifecycle Context
模型和工具调用之间发生的摘要、校验、日志和安全控制
```

官方将 Context Engineering 定义为：在正确的时间，以正确格式向模型提供正确的信息和工具；并强调很多 Agent 失败并不是模型能力不足，而是上下文提供错误。citeturn568367view3

项目中要有意识地回答：

- 哪些资料应该进入模型上下文？
- 哪些资料只应保存在工具层？
- 哪些历史消息应该摘要？
- 哪些工具当前阶段不应该暴露？
- 哪些结果应该返回完整正文，哪些只返回摘要？

---

## 15. Multi-agent

不要在第一天就开发五个 Agent。

先完成单 Agent MVP，再拆成：

```text
Research Coordinator
    ├── Document Researcher
    ├── Web Researcher
    ├── Decision Analyst
    └── Report Critic
```

推荐采用 **Subagents as Tools**：

```python
@tool
def document_research_agent(...): ...

@tool
def web_research_agent(...): ...

@tool
def decision_analysis_agent(...): ...

@tool
def report_critic_agent(...): ...
```

主 Agent 负责：

- 拆解问题
- 分配任务
- 汇总输出
- 决定是否重试

LangChain 官方同时提供 Subagents、Handoffs、Skills、Router 和自定义工作流等模式，但也明确指出，并不是所有复杂任务都需要多 Agent，单 Agent 配合合理工具和上下文往往已经足够。citeturn403561view2

因此这个项目只深入实现一种模式，不要为了覆盖导航而把四种模式都写一遍。

---

## 16. MCP

开发一个非常小的 MCP Server：

```text
research-mcp-server
├── search_project_documents
├── get_document_content
├── list_research_reports
└── save_research_note
```

然后通过 `langchain-mcp-adapters` 将这些 MCP Tools 加载到 Agent。

这样能够证明：

- 你理解普通 LangChain Tool
- 你理解工具服务化
- 你理解 MCP Client / Server
- 你理解工具与 Agent 的解耦

MCP 是用于标准化向 LLM 应用提供工具和上下文的开放协议，LangChain 可以通过适配器加载一个或多个 MCP Server 暴露的工具、资源和 Prompt。citeturn824193view1

---

## 17. Frontend

建议使用 Next.js，但界面只做四个页面：

```text
/projects
项目列表

/projects/[id]
文档管理和调研历史

/research/[threadId]
流式对话、工具调用、Agent 状态和 HITL

/reports/[reportId]
结构化决策报告
```

关键组件：

- Message 列表
- Tool Call 卡片
- Agent Step 时间线
- Citation 卡片
- HITL 审批框
- Structured Report
- Token/耗时统计

LangChain 前端 SDK 不仅可以展示 token 流，还能访问 Durable Thread、工具调用生命周期、Interrupt、Checkpoint 和自定义 Agent State。citeturn568367view5

第一版也可以不使用官方前端 SDK，先通过 FastAPI SSE 完成；后续再替换为 `useStream`。

---

# 六、数据库设计

只需要六张核心表。

## research_project

```text
id
user_id
name
description
status
created_at
updated_at
```

## document

```text
id
project_id
filename
file_type
source_url
status
chunk_count
created_at
```

## research_run

```text
id
project_id
thread_id
question
status
current_stage
model_calls
tool_calls
token_usage
created_at
completed_at
```

## evidence

```text
id
run_id
document_id
content
source
page
relevance_score
metadata
```

## decision_report

```text
id
run_id
title
report_json
report_markdown
confidence_score
created_at
```

## user_feedback

```text
id
run_id
rating
accepted
comment
created_at
```

向量 Chunk 可以放在 pgvector 对应的表中。

---

# 七、推荐目录结构

```text
decision-flow/
├── backend/
│   ├── app/
│   │   ├── agents/
│   │   │   ├── coordinator.py
│   │   │   ├── document_researcher.py
│   │   │   ├── web_researcher.py
│   │   │   ├── analyst.py
│   │   │   └── critic.py
│   │   ├── tools/
│   │   │   ├── document_tools.py
│   │   │   ├── search_tools.py
│   │   │   ├── report_tools.py
│   │   │   └── memory_tools.py
│   │   ├── middleware/
│   │   │   ├── dynamic_prompt.py
│   │   │   ├── audit.py
│   │   │   └── evidence_guard.py
│   │   ├── retrieval/
│   │   │   ├── ingestion.py
│   │   │   ├── splitter.py
│   │   │   ├── retriever.py
│   │   │   ├── query_rewriter.py
│   │   │   └── evidence_grader.py
│   │   ├── memory/
│   │   │   ├── checkpointer.py
│   │   │   └── store.py
│   │   ├── schemas/
│   │   │   ├── state.py
│   │   │   ├── context.py
│   │   │   └── report.py
│   │   ├── api/
│   │   ├── database/
│   │   └── main.py
│   ├── tests/
│   ├── evals/
│   ├── pyproject.toml
│   └── langgraph.json
├── frontend/
│   ├── app/
│   ├── components/
│   └── lib/
├── mcp-server/
├── docker-compose.yml
├── .env.example
└── README.md
```

---

# 八、开发顺序：14 天完成

## 第一阶段：单 Agent MVP，5 天

### 第 1 天：需求和工程骨架

完成：

- PRD
- 用户故事
- 数据库设计
- FastAPI 工程
- Docker Compose
- 最基础前端页面
- LangSmith Trace 接入

### 第 2 天：Models、Messages、Tools

完成：

- 初始化模型
- 消息调用
- 三个基础工具
- 手动 Tool Calling Demo
- `create_agent` Agent Demo

先手写一次 Tool Calling 循环，再使用 `create_agent`，理解 Agent 到底帮你封装了什么。

### 第 3 天：知识库

完成：

- PDF/Markdown 上传
- 文档切分
- Embedding
- Vector Store
- 基础检索
- 引用元数据

### 第 4 天：Agentic RAG

完成：

- 查询改写
- 检索工具
- 相关性判断
- 证据不足时重新检索
- DecisionReport 结构化输出

### 第 5 天：流式前端

完成：

- Token 流
- Agent Step
- Tool Call 卡片
- 自定义进度
- 错误状态

此时已经有一个可以演示的 MVP。

---

## 第二阶段：可靠性，5 天

### 第 6 天：短期记忆

- Checkpointer
- Thread
- 历史消息
- 页面刷新后恢复
- 消息裁剪

### 第 7 天：Middleware

- Summarization
- Retry
- Fallback
- Tool Call Limit
- 自定义日志 Middleware

### 第 8 天：Guardrails

- PII 处理
- Prompt Injection 检查
- 工具参数校验
- 引用完整性校验

### 第 9 天：Human-in-the-loop

- 调研计划审批
- 报告保存审批
- approve/edit/reject
- Interrupt 恢复

### 第 10 天：长期记忆

- 保存用户偏好
- 新 Thread 读取偏好
- 用户确认后写入 Store
- 记忆管理页面

---

## 第三阶段：简历增强，4 天

### 第 11 天：Multi-agent

把单 Agent 中的三个复杂工具拆成 Subagent：

- 文档研究
- 网络研究
- 报告批判

### 第 12 天：MCP

- MCP Server
- MCP Client
- 加载 MCP Tools
- HTTP 或 stdio 通信

### 第 13 天：评估

建立 30 条测试数据：

```text
10 条基础事实问答
10 条技术选型问题
5 条证据不足问题
5 条攻击和异常输入
```

评估指标：

- 结构化输出成功率
- 引用完整率
- 检索相关性
- 推荐结论一致性
- 幻觉率
- 工具调用次数
- 平均响应时间
- Token 消耗

LangSmith 支持基于数据集的离线评估和生产环境在线评估，Evaluator 可以使用代码规则、人工评价、LLM-as-judge 或成对比较。citeturn568367view6

### 第 14 天：部署和包装

完成：

- Docker 镜像
- README
- 架构图
- 演示 GIF
- API 文档
- 测试报告
- LangSmith Trace 截图
- 项目部署地址

LangSmith Observability 可以查看 Agent Trace、工具调用、性能指标、用户反馈和生产问题。citeturn568367view7

---

# 九、项目验收标准

项目完成不能以“页面能聊天”为标准，而要满足以下条件。

## 功能验收

- 能上传并解析文档
- 能建立向量知识库
- 能生成调研计划
- 能根据任务自主调用工具
- 能判断证据是否充分
- 能重新检索
- 能生成带引用的结构化报告
- 能暂停等待人工审批
- 能恢复中断执行
- 能记住用户偏好
- 能展示流式 Agent 状态

## 工程验收

- 工具具备类型 Schema
- Agent State 有明确结构
- Runtime Context 不依赖全局变量
- 长短期记忆分离
- Middleware 职责清晰
- 核心模块具备单元测试
- 具备自动化评估数据集
- LangSmith 可以看到完整 Trace
- Docker 一条命令启动
- README 能让陌生人运行项目

## 质量指标

建议给自己设定：

```text
结构化输出成功率：≥ 95%
引用完整率：≥ 90%
测试集任务完成率：≥ 80%
错误输入拦截率：≥ 90%
工具调用异常恢复率：≥ 80%
```

这些数字不是为了包装，而是逼迫你真正做评估。

---

# 十、简历上怎么写

可以写成：

> **DecisionFlow — 基于 LangChain 1.x 的 Agentic RAG 智能调研与决策系统**

项目描述：

> 面向技术选型与复杂资料调研场景，开发能够自动拆解任务、检索多源知识、调用专业工具、验证证据并生成结构化决策报告的 AI Agent 工作台。

技术亮点：

- 基于 LangChain `create_agent` 构建可配置 Agent Harness，结合自定义 State、Runtime Context、Tools 与 Middleware，实现多阶段调研任务编排。
- 构建 Hybrid RAG 流程，实现查询改写、向量检索、结果评估、证据不足重试及来源引用。
- 使用 Checkpointer 与 Store 分别实现 Thread 级短期记忆和跨会话长期偏好记忆。
- 通过 Structured Output 和 Pydantic Schema 输出可校验的决策报告、风险列表与实施计划。
- 实现 Human-in-the-loop 审批机制，支持 Agent 执行暂停、参数编辑、拒绝及断点恢复。
- 通过 Streaming 实时展示模型输出、工具调用、Agent 执行阶段与自定义任务进度。
- 使用自定义 Middleware 实现动态 Prompt、工具权限、重试降级、调用限额、PII 处理与证据完整性校验。
- 使用 Subagent 模式拆分文档研究、网络研究和报告审查能力，并通过 MCP 实现外部工具服务化。
- 接入 LangSmith 完成 Agent Trace、数据集评估、LLM-as-judge 和回归测试。

---

# 十一、需要严格控制的范围

这个项目虽然覆盖面很广，但要防止失控。

第一版不做：

- 用户注册和复杂权限系统
- 多租户
- 复杂工作流编辑器
- 十种文档格式
- 五种向量数据库
- 四种 Multi-agent 架构
- 大规模爬虫
- 微服务拆分
- Kubernetes
- 模型微调
- 自研 Embedding
- 复杂计费系统

你的目标不是开发一个商业级平台，而是完成一个：

> **功能闭环、架构合理、可观测、可评估、可部署、能解释技术取舍的小型 AI Agent 产品。**

最重要的开发原则是：

```text
先完成单 Agent 闭环
再解决可靠性
最后引入 Multi-agent 和 MCP
```

这样既能尽可能覆盖 LangChain 官方文档的核心知识，又不会把项目做成半年才能完成的“大而全平台”。