"""
DecisionFlow 统一异常体系。

设计目标
--------
1. 所有业务异常继承统一的 DecisionFlowError。
2. 每类异常拥有稳定的错误码，方便前端、API 和测试识别。
3. 每类异常拥有建议的 HTTP 状态码，方便后续 FastAPI 全局异常处理。
4. 标识异常是否适合重试，方便模型、工具和外部服务调用。
5. 支持携带结构化 details，方便日志记录和问题排查。
6. 区分内部错误信息和对外安全信息，避免泄露敏感配置。
7. 保留 Python 原始异常链，方便定位底层真实问题。

重要说明
--------
异常对象中的 details 可能进入日志，因此禁止放入：

- API Key
- Authorization 请求头
- Cookie
- 用户密码
- 完整访问令牌
- 其他敏感信息

包装底层异常时，应使用：

    raise ModelInvocationError(
        "DashScope model invocation failed",
        details={"provider": "dashscope", "model": "qwen3.7-plus"},
    ) from exc

`raise ... from exc` 会保留原始异常链，不需要把底层异常原文放进 details。
"""

from __future__ import annotations

from enum import StrEnum
from http import HTTPStatus
from typing import Any, ClassVar, Mapping


class ErrorCode(StrEnum):
    """
    DecisionFlow 稳定错误码。

    错误码用于程序识别，不应该频繁修改。

    前端或 API 调用方应根据 code 判断错误类型，
    而不是通过匹配 message 文本判断。
    """

    # 通用错误
    INTERNAL_ERROR = "internal_error"
    INPUT_VALIDATION_ERROR = "input_validation_error"
    RESOURCE_NOT_FOUND = "resource_not_found"

    # 配置错误
    CONFIGURATION_ERROR = "configuration_error"
    UNSUPPORTED_PROVIDER = "unsupported_provider"

    # 模型错误
    MODEL_ERROR = "model_error"
    MODEL_INITIALIZATION_ERROR = "model_initialization_error"
    MODEL_AUTHENTICATION_ERROR = "model_authentication_error"
    MODEL_RATE_LIMIT_ERROR = "model_rate_limit_error"
    MODEL_TIMEOUT_ERROR = "model_timeout_error"
    MODEL_INVOCATION_ERROR = "model_invocation_error"
    MODEL_RESPONSE_ERROR = "model_response_error"

    # 工具错误
    TOOL_ERROR = "tool_error"
    TOOL_INPUT_ERROR = "tool_input_error"
    TOOL_EXECUTION_ERROR = "tool_execution_error"
    EXTERNAL_SERVICE_ERROR = "external_service_error"

    # Agent 错误
    AGENT_ERROR = "agent_error"
    AGENT_EXECUTION_ERROR = "agent_execution_error"
    AGENT_LIMIT_EXCEEDED = "agent_limit_exceeded"
    STRUCTURED_OUTPUT_ERROR = "structured_output_error"
    GUARDRAIL_VIOLATION = "guardrail_violation"

    # RAG 与检索错误
    RETRIEVAL_ERROR = "retrieval_error"
    DOCUMENT_LOAD_ERROR = "document_load_error"
    EMBEDDING_ERROR = "embedding_error"
    VECTOR_STORE_ERROR = "vector_store_error"
    KNOWLEDGE_BASE_NOT_READY = "knowledge_base_not_ready"

    # Memory 与持久化错误
    MEMORY_STORE_ERROR = "memory_store_error"
    PERSISTENCE_ERROR = "persistence_error"


class DecisionFlowError(Exception):
    """
    DecisionFlow 所有业务异常的基类。

    子类通过覆盖以下类属性描述自身：

    - code：稳定错误码
    - status_code：建议的 HTTP 状态码
    - default_message：内部默认错误信息
    - default_safe_message：允许返回给客户端的信息
    - default_retryable：默认是否可以重试

    参数
    ----
    message:
        内部错误信息，主要用于日志和开发排查。

        可以包含模块、模型、工具等诊断信息，
        但仍然不能包含 API Key 等敏感内容。

    safe_message:
        可安全返回给 API 客户端或前端用户的信息。

        未提供时使用该异常类型的 default_safe_message。

    details:
        结构化错误上下文，例如：

            {
                "provider": "dashscope",
                "model": "qwen3.7-plus",
                "tool_name": "web_search",
            }

        details 默认不会出现在 API 响应中，只用于日志排查。

    retryable:
        覆盖异常类型默认的重试属性。

        例如普通模型调用错误可能允许重试，
        但某次业务判断确定不能重试时，可以传 False。
    """

    code: ClassVar[ErrorCode] = ErrorCode.INTERNAL_ERROR
    status_code: ClassVar[HTTPStatus] = HTTPStatus.INTERNAL_SERVER_ERROR

    default_message: ClassVar[str] = "An unexpected DecisionFlow error occurred."
    default_safe_message: ClassVar[str] = "The request could not be completed."
    default_retryable: ClassVar[bool] = False

    def __init__(
        self,
        message: str | None = None,
        *,
        safe_message: str | None = None,
        details: Mapping[str, Any] | None = None,
        retryable: bool | None = None,
    ) -> None:
        # 内部错误信息，Exception.__str__ 最终会返回这个值。
        self.message = message or self.default_message

        # 对外安全信息，后续 FastAPI 错误响应默认使用这个字段。
        self.safe_message = safe_message or self.default_safe_message

        # 转成普通 dict，避免外部传入的 Mapping 后续被修改。
        self.details: dict[str, Any] = dict(details or {})

        # 允许单次异常覆盖默认重试属性。
        self.retryable = self.default_retryable if retryable is None else retryable

        # Exception 会将 message 保存在 args 中，
        # 因此 print(exc) 和 str(exc) 都可以得到内部错误信息。
        super().__init__(self.message)

    def to_dict(
        self,
        *,
        include_details: bool = False,
        include_internal_message: bool = False,
    ) -> dict[str, Any]:
        """
        将异常转换成适合 API 返回的字典。

        默认只返回安全信息，不暴露内部 message 和 details。

        生产环境建议：

            exc.to_dict()

        本地开发且确认 details 不含敏感数据时，可以：

            exc.to_dict(
                include_details=True,
                include_internal_message=True,
            )

        Returns
        -------
        返回格式示例：

            {
                "error": {
                    "code": "model_timeout_error",
                    "message": "The model service timed out.",
                    "retryable": True
                }
            }
        """

        error_payload: dict[str, Any] = {
            "code": self.code.value,
            "message": self.safe_message,
            "retryable": self.retryable,
        }

        if include_internal_message:
            error_payload["internal_message"] = self.message

        if include_details and self.details:
            error_payload["details"] = self.details.copy()

        return {"error": error_payload}

    def to_log_context(self) -> dict[str, Any]:
        """
        返回适合写入日志的结构化上下文。

        该方法不包含异常堆栈。

        记录异常堆栈时仍应在 except 中使用：

            logger.exception(
                "Model invocation failed",
                extra={"error_context": exc.to_log_context()},
            )
        """

        return {
            "error_type": type(self).__name__,
            "error_code": self.code.value,
            "status_code": int(self.status_code),
            "retryable": self.retryable,
            "details": self.details.copy(),
        }

    def __repr__(self) -> str:
        """
        提供适合开发调试的异常表示。

        故意不输出 details，降低意外暴露敏感上下文的风险。
        """

        return (
            f"{type(self).__name__}("
            f"code={self.code.value!r}, "
            f"message={self.message!r}, "
            f"retryable={self.retryable!r}"
            f")"
        )


# ---------------------------------------------------------------------------
# 通用输入与资源异常
# ---------------------------------------------------------------------------


class InputValidationError(DecisionFlowError):
    """用户或业务输入不符合 DecisionFlow 的要求。"""

    code = ErrorCode.INPUT_VALIDATION_ERROR
    status_code = HTTPStatus.UNPROCESSABLE_ENTITY

    default_message = "The provided input is invalid."
    default_safe_message = "The provided input is invalid."


class ResourceNotFoundError(DecisionFlowError):
    """请求的任务、报告、文档或其他资源不存在。"""

    code = ErrorCode.RESOURCE_NOT_FOUND
    status_code = HTTPStatus.NOT_FOUND

    default_message = "The requested resource was not found."
    default_safe_message = "The requested resource was not found."


# ---------------------------------------------------------------------------
# 配置异常
# ---------------------------------------------------------------------------


class ConfigurationError(DecisionFlowError):
    """
    应用配置缺失、冲突或不符合业务约束。

    Pydantic 字段类型错误通常会先抛出 ValidationError。

    本异常主要处理配置字段已经成功读取后，
    DecisionFlow 发现的业务级配置问题。
    """

    code = ErrorCode.CONFIGURATION_ERROR
    status_code = HTTPStatus.INTERNAL_SERVER_ERROR

    default_message = "DecisionFlow configuration is invalid."
    default_safe_message = "The application is not configured correctly."


class UnsupportedProviderError(ConfigurationError):
    """配置了当前项目尚不支持的模型或服务提供商。"""

    code = ErrorCode.UNSUPPORTED_PROVIDER

    default_message = "The configured provider is not supported."
    default_safe_message = "The configured service provider is unsupported."


# ---------------------------------------------------------------------------
# 模型异常
# ---------------------------------------------------------------------------


class ModelError(DecisionFlowError):
    """所有模型相关异常的基础类。"""

    code = ErrorCode.MODEL_ERROR
    status_code = HTTPStatus.BAD_GATEWAY

    default_message = "The model operation failed."
    default_safe_message = "The model service is temporarily unavailable."


class ModelInitializationError(ModelError):
    """Chat Model 创建或初始化失败。"""

    code = ErrorCode.MODEL_INITIALIZATION_ERROR
    status_code = HTTPStatus.INTERNAL_SERVER_ERROR

    default_message = "Failed to initialize the chat model."
    default_safe_message = "The model service could not be initialized."


class ModelAuthenticationError(ModelError):
    """模型服务 API Key、令牌或认证配置无效。"""

    code = ErrorCode.MODEL_AUTHENTICATION_ERROR
    status_code = HTTPStatus.UNAUTHORIZED

    default_message = "Model provider authentication failed."
    default_safe_message = "The model service authentication failed."


class ModelRateLimitError(ModelError):
    """模型提供商触发限流或额度限制。"""

    code = ErrorCode.MODEL_RATE_LIMIT_ERROR
    status_code = HTTPStatus.TOO_MANY_REQUESTS

    default_message = "The model provider rate limit was exceeded."
    default_safe_message = "The model service is busy. Please retry later."
    default_retryable = True


class ModelTimeoutError(ModelError):
    """模型请求超过允许的等待时间。"""

    code = ErrorCode.MODEL_TIMEOUT_ERROR
    status_code = HTTPStatus.GATEWAY_TIMEOUT

    default_message = "The model request timed out."
    default_safe_message = "The model service timed out."
    default_retryable = True


class ModelInvocationError(ModelError):
    """模型请求已经发出，但调用过程失败。"""

    code = ErrorCode.MODEL_INVOCATION_ERROR
    status_code = HTTPStatus.BAD_GATEWAY

    default_message = "The model invocation failed."
    default_safe_message = "The model service request failed."
    default_retryable = True


class ModelResponseError(ModelError):
    """
    模型返回成功，但响应无法满足业务要求。

    例如：

    - 返回内容为空
    - 返回结构不符合约定
    - 缺少预期 Tool Call
    - 响应 metadata 不完整
    """

    code = ErrorCode.MODEL_RESPONSE_ERROR
    status_code = HTTPStatus.BAD_GATEWAY

    default_message = "The model returned an invalid response."
    default_safe_message = "The model returned an unusable response."


# ---------------------------------------------------------------------------
# 工具异常
# ---------------------------------------------------------------------------


class ToolError(DecisionFlowError):
    """所有 Agent Tool 异常的基础类。"""

    code = ErrorCode.TOOL_ERROR
    status_code = HTTPStatus.INTERNAL_SERVER_ERROR

    default_message = "The tool operation failed."
    default_safe_message = "A required tool operation failed."


class ToolInputError(ToolError):
    """Agent 或调用方传给 Tool 的参数不符合要求。"""

    code = ErrorCode.TOOL_INPUT_ERROR
    status_code = HTTPStatus.UNPROCESSABLE_ENTITY

    default_message = "The tool input is invalid."
    default_safe_message = "The tool received invalid input."


class ToolExecutionError(ToolError):
    """Tool 内部业务逻辑执行失败。"""

    code = ErrorCode.TOOL_EXECUTION_ERROR
    status_code = HTTPStatus.INTERNAL_SERVER_ERROR

    default_message = "The tool execution failed."
    default_safe_message = "The requested tool could not complete its task."


class ExternalServiceError(ToolError):
    """
    Tool 依赖的外部搜索、网页、数据库或第三方 API 调用失败。
    """

    code = ErrorCode.EXTERNAL_SERVICE_ERROR
    status_code = HTTPStatus.BAD_GATEWAY

    default_message = "An external service request failed."
    default_safe_message = "An external service is temporarily unavailable."
    default_retryable = True


# ---------------------------------------------------------------------------
# Agent 异常
# ---------------------------------------------------------------------------


class AgentError(DecisionFlowError):
    """所有 Agent 执行异常的基础类。"""

    code = ErrorCode.AGENT_ERROR
    status_code = HTTPStatus.INTERNAL_SERVER_ERROR

    default_message = "The agent operation failed."
    default_safe_message = "The intelligent workflow could not be completed."


class AgentExecutionError(AgentError):
    """Agent 执行循环或状态处理失败。"""

    code = ErrorCode.AGENT_EXECUTION_ERROR

    default_message = "The agent execution failed."
    default_safe_message = "The intelligent workflow execution failed."


class AgentLimitExceededError(AgentError):
    """
    Agent 超过最大步骤数、最大工具调用次数或 Token 限制。
    """

    code = ErrorCode.AGENT_LIMIT_EXCEEDED
    status_code = HTTPStatus.CONFLICT

    default_message = "The agent execution limit was exceeded."
    default_safe_message = "The task exceeded the allowed execution limit."


class StructuredOutputError(AgentError):
    """
    模型输出无法解析为预期的 Pydantic 结构化结果。
    """

    code = ErrorCode.STRUCTURED_OUTPUT_ERROR
    status_code = HTTPStatus.BAD_GATEWAY

    default_message = "Failed to parse the structured model output."
    default_safe_message = "The generated result format was invalid."
    default_retryable = True


class GuardrailViolationError(AgentError):
    """
    输入、输出或工具调用违反项目安全规则或业务限制。
    """

    code = ErrorCode.GUARDRAIL_VIOLATION
    status_code = HTTPStatus.BAD_REQUEST

    default_message = "The request violated a DecisionFlow guardrail."
    default_safe_message = "The request cannot be processed under current rules."


# ---------------------------------------------------------------------------
# RAG 与检索异常
# ---------------------------------------------------------------------------


class RetrievalError(DecisionFlowError):
    """所有知识库和检索相关异常的基础类。"""

    code = ErrorCode.RETRIEVAL_ERROR
    status_code = HTTPStatus.INTERNAL_SERVER_ERROR

    default_message = "The retrieval operation failed."
    default_safe_message = "The knowledge retrieval operation failed."


class DocumentLoadError(RetrievalError):
    """PDF、Markdown、网页或其他文档加载失败。"""

    code = ErrorCode.DOCUMENT_LOAD_ERROR
    status_code = HTTPStatus.UNPROCESSABLE_ENTITY

    default_message = "Failed to load the document."
    default_safe_message = "The document could not be processed."


class EmbeddingError(RetrievalError):
    """Embedding 模型调用或向量生成失败。"""

    code = ErrorCode.EMBEDDING_ERROR
    status_code = HTTPStatus.BAD_GATEWAY

    default_message = "Failed to generate document embeddings."
    default_safe_message = "The document representation service failed."
    default_retryable = True


class VectorStoreError(RetrievalError):
    """向量数据库写入、读取或检索失败。"""

    code = ErrorCode.VECTOR_STORE_ERROR
    status_code = HTTPStatus.SERVICE_UNAVAILABLE

    default_message = "The vector store operation failed."
    default_safe_message = "The knowledge store is temporarily unavailable."
    default_retryable = True


class KnowledgeBaseNotReadyError(RetrievalError):
    """知识库尚未创建、尚未完成索引或暂不可用。"""

    code = ErrorCode.KNOWLEDGE_BASE_NOT_READY
    status_code = HTTPStatus.SERVICE_UNAVAILABLE

    default_message = "The knowledge base is not ready."
    default_safe_message = "The knowledge base is not ready."
    default_retryable = True


# ---------------------------------------------------------------------------
# Memory 与持久化异常
# ---------------------------------------------------------------------------


class AgentMemoryError(DecisionFlowError):
    """
    Agent 短期记忆或长期记忆的读取、写入失败。

    不使用 MemoryError 作为类名，因为 Python 已经有内置 MemoryError，
    那个异常表示系统内存不足。
    """

    code = ErrorCode.MEMORY_STORE_ERROR
    status_code = HTTPStatus.SERVICE_UNAVAILABLE

    default_message = "The agent memory operation failed."
    default_safe_message = "The conversation memory is temporarily unavailable."
    default_retryable = True


class PersistenceError(DecisionFlowError):
    """普通数据库、文件存储或任务状态持久化失败。"""

    code = ErrorCode.PERSISTENCE_ERROR
    status_code = HTTPStatus.SERVICE_UNAVAILABLE

    default_message = "The persistence operation failed."
    default_safe_message = "The storage service is temporarily unavailable."
    default_retryable = True


# 明确声明本模块对外暴露的公共对象。
#
# 使用 from app.core.exceptions import * 时只会导入这些名称。
# 更重要的是，它可以让 IDE 和阅读者清楚地看到公共异常接口。
__all__ = [
    "ErrorCode",
    "DecisionFlowError",
    "InputValidationError",
    "ResourceNotFoundError",
    "ConfigurationError",
    "UnsupportedProviderError",
    "ModelError",
    "ModelInitializationError",
    "ModelAuthenticationError",
    "ModelRateLimitError",
    "ModelTimeoutError",
    "ModelInvocationError",
    "ModelResponseError",
    "ToolError",
    "ToolInputError",
    "ToolExecutionError",
    "ExternalServiceError",
    "AgentError",
    "AgentExecutionError",
    "AgentLimitExceededError",
    "StructuredOutputError",
    "GuardrailViolationError",
    "RetrievalError",
    "DocumentLoadError",
    "EmbeddingError",
    "VectorStoreError",
    "KnowledgeBaseNotReadyError",
    "AgentMemoryError",
    "PersistenceError",
]
