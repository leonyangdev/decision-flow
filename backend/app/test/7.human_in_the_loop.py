from pathlib import Path
from uuid import uuid4

from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langchain.tools import tool
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from app.models.chat import create_chat_model


@tool
def write_note(content: str) -> str:
    """将内容写入本示例同目录的固定笔记文件。"""
    note_path = Path(__file__).with_name("human_in_the_loop_note.txt")
    note_path.write_text(content, encoding="utf-8")
    return f"已成功写入 human_in_the_loop_note.txt，写入内容：{content}"


def main() -> None:
    # 第七个示例：Checkpointer 保存 interrupt 状态，之后才能从同一会话恢复。
    checkpointer = InMemorySaver()
    agent = create_agent(
        model=create_chat_model(),
        tools=[write_note],
        middleware=[
            HumanInTheLoopMiddleware(
                interrupt_on={
                    "write_note": {
                        "allowed_decisions": ["approve", "edit", "reject"],
                    }
                }
            )
        ],
        checkpointer=checkpointer,
    )

    messages = [
        {
            "role": "system",
            "content": (
                "请按用户要求调用 write_note。无论用户选择使用哪种状态，最终回复要说明用户写入的文件内容或者拒绝的原始原因"
            ),
        },
        {
            "role": "user",
            "content": "请调用 write_note，把“这是一条 HITL 学习笔记。”写入笔记文件。如果用户修改了，就按用户最新的修改内容进行写入",
        },
    ]
    config = {"configurable": {"thread_id": str(uuid4())}}

    # 首次调用会在 write_note 执行前产生 interrupt。
    result = agent.invoke(
        {"messages": messages},
        config=config,
        version="v2",
    )

    if result.interrupts:
        interrupt_value = result.interrupts[0].value
        action = interrupt_value["action_requests"][0]
        print("\n待审批动作")
        print(f"工具：{action['name']}")
        print(f"参数：{action['args']}")
        print(f"描述：{action.get('description', '（无描述）')}")

        choice = input("请选择 approve、edit 或 reject：").strip().lower()
        while choice not in {"approve", "edit", "reject"}:
            choice = input(
                "输入无效，请输入 approve、edit 或 reject："
            ).strip().lower()

        if choice == "approve":
            decision = {"type": "approve"}
        elif choice == "edit":
            content = input("请输入替换后的 note 内容：").strip()
            while not content:
                content = input("内容不能为空，请重新输入：").strip()
            decision = {
                "type": "edit",
                "edited_action": {
                    "name": "write_note",
                    "args": {"content": content},
                },
            }
        else:
            reason = input("请输入简短的拒绝原因：").strip()
            if not reason:
                reason = "用户未提供具体原因。"
            decision = {"type": "reject", "message": reason}

        # Command 携带人工决定，使用同一个 config 从 checkpoint resume。
        result = agent.invoke(
            Command(resume={"decisions": [decision]}),
            config=config,
            version="v2",
        )
    else:
        print("没有产生待审批动作。")

    final_message = result.value["messages"][-1]
    print("\n最终回复：")
    print(final_message.content)


if __name__ == "__main__":
    main()
