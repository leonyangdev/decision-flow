from langchain_core.tools import tool


@tool
def execute_sql(query: str) -> None:
    """执行SQL查询（模拟）。"""
    print(f"执行SQL查询: {query}")
    return None


__all__ = ["execute_sql"]
