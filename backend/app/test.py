import random
from typing import Any

from langchain.agents import create_agent
from langchain.agents.middleware import before_agent, SummarizationMiddleware
from langchain.agents.middleware.types import AgentMiddleware, AgentState
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.runtime import Runtime
from openrouter.components import Agent
from rich import print as rprint

from app.core.config import settings
from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage, ToolMessage, SystemMessage
from langchain_core.tools import tool
from langchain_core.utils.uuid import uuid7


@tool
def get_weather_tomorrow(city: str) -> dict[str, Any]:
    """返回明天天气（模拟数据）。"""
    data = {
        "北京": {"condition": "rain", "temp": 24},
        "上海": {"condition": "sunny", "temp": 31},
        "杭州": {"condition": "cloudy", "temp": 28},
    }
    return data.get(city, {"condition": "unknown", "temp": 26})


@tool
def has_umbrella(umbrella_available: bool) -> bool:
    """是否有伞可用。"""
    return umbrella_available


@tool
def energy_level() -> int:
    """今天精力值（0-100，模拟）。"""
    return random.randint(40, 95)


class TestMiddleware(AgentMiddleware):
    def before_agent(
        self, state: AgentState, runtime: Runtime
    ) -> dict[str, Any] | None:
        state["messages"][-1].content

        print("====before_agent====")

        return None

    def after_agent(self, state: AgentState, runtime: Runtime) -> dict[str, Any] | None:
        state["messages"][-1].content

        print("====after_agent====")

        return None

    def before_model(
        self, state: AgentState, runtime: Runtime
    ) -> dict[str, Any] | None:
        state["messages"][-1].content

        print("====before_model====")

        return None

    def after_model(self, state: AgentState, runtime: Runtime) -> dict[str, Any] | None:
        state["messages"][-1].content

        print("====after_model====")

        return None


model = init_chat_model(
    model=settings.model_name,
    api_key=settings.model_api_key,
    base_url=settings.model_base_url,
)

agent = create_agent(
    model,
    tools=[get_weather_tomorrow, has_umbrella, energy_level],
    checkpointer=InMemorySaver(),
    middleware=[
        TestMiddleware(),
        SummarizationMiddleware(
            model=model,
            trigger=("tokens", 10),
            keep=("messages", 12),
        ),
    ],
)

messages = [
    {
        "role": "system",
        "content": "你是一个个人助手，请根据用户的问题和工具调用结果给出回答，精力值工具必须查看。请使用中文",
    },
    {
        "role": "user",
        "content": "我明天要不要出门？我在北京，我有伞",
    },
]

config = {"configurable": {"thread_id": str(uuid7())}}
response = agent.invoke({"messages": messages}, config)
# 打印最后一步的输出
last_message = response.get("messages")[-1]
print(last_message.content)

rprint(response)
