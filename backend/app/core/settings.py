from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import SecretStr, EmailStr, PostgresDsn
from pathlib import Path

# Env file
PATH_ROOT = Path(__file__).resolve().parents[3]
ENV_FILE = PATH_ROOT / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=ENV_FILE, 
        env_file_encoding="utf-8",
        extra="ignore"
    )
    APP_NAME: str = "OpsPilot"
    ADMIN_EMAIL: EmailStr = "dio@cortora.it"
    API_KEY: SecretStr = "rubbish here"
    DATABASE_URL: str
    FILE_STORAGE_PATH: str = "some minio path"
    APP_DOMAIN: str = "opspilot.com"
    DOMAIN_NAME: str = "@cortora.com"
    # CHUNKING
    MAX_TOKENS: int = 500
    OVERLAP_TOKENS: int = 50
    # Auth
    JWT_SECRET: str = "mysecret_change_me_please"
    JWT_ALGORITHM: str = "HS256"
    
    # models
    LLM_API_KEY: SecretStr
    LLM_MODEL: str = "openai/gpt-oss-120b"
    
    #Files upload
    FILESIZE: str = "100MB"
    UPLOAD_PATH: str = "/Users/dieudonne/Developer/BIP/OpsPilot/OpsPilot/cortora_docs/uploads"
    
    # EMBEDDINGS
    EMBEDDINGS_MODEL: str = "BAAI/bge-small-en-v1.5"
    # CORS
    CORS_ORIGINS: list[str] = [
        "http://localhost:3000",
        "http://localhost:5173",
    ]
    CORS_ORIGINS_REGEX: str | None = None
    CORS_HEADERS: list[str] = ["*"]

    APP_VERSION: int = 1.0


settings = Settings()

## For the big apps, i know we could split the settings into
# different modules so that the codebase stays mantainable. For now, we keep all here
