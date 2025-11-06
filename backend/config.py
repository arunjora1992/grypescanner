import os
from pydantic_settings import BaseSettings
from pathlib import Path

class Settings(BaseSettings):
    # MongoDB
    MONGO_URL: str = os.getenv("MONGO_URL", "mongodb://localhost:27017")
    DB_NAME: str = os.getenv("DB_NAME", "grype_scanner")
    
    # Security
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 hours
    
    # CORS
    CORS_ORIGINS: str = os.getenv("CORS_ORIGINS", "*")
    
    # Paths
    WORK_DIR: Path = Path(os.getenv("WORK_DIR", "/tmp/grype_work"))
    UPLOAD_DIR: Path = WORK_DIR / "uploads"
    
    # Celery
    CELERY_BROKER_URL: str = os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/0")
    CELERY_RESULT_BACKEND: str = os.getenv("CELERY_RESULT_BACKEND", "redis://localhost:6379/1")
    
    # Elasticsearch
    ELASTICSEARCH_URL: str = os.getenv("ELASTICSEARCH_URL", "http://localhost:9200")
    ES_INDEX: str = os.getenv("ES_INDEX", "vuln_scan_results")
    
    # Scanner settings
    TAR_PATHS: str = os.getenv("TAR_PATHS", "/var/lib/rpm /etc/os-release /usr/lib/os-release")
    RETENTION_DAYS: int = int(os.getenv("RETENTION_DAYS", "30"))
    
    # Admin user
    ADMIN_USER: str = os.getenv("ADMIN_USER", "admin")
    ADMIN_PASSWORD: str = os.getenv("ADMIN_PASSWORD", "changeme")
    
    class Config:
        env_file = ".env"

settings = Settings()

# Ensure directories exist
settings.WORK_DIR.mkdir(parents=True, exist_ok=True)
settings.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)