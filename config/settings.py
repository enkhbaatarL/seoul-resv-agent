from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field, AnyHttpUrl
from typing import Optional
from pathlib import Path
import os

from dotenv import load_dotenv

# Load .env file
load_dotenv()

# Get the project root directory
PROJECT_ROOT = Path(__file__).parent.parent
ENV_FILE = PROJECT_ROOT / ".env"

print(f"🔍 Looking for .env at: {ENV_FILE}")
print(f"📁 .env exists: {ENV_FILE.exists()}")

class Settings(BaseSettings):
    # AOAI
    aoai_endpoint: AnyHttpUrl = Field(..., validation_alias="AOAI_ENDPOINT")
    aoai_api_key: str = Field(..., validation_alias="AOAI_API_KEY")
    aoai_deploy_gpt4o_mini: str = Field(default="gpt-4o-mini", validation_alias="AOAI_DEPLOY_GPT4O_MINI")
    aoai_deploy_gpt4o: str = Field(default="gpt-4o", validation_alias="AOAI_DEPLOY_GPT4O")
    aoai_deploy_embed_3_large: str = Field(default="text-embedding-3-large", validation_alias="AOAI_DEPLOY_EMBED_3_LARGE")
    aoai_deploy_embed_3_small: str = Field(default="text-embedding-3-small", validation_alias="AOAI_DEPLOY_EMBED_3_SMALL")
    aoai_deploy_embed_ada: str = Field(default="text-embedding-ada-002", validation_alias="AOAI_DEPLOY_EMBED_ADA")

    # Seoul OpenAPI
    seoul_api_base: AnyHttpUrl = Field(..., validation_alias="SEOUL_API_BASE")
    seoul_api_key: str = Field(..., validation_alias="SEOUL_API_KEY")
    seoul_timeout_sec: int = Field(default=10, validation_alias="SEOUL_TIMEOUT_SEC")
    seoul_page_size: int = Field(default=200, validation_alias="SEOUL_PAGE_SIZE")

    # Pydantic v2 configuration
    model_config = SettingsConfigDict(
        env_file=str(ENV_FILE),
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )

# Create settings instance
settings = Settings()

print("✅ Settings loaded successfully!")
print(f"   AOAI Endpoint: {settings.aoai_endpoint}")
print(f"   Seoul API Base: {settings.seoul_api_base}")