from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    ENVIRONMENT: str = "development"
    DATABASE_URL: str = "postgresql://user:password@localhost:5432/gmaildb"
    REDIS_URL: str = "redis://localhost:6379/0"
    
    GOOGLE_CLIENT_ID: str = ""
    GOOGLE_CLIENT_SECRET: str = ""
    GOOGLE_REDIRECT_URI: str = "http://localhost:8000/auth/callback"
    
    OPENAI_API_KEY: str = ""
    ENCRYPTION_KEY: str = ""
    
    WEBHOOK_URL: str = ""
    
    class Config:
        env_file = ".env"

settings = Settings()
