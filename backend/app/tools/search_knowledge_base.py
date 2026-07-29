import json
from pathlib import Path
from typing import Any

from langchain.tools import tool


KNOWLEDGE_FILE = (
    Path(__file__).resolve().parents[1] / "data" / "knowledge_base.json"
)


@tool
def search_knowledge_base(query: str) -> dict[str, Any]:
    """搜索企业 IT 故障知识库，返回与用户问题最相关的处理步骤。"""

    payload = json.loads(KNOWLEDGE_FILE.read_text(encoding="utf-8"))
    normalized_query = query.strip().lower()
    matches: list[tuple[int, dict[str, Any]]] = []

    for article in payload["articles"]:
        # 标题命中比普通关键词命中更重要，因此给予更高权重。
        title_score = 3 if article["title"].lower() in normalized_query else 0
        keyword_score = sum(
            keyword.lower() in normalized_query
            for keyword in article["keywords"]
        )
        score = title_score + keyword_score

        if score > 0:
            matches.append((score, article))

    matches.sort(key=lambda item: item[0], reverse=True)

    if not matches:
        return {
            "found": False,
            "message": "知识库中没有找到直接相关的处理文档。",
            "data_notice": payload["data_notice"],
        }

    return {
        "found": True,
        "articles": [
            {
                "id": article["id"],
                "title": article["title"],
                "steps": article["steps"],
            }
            for _, article in matches[:3]
        ],
        "data_notice": payload["data_notice"],
    }


__all__ = [
    "search_knowledge_base",
]
