from langchain.agents import create_agent

def get_weather(city: str) -> str:
    """获取城市天气"""
    return f"{city}今天天气晴朗，气温20℃，空气质量优。"


agent = create_agent(
    model="openai:gpt-5-mini",
    tools=[get_weather],
    system_prompt="你是一个智能助手！",
)

# Run the agent
agent.invoke(
    {"messages": [{"role": "user", "content": "今天北京天气如何？"}]}
)