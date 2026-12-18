from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    app_name: str = "Система учёта компьютерного оборудования"
    app_version: str = "0.1.0"
    debug: bool = False

    postgres_host: str = "localhost"
    postgres_port: int = 5433
    postgres_db: str = "equipment_db"
    postgres_user: str = "equipment_user"
    postgres_password: str
    postgres_echo: bool = False


settings = Settings()
