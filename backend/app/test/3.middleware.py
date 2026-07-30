from langchain.agents import create_agent
from rich import print as rprint


from app.agents.test_agent import chat_model
from app.middleware.test_middleware import TestMiddleware
from app.tools.energy_level import energy_level
from app.tools.execute_sql import execute_sql
from app.tools.get_weather_tomorrow import get_weather_tomorrow
from app.tools.has_umbrella import has_umbrella
from app.tools.write_file import write_file


messages = [
    {
        "role": "system",
        "content": (
            "你是一个强大的智能助手,你善于调用工具，擅长分析和解决用户的问题，回答使用简体中文。"
        ),
    },
    {
        "role": "user",
        "content": "我明天要不要出门？我在北京，我有伞",
    },
]

agent = create_agent(
    model=chat_model,
    tools=[get_weather_tomorrow, has_umbrella, energy_level, write_file, execute_sql],
    middleware=[
        TestMiddleware()
    ]
)

response = agent.invoke({"messages": messages})

rprint(response)
