"""用途：学习单个 agent 按需加载专业 skill。"""

from typing import Literal

from langchain.agents import create_agent
from langchain.tools import tool

from app.models.chat import create_chat_model


SKILLS = {
    "concise_answer": "只保留三个最重要的要点，每点一句话。",
    "step_by_step": "按先后顺序列出步骤，并说明每一步的目的。",
}


@tool
def load_skill(
    skill_name: Literal["concise_answer", "step_by_step"],
) -> str:
    """加载一个专业提示；skill 是知识，不是子 agent。"""
    return SKILLS[skill_name]


def main() -> None:
    agent = create_agent(
        model=create_chat_model(),
        tools=[load_skill],
        system_prompt="先按用户要求调用 load_skill，再应用返回的专业提示回答。",
    )
    result = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": "请加载 concise_answer skill，介绍雨天骑车注意事项。",
                }
            ]
        }
    )
    print(result["messages"][-1].content)


if __name__ == "__main__":
    main()
