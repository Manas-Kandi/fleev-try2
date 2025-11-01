from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str
    nvidia_api_key: str
    nvidia_base_url: str = "https://integrate.api.nvidia.com/v1"
    llm_model: str = "openai/gpt-oss-120b"
    reorder_approval_threshold: float = 1000.0

    class Config:
        env_prefix = ""
        env_file = ".env"


settings = Settings()

