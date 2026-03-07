from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PRIVACY_BASE_URL: str = "https://service.privacy.com.br"
    PRIVACY_ORIGIN: str = "https://privacy.com.br"
    REQUEST_TIMEOUT: int = 30

    CAPMONSTER_API_URL: str = "https://api.capmonster.cloud"
    CAPMONSTER_API_KEY: str = ""
    CAPTCHA_POLL_INTERVAL: int = 2
    CAPTCHA_MAX_ATTEMPTS: int = 60

    MONGODB_URI: str = "mongodb://localhost:27017"
    MONGODB_DB: str = "privacy_scraper"

    class Config:
        env_file = ".env"

settings = Settings()