from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "sqlite:///./urls.db"
    base_url: str = "http://localhost:8000"
    key_length: int = 6
    salt: str = "change-me-in-production"
    rate_limit_requests: int = 60
    rate_limit_window_seconds: int = 60
    rate_limit_enabled: bool = True

    model_config = {"env_prefix": "APP_"}


settings = Settings()
