import json
from pathlib import Path
from typing import Any

from langchain.tools import tool


STATUS_FILE = Path(__file__).resolve().parents[1] / "data" / "service_status.json"


@tool
def check_service_status(service_name: str) -> dict[str, Any]:
    """查询企业 IT 服务状态，例如 VPN、邮箱、Wi-Fi 或代码托管平台。"""

    # 当前项目使用本地 JSON 模拟企业状态中心。以后接入真实监控 API 时，
    # 只需要替换这个工具内部的实现，Agent 的调用方式不需要改变。
    payload = json.loads(STATUS_FILE.read_text(encoding="utf-8"))
    normalized_query = service_name.strip().lower()

    for service in payload["services"]:
        searchable_names = [
            service["name"].lower(),
            *(alias.lower() for alias in service["aliases"]),
        ]

        if any(
            normalized_query in name or name in normalized_query
            for name in searchable_names
        ):
            return {
                "found": True,
                "service": service["name"],
                "status": service["status"],
                "message": service["message"],
                "updated_at": service["updated_at"],
                "data_notice": payload["data_notice"],
            }

    return {
        "found": False,
        "message": f"没有找到名为“{service_name}”的服务。",
        "available_services": [
            service["name"] for service in payload["services"]
        ],
        "data_notice": payload["data_notice"],
    }


__all__ = [
    "check_service_status",
]
