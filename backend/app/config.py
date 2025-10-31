from pydantic_settings import BaseSettings
from pydantic import ConfigDict


class Settings(BaseSettings):
    # Database
    database_url: str

    # JWT
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    # File Upload
    max_file_size: int = 524288000  # 500MB in bytes
    upload_dir: str = "uploads"

    model_config = ConfigDict(env_file=".env", case_sensitive=False)


settings = Settings()
