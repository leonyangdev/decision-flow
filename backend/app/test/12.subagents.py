"""用途：学习主 agent 把研究任务委派给一个子 agent。"""

from langchain.agents import create_agent
from langchain.tools import tool

from app.models.chat import create_chat_model
from rich import print as rprint


def make_research_tool(research_agent):
    """把 research 子 agent 包装成主 agent 可调用的工具。"""

    @tool
    def ask_research_agent(question: str) -> str:
        """委派研究任务，并返回简短摘要。"""
        result = research_agent.invoke(
            {"messages": [{"role": "user", "content": question}]}
        )
        return result["messages"][-1].content

    return ask_research_agent


def main() -> None:
    model = create_chat_model()
    research_agent = create_agent(
        model=model,
        tools=[],
        system_prompt="你是研究子 agent。请返回简短的事实摘要，不确定时不要编造。",
    )

    research_tool = make_research_tool(research_agent)
    main_agent = create_agent(
        model=model,
        tools=[research_tool],
        system_prompt="你是主 agent。需要事实时调用研究工具，再根据摘要回答用户。",
    )

    result = main_agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": "请简要说明雨天骑车需要注意什么。",
                }
            ]
        }

    )
    print(result["messages"][-1].content)

    rprint(result)


if __name__ == "__main__":
    main()
