from langchain.agents import create_agent
from langchain.tools import ToolRuntime, tool
from pydantic import BaseModel

from app.models.chat import create_chat_model
from rich import print as rprint

class UserContext(BaseModel):
    """本次调用由应用传入的动态用户数据。"""

    user_id: str
    user_name: str


@tool
def greet_current_user(runtime: ToolRuntime[UserContext]) -> str:
    """向当前用户问好。"""
    # 这里只用 runtime.context 读取外部传入的 context。
    user = runtime.context
    return f"你好，{user.user_name}！你的用户标识是 {user.user_id}。"


def main() -> None:
    agent = create_agent(
        model=create_chat_model(),
        tools=[greet_current_user],
        context_schema=UserContext,
    )

    # context 是本次调用的外部动态数据，不是模型填写的工具参数。
    result = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": "请调用 greet_current_user 工具向当前用户问好。",
                }
            ]
        },
        context=UserContext(
            user_id="user_001",
            user_name="小明",
        ),
    )
    print(result["messages"][-1].content)
    rprint(result)



if __name__ == "__main__":
    main()
