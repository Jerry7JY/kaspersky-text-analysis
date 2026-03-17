from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    MAX_CONCURRENT_TASKS: int = 2  # Лимит одновременной обработки тяжелых файлов
    UPLOAD_DIR: str = "./temp_uploads"
    OUTPUT_DIR: str = "./temp_output"

settings = Settings()