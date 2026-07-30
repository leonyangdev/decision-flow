from langchain.agents import create_agent

from app.models.chat import create_chat_model


def main() -> None:
    model = create_chat_model()

    # 两个独立 agent：researcher 先整理事实，writer 再负责写最终回答。
    researcher = create_agent(
        model=model,
        tools=[],
        system_prompt="你是研究员。请整理事实要点，不确定的信息不要编造。",
    )
    writer = create_agent(
        model=model,
        tools=[],
        system_prompt="你是写作者。请根据研究结果写出简洁、清楚的中文回答。",
    )

    research_response = researcher.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": "请整理雨天骑车出行需要注意的事实。",
                }
            ]
        }
    )
    research_result = research_response["messages"][-1].content
    print("研究结果：", research_result)

    # 最基础的协作：把第一个 agent 的结果作为第二个 agent 的输入。
    final_response = writer.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": f"请根据以下研究结果给出出行建议：\n{research_result}",
                }
            ]
        }
    )
    print("最终回答：", final_response["messages"][-1].content)


if __name__ == "__main__":
    main()
