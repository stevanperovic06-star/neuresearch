from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Promjenljive okruženja imaju prednost nad .env fajlom (podrazumijevano ponašanje pydantic-settings).
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    DATABASE_URL: str = "sqlite:///./neuresearch.db"
    NCBI_EMAIL: str = ""
    NCBI_API_KEY: str = ""
    TRANSLATION_PROVIDER: str = "none"
    GOOGLE_TRANSLATE_API_KEY: str = ""
    DEEPL_API_KEY: str = ""
    TRANSLATION_TARGET_LANG: str = "bs"
    TRANSLATION_MONTHLY_CHAR_LIMIT: int = 450000
    ADMIN_TOKEN: str = "promijeni-me"
    CORS_ORIGINS: str = "http://localhost:5173"
    ENABLE_SCHEDULER: bool = False
    COLLECT_HOUR: int = 3

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]

    @property
    def database_url(self) -> str:
        """Neon/Render daju postgres:// ili postgresql://; SQLAlchemy sa psycopg 3 traži postgresql+psycopg://."""
        url = self.DATABASE_URL
        for prefix in ("postgres://", "postgresql://"):
            if url.startswith(prefix):
                return "postgresql+psycopg://" + url[len(prefix):]
        return url


settings = Settings()
