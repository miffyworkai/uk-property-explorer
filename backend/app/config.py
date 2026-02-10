from urllib.parse import quote_plus

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Supabase
    supabase_url: str = ""
    supabase_db_host: str = "localhost"
    supabase_db_port: int = 5432
    supabase_db_name: str = "postgres"
    supabase_db_user: str = "postgres"
    supabase_db_password: str = ""
    supabase_anon_key: str = ""
    supabase_service_key: str = ""

    # External APIs
    epc_api_key: str = ""
    mapbox_token: str = ""

    # App
    app_env: str = "development"
    cors_origins: str = "http://localhost:3000"

    @property
    def database_url(self) -> str:
        password = quote_plus(self.supabase_db_password)
        return (
            f"postgresql+asyncpg://{self.supabase_db_user}"
            f":{password}"
            f"@{self.supabase_db_host}"
            f":{self.supabase_db_port}"
            f"/{self.supabase_db_name}"
        )

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",")]


settings = Settings()
