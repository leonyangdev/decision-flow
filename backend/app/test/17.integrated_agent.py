"""用途：综合展示主 agent 选择普通工具、MCP 工具或子 agent 后汇总。"""

import asyncio
import sys
from pathlib import Path

from langchain.agents import create_agent
from langchain.tools import tool

from app.models.chat import create_chat_model


@tool
def get_mock_weather(city: str) -> str:
    """读取教学用的本地模拟天气。"""
    return f"{city}：小雨，18°C。"


def make_research_tool(research_agent):
    """把子 agent 包装成主 agent 可委派的工具。"""

    @tool
    def ask_research_agent(question: str) -> str:
        """委派研究任务，并返回摘要。"""
        result = research_agent.invoke(
            {"messages": [{"role": "user", "content": question}]}
        )
        return result["messages"][-1].content

    return ask_research_agent


async def main() -> None:
    # MCP 运行条件：依赖已安装，且第十个本地 stdio server 文件存在。
    from langchain_mcp_adapters.client import MultiServerMCPClient

    model = create_chat_model()
    research_agent = create_agent(
        model=model,
        tools=[],
        system_prompt="你是研究子 agent。请返回简短事实摘要，不确定时不要编造。",
    )
    research_tool = make_research_tool(research_agent)

    mcp_client = MultiServerMCPClient(
        {
            "local_math": {
                "transport": "stdio",
                "command": sys.executable,
                "args": [
                    str(Path(__file__).with_name("10.mcp.py")),
                    "--server",
                ],
            }
        }
    )
    mcp_tools = await mcp_client.get_tools()

    # 主 agent 同时看到普通工具、MCP 工具和子 agent 工具，自行按问题选择。
    main_agent = create_agent(
        model=model,
        tools=[get_mock_weather, research_tool, *mcp_tools],
        system_prompt="根据用户问题选择所需能力，收集结果后统一给出最终回答。",
    )
    result = await main_agent.ainvoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": (
                        "请查看北京模拟天气，委派研究员整理雨天骑行要点，"
                        "再用 MCP add 计算 2 条装备提醒加 3 条安全提醒共几条，"
                        "最后综合回答。"
                    ),
                }
            ]
        }
    )
    print(result["messages"][-1].content)


if __name__ == "__main__":
    asyncio.run(main())
