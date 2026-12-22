from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "vidgen-api"

    jwt_secret: str = "change-me"
    jwt_algorithm: str = "HS256"

    database_url: str = "postgresql+psycopg://postgres:postgres@localhost:5432/vidgen"

    frontend_origin: str = "http://localhost:3000"

    storage_provider: str = "local_disk"

    r2_endpoint_url: str = ""
    r2_access_key_id: str = ""
    r2_secret_access_key: str = ""
    r2_bucket_name: str = ""

    local_storage_path: str = "./.local-storage"

    redis_url: str = "redis://localhost:6379/0"

    whisper_model: str = "base"
    whisper_model_dir: str = "./.whisper"
    transcription_language: str = "en"

    video_editor_provider: str = "gflow"
    gflow_bin: str = "gflow"
    gflow_debug_output_dir: str = ""


@lru_cache
def get_settings() -> Settings:
    return Settings()
