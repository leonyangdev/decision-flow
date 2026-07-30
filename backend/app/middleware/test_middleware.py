from typing import Any, Callable

from langchain.agents.middleware.types import (
    AgentMiddleware,
    AgentState,
    ModelRequest,
    ModelResponse,
)
from langchain_core.messages import ToolMessage
from langgraph.prebuilt.tool_node import ToolCallRequest
from langgraph.runtime import Runtime
from langgraph.types import Command


class TestMiddleware(AgentMiddleware):
    def before_agent(
            self, state: AgentState, runtime: Runtime
    ) -> dict[str, Any] | None:
        state["messages"][-1].content

        print("====before_agent====")

        return None

    def after_agent(self, state: AgentState, runtime: Runtime) -> dict[str, Any] | None:
        state["messages"][-1].content

        print("====after_agent====")

        return None

    def before_model(
            self, state: AgentState, runtime: Runtime
    ) -> dict[str, Any] | None:
        state["messages"][-1].content

        print("====before_model====")

        return None

    def after_model(self, state: AgentState, runtime: Runtime) -> dict[str, Any] | None:
        state["messages"][-1].content

        print("====after_model====")

        return None

    def wrap_model_call(
            self,
            request: ModelRequest,
            handler: Callable[[ModelRequest], ModelResponse],
    ) -> ModelResponse:
        print("====wrap_model_call====")
        return handler(request)

    def wrap_tool_call(
        self,
        request: ToolCallRequest,
        handler: Callable[[ToolCallRequest], ToolMessage | Command[Any]],
    ) -> ToolMessage | Command[Any]:
        print(f"====wrap_tool_call===={ request.tool.name }")
        return handler(request)


__all__ = ["TestMiddleware"]
