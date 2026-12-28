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

    chat_api_key: SecretStr
    chat_model: str
    memory_model: str

    memory_debounce_seconds: float = 8.0

    @property
    def database_url(self) -> str:
        password: str = quote(self.postgres_password.get_secret_value(), safe="")
        return (
            f"postgresql://{self.postgres_user}:{password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )
