"""用途：学习 Python router 在调用模型前确定目标 agent。"""

from typing import Literal

from langchain.agents import create_agent

from app.models.chat import create_chat_model


def choose_route(user_input: str) -> Literal["weather", "travel"]:
    """用简单关键词做确定性分类，不调用模型。"""
    weather_keywords = ("天气", "下雨", "气温")
    if any(keyword in user_input for keyword in weather_keywords):
        return "weather"
    return "travel"


def main() -> None:
    model = create_chat_model()
    agents = {
        "weather": create_agent(
            model=model,
            tools=[],
            system_prompt="你是天气 agent，只回答天气相关问题。",
        ),
        "travel": create_agent(
            model=model,
            tools=[],
            system_prompt="你是出行 agent，只回答出行安排问题。",
        ),
    }

    user_input = "明天有雨吗？"
    route = choose_route(user_input)
    # router 先分发，再由被选中的一个 agent 回答。
    result = agents[route].invoke(
        {"messages": [{"role": "user", "content": user_input}]}
    )
    print(f"路由到 {route}：{result['messages'][-1].content}")


if __name__ == "__main__":
    main()
