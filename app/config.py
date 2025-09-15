import os
from dotenv import load_dotenv
from pydantic_settings import BaseSettings

load_dotenv()

class Settings(BaseSettings):
    # API Keys
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    ebay_api_key: str = os.getenv("EBAY_API_KEY", "")
    amazon_api_key: str = os.getenv("AMAZON_API_KEY", "")
    facebook_marketplace_api_key: str = os.getenv("FACEBOOK_MARKETPLACE_API_KEY", "")
    google_maps_api_key: str = os.getenv("GOOGLE_MAPS_API_KEY", "")
    
    # Database
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./marketplace_ai.db")
    redis_url: str = os.getenv("REDIS_URL", "redis://localhost:6379")
    
    # Application
    debug: bool = os.getenv("DEBUG", "True").lower() == "true"
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    user_agent: str = os.getenv("USER_AGENT", "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36")
    
    # RAG Configuration
    chunk_size: int = 1000
    chunk_overlap: int = 200
    vector_db_path: str = "./data/vector_db"
    
    class Config:
        env_file = ".env"

settings = Settings()
