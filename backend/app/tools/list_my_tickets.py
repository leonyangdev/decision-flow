from typing import Any

from langchain.tools import ToolRuntime, tool

from app.schemas.helpdesk_context import HelpdeskContext


@tool
def list_my_tickets(
    runtime: ToolRuntime[HelpdeskContext],
) -> dict[str, Any]:
    """查询当前员工在本次服务台进程中创建的 IT 工单。"""

    store = runtime.store
    context = runtime.context

    if store is None:
        return {
            "found": False,
            "message": "当前没有配置工单存储。",
        }

    items = store.search(("support_tickets", context.employee_id))
    tickets = [item.value for item in items]

    return {
        "found": bool(tickets),
        "tickets": tickets,
        "storage_notice": "当前使用 InMemoryStore，程序重启后数据会清空。",
    }


__all__ = [
    "list_my_tickets",
]
