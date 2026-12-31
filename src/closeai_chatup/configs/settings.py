from urllib.parse import quote

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    postgres_user: str
    postgres_password: SecretStr
    postgres_host: str
    postgres_port: int
    postgres_db: str

    pool_min_size: int = 1
    pool_max_size: int = 8
    pool_open: bool = True

    llm_api_key: SecretStr
    chat_model: str
    memory_model: str
    summarization_model:str

    memory_debounce_seconds: float = 2.0

    compaction_auto_enabled: bool = True
    compaction_trigger_messages: int = 10
    compaction_trigger_tokens: int = 5000
    compaction_keep_messages: int = 5

    langsmith_tracing: bool = False
    langsmith_api_key: SecretStr = SecretStr("")
    langsmith_project: str = "chatup"
    langsmith_endpoint: str = "https://api.smith.langchain.com"

    e2b_api_key: SecretStr = SecretStr("")
    e2b_sandbox_timeout_seconds: int = 600
    e2b_execution_timeout_seconds: int = 60

    @property
    def database_url(self) -> str:
        password: str = quote(self.postgres_password.get_secret_value(), safe="")
        return (
            f"postgresql://{self.postgres_user}:{password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    @property
    def e2b_enabled(self) -> bool:
        return self.e2b_api_key.get_secret_value() != ""
