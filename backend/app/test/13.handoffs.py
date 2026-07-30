"""用途：用最小教学骨架学习角色之间的 handoff。"""

from langchain.agents import create_agent

from app.models.chat import create_chat_model


def handoff_to_expert() -> str:
    """把当前角色从接待切换为专家。"""
    return "expert"


def main() -> None:
    model = create_chat_model()
    agents = {
        "reception": create_agent(
            model=model,
            tools=[],
            system_prompt="你是接待员。简短确认问题，并说明将转交专家。",
        ),
        "expert": create_agent(
            model=model,
            tools=[],
            system_prompt="你是骑行专家。直接面对用户并给出简短建议。",
        ),
    }

    active_role = "reception"
    first_result = agents[active_role].invoke(
        {"messages": [{"role": "user", "content": "雨天骑车安全吗？"}]}
    )
    print("接待回复：", first_result["messages"][-1].content)

    # handoff 改变控制权；与 subagents 不同，专家下一轮直接面对用户。
    active_role = handoff_to_expert()
    second_result = agents[active_role].invoke(
        {"messages": [{"role": "user", "content": "请给我具体的安全建议。"}]}
    )
    print("专家回复：", second_result["messages"][-1].content)


if __name__ == "__main__":
    main()
