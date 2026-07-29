from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class HelpdeskContext:
    """一次 Agent 调用所需的员工上下文。

    Context 由应用程序传入，不由模型生成。工具可以通过 ToolRuntime
    读取这些字段，因此 employee_id 不需要出现在工具的公开参数中。
    """

    employee_id: str
    employee_name: str
    department: str
    office: str = "上海办公室"


__all__ = [
    "HelpdeskContext",
]
