from pydantic_settings import BaseSettings
from typing import Optional
import os
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    # Application
    APP_NAME: str = "HMPI Analysis Platform"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    # API
    API_V1_PREFIX: str = "/api/v1"
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # MongoDB
    MONGODB_URI: str = os.getenv("MONGODB_URI", "mongodb://localhost:27017/")
    MONGODB_DB_NAME: str = "hmpi_platform"
    
    # Pinecone
    PINECONE_API_KEY: str = os.getenv("PINECONE_API_KEY", "")
    PINECONE_ENVIRONMENT: str = os.getenv("PINECONE_ENVIRONMENT", "gcp-starter")
    PINECONE_INDEX_NAME: str = "hmpi-knowledge"
    PINECONE_DIMENSION: int = 1536  # OpenAI ada-002 dimension
    
    # OpenAI
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL: str = "gpt-4-turbo-preview"
    OPENAI_EMBEDDING_MODEL: str = "text-embedding-ada-002"
    
    # Google Gemini (Alternative)
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    USE_GEMINI: bool = False  # Set to True to use Gemini instead of OpenAI
    
    # File Upload
    MAX_UPLOAD_SIZE: int = 10 * 1024 * 1024  # 10MB
    ALLOWED_EXTENSIONS: list = [".csv", ".xlsx", ".xls"]
    UPLOAD_DIR: str = "uploads"
    
    # HMPI Standards (WHO/BIS) in µg/L
    METAL_STANDARDS: dict = {
        "arsenic": 10,
        "cadmium": 3,
        "chromium": 50,
        "copper": 2000,
        "lead": 10,
        "mercury": 6,
        "nickel": 70,
        "zinc": 3000,
        "iron": 300,
        "manganese": 400
    }
    
    # Classification Thresholds
    HMPI_THRESHOLDS: dict = {
        "safe": 100,
        "moderate": 200,
        "unsafe": 300
    }
    
    # CORS
    CORS_ORIGINS: list = [
        "http://localhost:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3000"
    ]
    
    # Security
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Redis (Optional - for caching)
    REDIS_URL: Optional[str] = os.getenv("REDIS_URL", None)
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/app.log"
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
