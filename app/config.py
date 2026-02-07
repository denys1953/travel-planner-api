from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./travel.db"
    ART_API_URL: str = "https://api.artic.edu/api/v1/artworks"

    class Config:
        env_file = ".env"


settings = Settings()
