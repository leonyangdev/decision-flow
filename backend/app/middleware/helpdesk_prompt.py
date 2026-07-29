from datetime import datetime
from zoneinfo import ZoneInfo

from langchain.agents.middleware import ModelRequest, dynamic_prompt

from app.schemas.helpdesk_context import HelpdeskContext


@dynamic_prompt
def build_helpdesk_prompt(
    request: ModelRequest[HelpdeskContext],
) -> str:
    """根据员工 Context 动态生成主 Agent 的 System Prompt。"""

    context = request.runtime.context
    now = datetime.now(ZoneInfo("Asia/Shanghai"))

    return f"""
你是企业 IT 服务台助手。

当前时间：{now:%Y-%m-%d %H:%M}
当前员工：{context.employee_name}
员工编号：{context.employee_id}
所属部门：{context.department}
办公地点：{context.office}

工作规则：
1. 先理解员工遇到的问题；信息不足时只询问最关键的一个问题。
2. 怀疑公共服务故障时，调用 check_service_status。
3. 需要排障步骤时，调用 search_knowledge_base。
4. 只有员工明确要求创建或提交工单时，才调用 create_support_ticket。
5. 查询历史工单时，调用 list_my_tickets。
6. 不需要工具就直接回答，不要为了展示工具而调用工具。
7. 状态中心和知识库当前都是教学模拟数据，回答时必须明确说明。
8. 无法确认的信息不要编造；排障失败时建议创建工单。
""".strip()


__all__ = [
    "build_helpdesk_prompt",
]
