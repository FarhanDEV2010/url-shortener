from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "sqlite:///./urls.db"
    base_url: str = "http://localhost:8000"
    key_length: int = 6
    salt: str = "change-me-in-production"

    model_config = {"env_prefix": "APP_"}


settings = Settings()
