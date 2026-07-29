"""
DecisionFlow 全局日志配置模块。

主要职责
--------
1. 为整个项目提供统一的日志配置。
2. 所有环境使用易读的普通文本日志。
3. 根据 settings.log_level 动态设置日志等级。
4. 统一降低第三方库的日志噪声。
5. 避免重复初始化日志 Handler。

使用原则
--------
应用入口调用一次：

    from app.core.logging import setup_logging

    setup_logging()

其他模块只需要：

    import logging

    logger = logging.getLogger(__name__)

不要在每个模块中重复调用 setup_logging()。
"""

from __future__ import annotations

import logging
import logging.config
from typing import Any, Final

from app.core.config import settings

# ---------------------------------------------------------------------------
# 日志格式
# ---------------------------------------------------------------------------

# 普通文本日志格式。
#
# 主要用于：
# - testing 环境
# - production 环境
# - Docker 容器日志
# - 云平台日志采集
#
# 示例：
# 2026-07-29 21:30:12 | INFO     | app.core.model | Model initialized
PLAIN_LOG_FORMAT: Final[str] = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"


# 普通日志时间格式。
DATE_FORMAT: Final[str] = "%Y-%m-%d %H:%M:%S"


# ---------------------------------------------------------------------------
# 第三方日志降噪
# ---------------------------------------------------------------------------

# 以下第三方库在 DEBUG 或 INFO 模式下可能输出大量底层细节，
# 例如 HTTP 连接建立、请求发送、连接池状态等。
#
# 第一版默认将它们设置为 WARNING。
#
# 当需要排查网络问题时，可以临时调整成 DEBUG：
#
#     logging.getLogger("httpx").setLevel(logging.DEBUG)
#
THIRD_PARTY_LOG_LEVELS: Final[dict[str, str]] = {
    "httpx": "WARNING",
    "httpcore": "WARNING",
    "openai": "WARNING",
    "langchain_openai": "WARNING",
    "urllib3": "WARNING",
    "asyncio": "WARNING",
}


# 标记日志系统是否已经完成初始化。
#
# 避免 setup_logging() 被意外调用多次时反复重新配置。
_logging_configured = False


def _build_third_party_loggers() -> dict[str, dict[str, Any]]:
    """
    构建第三方 Logger 配置。

    Returns
    -------
    返回符合 logging.config.dictConfig 要求的 logger 配置字典。

    propagate=True 表示：
        第三方日志会继续交给根 Logger 的 Handler 输出，
        从而保持整个项目日志格式统一。

    handlers=[] 表示：
        第三方 Logger 不单独绑定自己的 Handler，
        防止同一条日志重复输出。
    """

    return {
        logger_name: {
            "level": logger_level,
            "handlers": [],
            "propagate": True,
        }
        for logger_name, logger_level in THIRD_PARTY_LOG_LEVELS.items()
    }


def _build_plain_handler(log_level: str) -> dict[str, Any]:
    """
    构建测试和生产环境使用的普通 StreamHandler。

    普通文本日志没有 ANSI 颜色代码，更适合：

    - Docker 日志
    - Kubernetes 日志
    - 云平台日志采集
    - CI 测试输出
    - 文件日志分析

    Parameters
    ----------
    log_level:
        当前日志等级。
    """

    return {
        "class": "logging.StreamHandler",
        "level": log_level,
        "formatter": "plain",
        # 输出到标准输出。
        #
        # Docker 和大多数云平台都会自动收集 stdout。
        "stream": "ext://sys.stdout",
    }


def _build_logging_config() -> dict[str, Any]:
    """
    构建整个 DecisionFlow 的 logging 配置字典。

    所有环境统一使用普通文本 Handler，保持终端输出紧凑、清晰。

    Returns
    -------
    一个可以传给 logging.config.dictConfig() 的字典。
    """

    # Settings 已通过 Literal 约束日志等级。
    # upper() 可以保证传入 logging 的值格式统一。
    log_level = settings.log_level.upper()

    console_handler = _build_plain_handler(log_level)

    return {
        # dictConfig 配置格式的固定版本，目前必须写 1。
        "version": 1,
        # 不禁用已有的第三方 Logger。
        #
        # 如果设置为 True，FastAPI、Uvicorn、LangChain 等已有 Logger
        # 可能被意外关闭。
        "disable_existing_loggers": False,
        # 日志格式定义。
        "formatters": {
            "plain": {
                "format": PLAIN_LOG_FORMAT,
                "datefmt": DATE_FORMAT,
            },
        },
        # 当前项目只使用一个统一的 console Handler。
        "handlers": {
            "console": console_handler,
        },
        # 第三方日志等级配置。
        "loggers": _build_third_party_loggers(),
        # 根 Logger 配置。
        #
        # 所有使用 logging.getLogger(__name__) 创建的 Logger，
        # 如果没有自己的 Handler，最终都会交给 root 输出。
        "root": {
            "level": log_level,
            "handlers": ["console"],
        },
    }


def setup_logging(*, force: bool = False) -> None:
    """
    初始化 DecisionFlow 全局日志系统。

    该函数应该在应用入口最早的位置调用一次。

    Parameters
    ----------
    force:
        是否强制重新配置日志。

        默认 False：
            已初始化时直接返回。

        设置 True：
            重新执行 dictConfig。

        force=True 主要用于测试或需要动态修改日志等级的场景。

    示例
    ----
    普通初始化：

        setup_logging()

    测试中强制重新加载：

        setup_logging(force=True)
    """

    global _logging_configured

    # 已经配置且没有要求强制刷新时，直接返回。
    if _logging_configured and not force:
        return

    logging_config = _build_logging_config()

    # 应用集中式日志配置。
    logging.config.dictConfig(logging_config)

    # 将 Python warnings 模块产生的警告转发到 logging。
    #
    # 例如：
    # - DeprecationWarning
    # - RuntimeWarning
    # - 第三方库弃用警告
    logging.captureWarnings(True)

    _logging_configured = True

    logger = logging.getLogger(__name__)

    logger.debug(
        "Logging initialized: environment=%s, level=%s, handler=%s",
        settings.app_env,
        settings.log_level,
        "StreamHandler",
    )


def get_logger(name: str) -> logging.Logger:
    """
    获取指定名称的 Logger。

    这个函数不是必须使用的。

    以下两种方式效果相同：

        logger = logging.getLogger(__name__)

    或：

        logger = get_logger(__name__)

    提供该函数的主要目的是让日志获取方式更加统一。

    Parameters
    ----------
    name:
        Logger 名称，通常传入当前模块的 __name__。

    Returns
    -------
    logging.Logger
        Python 标准库 Logger 实例。
    """

    return logging.getLogger(name)


__all__ = [
    "setup_logging",
    "get_logger",
]
