import json
from typing import Any
from uuid import uuid4

from langchain_core.runnables import Runnable
from langgraph.types import Command

from app.schemas.helpdesk_context import HelpdeskContext


EXIT_COMMANDS = {"/exit", "/quit", "exit", "quit"}


def _print_pending_actions(interrupt_value: dict[str, Any]) -> None:
    """把 HITL Middleware 产生的待确认动作打印给用户。"""

    print("\n需要人工确认：")

    for index, action in enumerate(
        interrupt_value["action_requests"],
        start=1,
    ):
        print(f"\n  动作 {index}：{action['name']}")
        print(f"  说明：{action.get('description', '无')}")
        print(
            "  参数："
            + json.dumps(
                action["args"],
                ensure_ascii=False,
                indent=2,
            )
        )


def _ask_for_decisions(
    interrupt_value: dict[str, Any],
) -> dict[str, list[dict[str, str]]]:
    """在终端收集 approve/reject 决策。"""

    decisions: list[dict[str, str]] = []

    for action in interrupt_value["action_requests"]:
        answer = input(
            f"\n是否批准执行 {action['name']}？[y/N] "
        ).strip().lower()

        if answer in {"y", "yes", "批准"}:
            decisions.append({"type": "approve"})
        else:
            reason = input("请输入拒绝原因（可以留空）：").strip()
            decision: dict[str, str] = {"type": "reject"}
            if reason:
                decision["message"] = reason
            decisions.append(decision)

    return {"decisions": decisions}


def invoke_helpdesk(
    agent: Runnable,
    *,
    user_message: str,
    context: HelpdeskContext,
    thread_id: str,
    allow_review: bool,
) -> dict[str, Any]:
    """调用 Agent，并在需要时处理 Human-in-the-loop 中断。"""

    config = {
        "configurable": {
            # 相同 thread_id 会读取相同的短期会话记忆。
            "thread_id": thread_id,
        }
    }

    result = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": user_message,
                }
            ]
        },
        config=config,
        context=context,
    )

    # HITL 发生时，Agent 不会执行敏感工具，而是返回 __interrupt__。
    # 批准或拒绝后，通过 Command(resume=...) 从原位置继续执行。
    while interrupts := result.get("__interrupt__"):
        interrupt_value = interrupts[0].value
        _print_pending_actions(interrupt_value)

        if not allow_review:
            print("\n非交互模式不会自动批准写操作，工单尚未创建。")
            return result

        hitl_response = _ask_for_decisions(interrupt_value)
        result = agent.invoke(
            Command(resume=hitl_response),
            config=config,
            context=context,
        )

    return result


def print_agent_result(result: dict[str, Any]) -> None:
    """显示本轮工具轨迹和最终回答。"""

    messages = result.get("messages", [])

    if not messages:
        return

    # Checkpointer 会让 result 包含当前 thread 的完整消息历史。
    # 去重后展示“当前会话调用过的工具”，避免把历史工具误标成本轮工具。
    tool_names = list(
        dict.fromkeys(
            tool_call["name"]
            for message in messages
            for tool_call in getattr(message, "tool_calls", [])
        )
    )

    if tool_names:
        print(f"\n当前会话调用过的工具：{', '.join(tool_names)}")

    print(f"\n助手：{messages[-1].text}\n")


def run_interactive_cli(
    agent: Runnable,
    *,
    context: HelpdeskContext,
) -> None:
    """启动支持多轮对话、短期记忆和 HITL 的终端程序。"""

    thread_id = f"helpdesk-{uuid4().hex}"

    print(
        "\n企业 IT 服务台助手已启动。\n"
        "示例：VPN 一直连接超时，应该怎么办？\n"
        "命令：/new 开始新会话，/exit 退出。\n"
    )

    while True:
        user_message = input("员工：").strip()

        if not user_message:
            continue

        if user_message.lower() in EXIT_COMMANDS:
            print("已退出 IT 服务台。")
            return

        if user_message.lower() == "/new":
            thread_id = f"helpdesk-{uuid4().hex}"
            print("已开始一个没有历史消息的新会话。\n")
            continue

        result = invoke_helpdesk(
            agent,
            user_message=user_message,
            context=context,
            thread_id=thread_id,
            allow_review=True,
        )
        print_agent_result(result)


__all__ = [
    "invoke_helpdesk",
    "print_agent_result",
    "run_interactive_cli",
]
