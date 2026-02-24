from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    APP_TITLE: str = "Python Interview Prep"
    APP_DESCRIPTION: str = "Local Python interview preparation site"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    DATA_DIR: Path = BASE_DIR / "data"
    QUESTIONS_FILE: str = "questions.md"

    @property
    def questions_file_path(self) -> Path:
        return self.DATA_DIR / self.QUESTIONS_FILE

    ALLOWED_ORIGINS: list[str] = ["http://localhost:8000", "http://localhost:8888"]

    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
    )


settings = Settings()

QUESTIONS_FILE_PATH: Path = settings.DATA_DIR / settings.QUESTIONS_FILE

