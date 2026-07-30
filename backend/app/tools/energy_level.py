import random

from langchain_core.tools import tool


@tool
def energy_level() -> int:
    """今天精力值（0-100，模拟）。"""
    return random.randint(40, 95)


__all__ = ["energy_level"]
