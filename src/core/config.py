from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()


class Settings(BaseSettings):
    app_name: str = "StreamScope"
    app_env: str = "development"
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    log_level: str = "INFO"
    buffer_size: int = 500
    generator_interval: float = 1.0
    fault_probability: float = 0.05

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()