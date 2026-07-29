from datetime import UTC, datetime
from typing import Any, Literal
from uuid import uuid4

from langchain.tools import ToolRuntime, tool

from app.schemas.helpdesk_context import HelpdeskContext


TicketPriority = Literal["low", "medium", "high", "urgent"]


@tool
def create_support_ticket(
    title: str,
    description: str,
    priority: TicketPriority,
    runtime: ToolRuntime[HelpdeskContext],
) -> dict[str, Any]:
    """创建 IT 支持工单；仅当用户明确同意提交工单时使用。"""

    # runtime 参数由 LangChain 自动注入，不会暴露给模型。
    # employee_id 来自可信的应用上下文，而不是让模型自行填写。
    context = runtime.context
    store = runtime.store

    if store is None:
        return {
            "created": False,
            "message": "当前没有配置工单存储。",
        }

    ticket_id = f"IT-{uuid4().hex[:8].upper()}"
    ticket = {
        "ticket_id": ticket_id,
        "employee_id": context.employee_id,
        "employee_name": context.employee_name,
        "department": context.department,
        "office": context.office,
        "title": title,
        "description": description,
        "priority": priority,
        "status": "open",
        "created_at": datetime.now(UTC).isoformat(),
    }

    # Store 使用 namespace + key 保存数据。这里按照员工隔离工单。
    store.put(
        ("support_tickets", context.employee_id),
        ticket_id,
        ticket,
    )

    return {
        "created": True,
        "ticket": ticket,
    }


__all__ = [
    "create_support_ticket",
]
