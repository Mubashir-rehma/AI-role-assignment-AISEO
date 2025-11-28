from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "AI SEO Content Generator"
    REDIS_URL: str = "redis://localhost:6379/0"
    DATABASE_URL: str = "sqlite:///./jobs.db"
    OPENAI_API_KEY: str = ""  # Set in .env file
    SERP_API_KEY: str = ""  # Set in .env file

    class Config:
        env_file = ".env"

settings = Settings()
