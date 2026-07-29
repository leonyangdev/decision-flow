import logging

from app.core.config import settings
from app.core.exceptions import ModelTimeoutError
from app.core.logging import setup_logging

# print(settings.model_dump_json(indent=2))

error = ModelTimeoutError(
    "DashScope request timed out after 60 seconds",
    details={
        "provider": "dashscope",
        "model": "qwen3.7-plus",
        "timeout_seconds": 60,
    },
)

print(error)
print(error.to_dict())

def main() -> None:
    # 必须尽早初始化一次。
    setup_logging()

    logger = logging.getLogger(__name__)

    logger.debug("这是 DEBUG 日志")
    logger.info("DecisionFlow 正在启动")
    logger.warning("这是一条警告日志")
    logger.error("这是一条错误日志")
    logger.critical("这是一条严重错误日志")


if __name__ == "__main__":
    main()
