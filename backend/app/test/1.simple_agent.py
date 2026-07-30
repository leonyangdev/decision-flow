from langchain.agents import create_agent
from rich import print as rprint

from app.agents.test_agent import chat_model

messages = [
    {
        "role": "system",
        "content": (
            "你是一个强大的智能助手！"
        ),
    },
    {
        "role": "user",
        "content": "请你介绍一些你自己！",
    },
]

agent = create_agent(
    model=chat_model
)

response = agent.invoke({"messages": messages})

rprint(response)
