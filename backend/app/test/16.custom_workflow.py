"""用途：学习开发者用 StateGraph 固定两个节点的执行顺序。"""

from typing import TypedDict

from langchain.agents import create_agent
from langgraph.graph import END, START, StateGraph

from app.models.chat import create_chat_model


class WorkflowState(TypedDict):
    question: str
    prepared_prompt: str
    answer: str


def prepare_question(state: WorkflowState) -> dict[str, str]:
    """节点一：开发者先整理输入。"""
    return {
        "prepared_prompt": f"请用三个简短要点回答：{state['question']}",
    }


def build_workflow(agent):
    def call_agent(state: WorkflowState) -> dict[str, str]:
        """节点二：agent 根据整理后的输入回答。"""
        result = agent.invoke(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": state["prepared_prompt"],
                    }
                ]
            }
        )
        return {"answer": result["messages"][-1].content}

    builder = StateGraph(WorkflowState)
    builder.add_node("prepare", prepare_question)
    builder.add_node("agent", call_agent)
    builder.add_edge(START, "prepare")
    builder.add_edge("prepare", "agent")
    builder.add_edge("agent", END)
    return builder.compile()


def main() -> None:
    agent = create_agent(
        model=create_chat_model(),
        tools=[],
    )
    workflow = build_workflow(agent)
    result = workflow.invoke(
        {
            "question": "雨天骑车需要注意什么？",
            "prepared_prompt": "",
            "answer": "",
        }
    )
    print(result["answer"])


if __name__ == "__main__":
    main()
