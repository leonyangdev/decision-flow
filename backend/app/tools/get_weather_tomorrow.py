from typing import Any

from langchain_core.tools import tool


@tool
def get_weather_tomorrow(city: str) -> dict[str, Any]:
    """返回明天天气（模拟数据）。"""
    data = {
        "北京": {"condition": "rain", "temp": 24},
        "上海": {"condition": "sunny", "temp": 31},
        "杭州": {"condition": "cloudy", "temp": 28},
    }
    return data.get(city, {"condition": "unknown", "temp": 26})


__all__ = ["get_weather_tomorrow"]
