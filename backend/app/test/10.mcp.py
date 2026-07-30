# 运行前需要安装 fastmcp 和 langchain-mcp-adapters；当前项目尚未安装。
# 本示例使用本地 stdio 通信，不需要外部 MCP 服务或密钥。

import asyncio
import sys
from pathlib import Path


def run_mcp_server() -> None:
    """第一步：启动提供 add 工具的本地 MCP server。"""
    from fastmcp import FastMCP

    mcp = FastMCP("Local Math")

    @mcp.tool()
    def add(a: int, b: int) -> int:
        """计算两个整数之和。"""
        return a + b

    mcp.run(transport="stdio")


async def run_mcp_client() -> None:
    """第二、三步：客户端加载 MCP 工具，再交给 agent 使用。"""
    from langchain.agents import create_agent
    from langchain_mcp_adapters.client import MultiServerMCPClient

    from app.models.chat import create_chat_model

    client = MultiServerMCPClient(
        {
            "local_math": {
                "transport": "stdio",
                "command": sys.executable,
                "args": [str(Path(__file__).resolve()), "--server"],
            }
        }
    )
    tools = await client.get_tools()
    agent = create_agent(
        model=create_chat_model(),
        tools=tools,
    )

    result = await agent.ainvoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": "请调用 MCP 的 add 工具计算 7 + 5。",
                }
            ]
        }
    )
    print(result["messages"][-1].content)


def main() -> None:
    if "--server" in sys.argv:
        run_mcp_server()
    else:
        asyncio.run(run_mcp_client())


if __name__ == "__main__":
    main()
