from pydantic import BaseSettings

class Settings(BaseSettings):
    OPENAI_API_KEY: str | None = None
    REDIS_URL: str  = "redis://localhost:6379/0"
    CELERY_BROKER_URL: str | None = None
    CELERY_RESULT_BACKEND: str | None = None
    CACHE_TTL_SECONDS: int = 3600    
    MODEL_NAME: str = "gpt-4o-mini"   
    AI_MODE: str = "openai"  

    class SettingsConfig:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings(
    CELERY_BROKER_URL = None,
    CELERY_RESULT_BACKEND = None
)
 
if not settings.CELERY_BROKER_URL:
    settings.CELERY_BROKER_URL = str(settings.REDIS_URL)
if not settings.CELERY_RESULT_BACKEND:
    settings.CELERY_RESULT_BACKEND = str(settings.REDIS_URL)
