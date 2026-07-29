from typing import Literal

from dotenv import load_dotenv
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

load_dotenv(override=False)


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_ignore_empty=True,  # 让空字符串重新被视为未提供值
        extra="ignore",
    )

    app_name: str = "DecisionFlow"

    app_env: Literal[
        "development",
        "testing",
        "production",
    ] = "development"

    debug: bool = False

    log_level: Literal[
        "DEBUG",
        "INFO",
        "WARNING",
        "ERROR",
        "CRITICAL",
    ] = "INFO"

    model_provider: Literal[
        "openai",
        "openrouter",
        "dashscope",
    ] = "openai"

    model_name: str = "gpt-4o-mini"
    model_base_url: str | None = None

    # 必填，空字符串也会因 env_ignore_empty=True 被忽略
    model_api_key: SecretStr

    model_temperature: float = 0.7
    model_timeout_seconds: int = 60

    langsmith_tracing: bool = False
    langsmith_endpoint: str = "https://api.smith.langchain.com"
    langsmith_api_key: SecretStr | None = None
    langsmith_project: str = "decisionflow-helpdesk-dev"


settings = Settings()
