from langchain.agents import create_agent
from langchain.agents.middleware import (
    HumanInTheLoopMiddleware,
    ToolCallLimitMiddleware,
)
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.runnables import Runnable
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.store.memory import InMemoryStore

from app.middleware.helpdesk_prompt import build_helpdesk_prompt
from app.schemas.helpdesk_context import HelpdeskContext
from app.tools.check_service_status import check_service_status
from app.tools.create_support_ticket import create_support_ticket
from app.tools.list_my_tickets import list_my_tickets
from app.tools.search_knowledge_base import search_knowledge_base


def create_helpdesk_agent(model: BaseChatModel) -> Runnable:
    """创建企业 IT 服务台 Agent。

    create_agent 会把 Model、Tools、Middleware、Checkpointer 和 Store
    组合成一个可 invoke/stream 的 Agent Runnable。
    """

    # Checkpointer 保存同一个 thread_id 下的消息历史，提供短期记忆。
    checkpointer = InMemorySaver()

    # Store 保存跨 thread 的员工工单，提供当前进程内的长期记忆。
    store = InMemoryStore()

    return create_agent(
        model=model,
        tools=[
            check_service_status,
            search_knowledge_base,
            create_support_ticket,
            list_my_tickets,
        ],
        middleware=[
            # 每次模型调用前，根据当前员工身份生成 System Prompt。
            build_helpdesk_prompt,
            # 防止模型在一次请求中无限循环调用工具。
            ToolCallLimitMiddleware(
                run_limit=6,
                exit_behavior="continue",
            ),
            # 创建工单会改变外部状态，因此执行前必须由用户确认。
            HumanInTheLoopMiddleware(
                interrupt_on={
                    "create_support_ticket": {
                        "allowed_decisions": ["approve", "reject"],
                        "description": "Agent 准备创建一张 IT 支持工单，请确认。",
                    }
                }
            ),
        ],
        context_schema=HelpdeskContext,
        checkpointer=checkpointer,
        store=store,
        name="helpdesk_agent",
    )


__all__ = [
    "create_helpdesk_agent",
]
