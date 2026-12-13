from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL
from pydantic import Field, model_validator

class Settings(BaseSettings):
    POSTGRES_HOST: str = "postgres"
    POSTGRES_PORT: int = 5432
    POSTGRES_DB: str = "website_monitor"
    POSTGRES_USER: str = "monitor"
    POSTGRES_PASSWORD: str = "change_me"

    REDIS_HOST: str = "redis"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0

    CHECK_INTERVAL: int = Field(default=60, gt=0)
    REQUEST_TIMEOUT: int = Field(default=10, gt=0)
    STATUS_TTL: int = Field(default=180, gt=0)
    MAX_CONCURRENT_CHECKS: int = Field(
        default=10,
        ge=1,
        le=100,
    )

    USER_AGENT: str = "WebsiteMonitor/1.0"

    APP_HOST: str = "0.0.0.0"
    APP_PORT: int = 8000
    LOG_LEVEL: str = "INFO"

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )

    @property
    def database_url(self) -> URL:
        return URL.create(
            drivername="postgresql+asyncpg",
            username=self.POSTGRES_USER,
            password=self.POSTGRES_PASSWORD,
            host=self.POSTGRES_HOST,
            port=self.POSTGRES_PORT,
            database=self.POSTGRES_DB,
        )

    @property
    def redis_url(self) -> str:
        return (
            f"redis://{self.REDIS_HOST}:"
            f"{self.REDIS_PORT}/{self.REDIS_DB}"
        )


settings = Settings()
@model_validator(mode="after")
def validate_monitoring_settings(self):
    if self.STATUS_TTL <= self.CHECK_INTERVAL:
        raise ValueError(
            "STATUS_TTL must be greater than CHECK_INTERVAL"
        )

    return self