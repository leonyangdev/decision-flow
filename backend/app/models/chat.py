from __future__ import annotations

import logging
from typing import Final

from app.core.config import settings
from app.core.exceptions import (
    ConfigurationError,
    ModelInitializationError,
    UnsupportedProviderError,
)
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_openai import ChatOpenAI

logger = logging.getLogger(__name__)


# 当前第一期支持的 OpenAI 兼容 Provider。
#
# frozenset 表示集合初始化后不允许修改，
# Final 表示这个变量按设计不应该被重新赋值。
OPENAI_COMPATIBLE_PROVIDERS: Final[frozenset[str]] = frozenset[str](
    {
        "openai",
        "openrouter",
        "dashscope",
    }
)


def create_chat_model() -> BaseChatModel:
    """
    根据全局 Settings 创建 LangChain Chat Model。

    当前阶段：
    - OpenAI 使用 ChatOpenAI；
    - OpenRouter 使用 OpenAI 兼容接口；
    - DashScope 使用 OpenAI 兼容接口。

    Returns:
        符合 LangChain BaseChatModel 接口的模型实例。

    Raises:
        UnsupportedProviderError:
            当前 Provider 尚未被模型工厂支持。

        ConfigurationError:
            当前 Provider 缺少必要配置。

        ModelInitializationError:
            Chat Model 对象创建失败。
    """

    provider = settings.model_provider

    # 业务能力校验放在 try 外。
    #
    # 这样 UnsupportedProviderError 不会被错误包装成
    # ModelInitializationError。
    if provider not in OPENAI_COMPATIBLE_PROVIDERS:
        raise UnsupportedProviderError(
            f"Unsupported model provider: {provider}",
            details={
                "provider": provider,
            },
        )

    # OpenRouter 和 DashScope 通过 OpenAI 兼容接口访问，
    # 因此必须配置自定义 Base URL。
    if provider in {"openrouter", "dashscope"}:
        if not settings.model_base_url:
            raise ConfigurationError(
                f"MODEL_BASE_URL is required for provider: {provider}",
                details={
                    "provider": provider,
                },
            )

    logger.info(
        (
            "正在创建聊天模型："
            "provider=%s, model=%s, custom_base_url=%s, "
            "temperature=%s, timeout_seconds=%s"
        ),
        provider,
        settings.model_name,
        bool(settings.model_base_url),
        settings.model_temperature,
        settings.model_timeout_seconds,
    )

    try:
        model = ChatOpenAI(
            model=settings.model_name,
            api_key=settings.model_api_key.get_secret_value(),
            base_url=settings.model_base_url,
            temperature=settings.model_temperature,
            timeout=settings.model_timeout_seconds,
        )

    except Exception as exc:
        logger.exception(
            "聊天模型创建失败：provider=%s, model=%s",
            provider,
            settings.model_name,
        )

        raise ModelInitializationError(
            f"Failed to initialize chat model: {settings.model_name}",
            details={
                "provider": provider,
                "model": settings.model_name,
                "base_url_configured": bool(settings.model_base_url),
            },
        ) from exc

    logger.info(
        "聊天模型创建成功：provider=%s, model=%s, implementation=%s",
        provider,
        settings.model_name,
        type(model).__name__,
    )

    return model


__all__ = [
    "create_chat_model",
]
