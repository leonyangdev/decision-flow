from decimal import Context
from pathlib import Path

from langchain_core.runnables import RunnableConfig
from langchain_core.tools import tool
from langgraph.prebuilt.tool_node import ToolRuntime
from pydantic import BaseModel, Field


class WriteFileInput(BaseModel):
    """write_file 工具的输入参数。"""

    content: str = Field(
        min_length=1,
        description="要写入 decision.txt 的完整最终文本，至少包含 1 个字符。",
    )


@tool(args_schema=WriteFileInput)
def write_file(
    content: str,
    runtime: ToolRuntime[Context],
    config: RunnableConfig,
) -> str:
    """将已经准备好的完整调查结论写入固定的 decision.txt。

    当调查结论已准备好时调用。文件固定写入与 test.py 相同目录下的 decision.txt，
    如果同名文件已存在，会覆盖原有内容。成功时返回“已成功写入 decision.txt”；
    工具参数校验会拒绝空内容。
    """
    configurable = config.get("configurable") or {}
    thread_id = configurable.get("thread_id", "未知")
    print(f"write_file 收到当前会话标识：{thread_id}")

    output_path = Path(__file__).resolve().parents[1] / "decision.txt"
    output_path.write_text(content, encoding="utf-8")
    return "已成功写入 decision.txt"


__all__ = ["WriteFileInput", "write_file"]
