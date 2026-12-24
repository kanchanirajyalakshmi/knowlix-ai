
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Application settings
    PROJECT_NAME: str = "Knowlix AI"
    PROJECT_VERSION: str = "1.0.0"
    API_V1_PREFIX: str = "/api/v1"

    # Database settings
    DATABASE_URL: str = (
        "postgresql+psycopg://knowlix_user:"
        "knowlix_password@localhost:5432/knowlix_db"
    )

    # OpenAI settings
    OPENAI_API_KEY: str = ""

    # Environment
    ENVIRONMENT: str = "development"

    # Document upload settings
    MAX_FILE_SIZE_MB: int = 100


    ALLOWED_FILE_EXTENSIONS: set[str] = {
        ".pdf",
        ".docx",
        ".pptx",
        ".xlsx",
        ".txt",
        ".md",
        ".csv",
        ".html",
        ".json",
        ".doc",
        ".ppt",
        ".xls",
    }

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )


settings = Settings()
