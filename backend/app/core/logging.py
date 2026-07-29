"""
DecisionFlow 全局日志配置模块。

主要职责
--------
1. 为整个项目提供统一的日志配置。
2. 开发环境使用 Rich 输出彩色日志。
3. 测试、生产环境使用普通文本日志。
4. 根据 settings.log_level 动态设置日志等级。
5. 统一降低第三方库的日志噪声。
6. 支持 Rich 彩色异常堆栈。
7. 避免重复初始化日志 Handler。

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


# RichHandler 已经会单独显示：
# - 时间
# - 日志级别
# - 文件路径
#
# 因此 Formatter 中只需要保留 Logger 名称和消息，
# 避免时间、级别重复出现。
#
# 示例：
# 21:30:12  INFO  app.core.model | Model initialized  model.py:42
RICH_LOG_FORMAT: Final[str] = "%(name)s | %(message)s"


# 普通日志时间格式。
DATE_FORMAT: Final[str] = "%Y-%m-%d %H:%M:%S"


# Rich 日志时间格式。
RICH_DATE_FORMAT: Final[str] = "%H:%M:%S"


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


def _build_rich_handler(log_level: str) -> dict[str, Any]:
    """
    构建开发环境使用的 RichHandler。

    RichHandler 会自动为以下内容添加颜色：

    - DEBUG
    - INFO
    - WARNING
    - ERROR
    - CRITICAL
    - 异常堆栈
    - Python 对象、数字和部分关键字

    Parameters
    ----------
    log_level:
        当前日志等级，例如 DEBUG 或 INFO。
    """

    return {
        # dictConfig 会根据这个完整类路径创建 RichHandler。
        "class": "rich.logging.RichHandler",
        # Handler 自身的最低输出等级。
        "level": log_level,
        # 使用 Rich 专用 Formatter。
        "formatter": "rich",
        # 是否显示时间列。
        "show_time": True,
        # 是否显示日志级别列。
        "show_level": True,
        # 是否显示调用日志的文件路径和代码行。
        "show_path": True,
        # 使用 Rich 格式化异常堆栈。
        "rich_tracebacks": True,
        # DEBUG=true 时显示异常发生位置的局部变量。
        #
        # 注意：
        # 局部变量中可能包含敏感信息。
        # 因此只有 DEBUG 模式开启时才显示。
        "tracebacks_show_locals": settings.debug,
        # 异常堆栈中额外显示的上下文代码行数量。
        "tracebacks_extra_lines": 2,
        # 控制 Rich 时间列格式。
        "log_time_format": RICH_DATE_FORMAT,
        # 不全局开启 Rich Markup。
        #
        # 原因：
        # 某些第三方日志可能包含类似：
        #
        #     [1, 2, 3]
        #
        # 如果全局启用 markup，方括号可能被误认为 Rich 标签。
        #
        # 某一条业务日志确实需要颜色标签时，
        # 可以通过 extra={"markup": True} 单独开启。
        "markup": False,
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

    根据 APP_ENV 选择不同的 Handler：

    development:
        使用 RichHandler，带颜色和高亮异常堆栈。

    testing:
        使用普通文本 Handler。

    production:
        使用普通文本 Handler。

    Returns
    -------
    一个可以传给 logging.config.dictConfig() 的字典。
    """

    # Settings 已通过 Literal 约束日志等级。
    # upper() 可以保证传入 logging 的值格式统一。
    log_level = settings.log_level.upper()

    # 只有开发环境使用 Rich 彩色日志。
    if settings.app_env == "development":
        console_handler = _build_rich_handler(log_level)
    else:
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
            # RichHandler 自己负责显示时间和日志等级，
            # 所以这里不再重复添加。
            "rich": {
                "format": RICH_LOG_FORMAT,
            },
            # 测试和生产环境使用的普通文本格式。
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
        ("RichHandler" if settings.app_env == "development" else "StreamHandler"),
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
