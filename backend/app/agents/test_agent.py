from langchain.agents import create_agent

from app.models.chat import create_chat_model
from app.tools.energy_level import energy_level
from app.tools.execute_sql import execute_sql
from app.tools.get_weather_tomorrow import get_weather_tomorrow
from app.tools.has_umbrella import has_umbrella
from app.tools.write_file import write_file
from langgraph.checkpoint.memory import InMemorySaver
from app.middleware.test_middleware import TestMiddleware
from langchain.agents.middleware import HumanInTheLoopMiddleware

chat_model = create_chat_model()

test_agent = create_agent(
    model=chat_model,
    tools=[get_weather_tomorrow, has_umbrella, energy_level, write_file, execute_sql],
    checkpointer=InMemorySaver(),
    middleware=[
        TestMiddleware(),
        HumanInTheLoopMiddleware(
            interrupt_on={
                "write_file": {
                    "allowed_decisions": ["approve", "edit", "reject"]
                },
            },
            description_prefix="Tool execution pending approval",
        ),
    ],
    store=InMemorySaver(),
)

__all__ = ["test_agent"]