from langchain.agents import create_agent
from langchain.tools import ToolRuntime, tool
from langgraph.store.memory import InMemoryStore

from app.models.chat import create_chat_model


USER_A = "user_a"
USER_B = "user_b"
PREFERENCE_KEY = "preference"


def preference_namespace(user_id: str) -> tuple[str, str]:
    """把用户标识放入 namespace，实现不同用户之间的隔离。"""
    return ("users", user_id)


@tool
def save_preference(
    user_id: str,
    preference: str,
    runtime: ToolRuntime,
) -> str:
    """为指定用户保存偏好。"""
    if runtime.store is None:
        return "保存失败：当前没有配置 store。"

    runtime.store.put(
        preference_namespace(user_id),
        PREFERENCE_KEY,
        {"preference": preference},
    )
    return f"已为 {user_id} 保存偏好：{preference}"


@tool
def read_preference(user_id: str, runtime: ToolRuntime) -> str:
    """读取指定用户之前保存的偏好。"""
    if runtime.store is None:
        return "读取失败：当前没有配置 store。"

    item = runtime.store.get(
        preference_namespace(user_id),
        PREFERENCE_KEY,
    )
    if item is None:
        return f"{user_id} 尚未保存偏好。"

    return f"{user_id} 的偏好是：{item.value['preference']}"


def main() -> None:
    store = InMemoryStore()
    agent = create_agent(
        model=create_chat_model(),
        tools=[save_preference, read_preference],
        store=store,
    )

    # 四次调用共用同一个 Store；namespace 中的 user_id 负责隔离数据。
    steps = [
        (
            "保存 user_a",
            f"请调用 save_preference，为 {USER_A} 保存偏好：喜欢简洁的中文回答。",
        ),
        (
            "保存 user_b",
            f"请调用 save_preference，为 {USER_B} 保存偏好：喜欢详细的代码示例。",
        ),
        (
            "读取 user_a",
            f"请调用 read_preference，读取 {USER_A} 的偏好。",
        ),
        (
            "读取 user_b",
            f"请调用 read_preference，读取 {USER_B} 的偏好。",
        ),
    ]

    for label, prompt in steps:
        result = agent.invoke(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": prompt,
                    }
                ]
            }
        )
        print(f"{label}：{result['messages'][-1].content}")


if __name__ == "__main__":
    main()
