from langchain.agents import create_agent
from langchain.tools import ToolRuntime, tool
from langgraph.store.memory import InMemoryStore

from app.models.chat import create_chat_model
from rich import print as rprint


# 为了让示例聚焦 Store，这里使用固定位置；它不支持多用户隔离。
PREFERENCE_NAMESPACE = ("long_memory_demo",)
PREFERENCE_KEY = "preference"


@tool
def save_preference(preference: str, runtime: ToolRuntime) -> str:
    """保存用户偏好，供之后的 agent 调用读取。"""
    if runtime.store is None:
        return "保存失败：当前没有配置 store。"

    runtime.store.put(
        PREFERENCE_NAMESPACE,
        PREFERENCE_KEY,
        {"preference": preference},
    )
    return (
        f"已保存偏好：{preference}。"
        "本示例使用固定存储位置，不支持多用户隔离。"
    )


@tool
def read_preference(runtime: ToolRuntime) -> str:
    """读取之前保存在 Store 中的用户偏好。"""
    if runtime.store is None:
        return "读取失败：当前没有配置 store。"

    item = runtime.store.get(PREFERENCE_NAMESPACE, PREFERENCE_KEY)
    if item is None:
        return "尚未保存偏好。本示例使用固定存储位置，不支持多用户隔离。"

    preference = item.value["preference"]
    return (
        f"已读取偏好：{preference}。"
        "本示例使用固定存储位置，不支持多用户隔离。"
    )


def main() -> None:
    store = InMemoryStore()
    agent = create_agent(
        model=create_chat_model(),
        tools=[save_preference, read_preference],
        store=store,
    )

    first_result = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": (
                        "请调用 save_preference 工具，保存我的偏好："
                        "我喜欢简洁的中文回答。"
                    ),
                }
            ]
        }
    )
    print("第一轮：", first_result["messages"][-1].content)

    second_result = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": (
                        "请调用 read_preference 工具，读取之前保存的偏好并告诉我。"
                    ),
                }
            ]
        }
    )
    print("第二轮：", second_result["messages"][-1].content)

if __name__ == "__main__":
    main()
