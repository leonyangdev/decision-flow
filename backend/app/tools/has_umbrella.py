from langchain_core.tools import tool


@tool
def has_umbrella(umbrella_available: bool) -> bool:
    """是否有伞可用。"""
    return umbrella_available


__all__ = ["has_umbrella"]
