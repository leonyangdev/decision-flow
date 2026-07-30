from langchain.agents import create_agent
from langchain.tools import ToolRuntime, tool

from app.models.chat import create_chat_model


THREAD_ID = "runtime-demo-thread"


@tool
def show_current_thread(runtime: ToolRuntime) -> str:
    """读取当前调用的 thread_id。"""
    # runtime 由框架自动注入，不是模型可见的工具参数。
    configurable = runtime.config.get("configurable") or {}
    thread_id = configurable.get("thread_id", "未提供")
    return f"当前会话标识是：{thread_id}"


def main() -> None:
    agent = create_agent(
        model=create_chat_model(),
        tools=[show_current_thread],
    )
    config = {"configurable": {"thread_id": THREAD_ID}}

    result = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": "请调用 show_current_thread 工具告诉我当前会话标识。",
                }
            ]
        },
        config=config,
    )
    print(result["messages"][-1].content)


if __name__ == "__main__":
    main()
