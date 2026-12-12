from pydantic import AliasChoices, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # LLM Keys
    google_api_key: str = ""
    anthropic_api_key: str = ""

    # Tool Keys
    tavily_api_key: str = ""
    firecrawl_api_key: str = ""
    frontend_url: str = ""

    #AWS Stuff
    aws_access_key_id: str | None = None
    aws_secret_access_key: str | None = None
    aws_region: str = Field(
        default="us-east-1",
        validation_alias=AliasChoices("AWS_REGION", "AWS_DEFAULT_REGION"),
    )

    # Model Routing (fast/cheap for workers, stronger for synthesis)
    worker_model: str = "zai.glm-4.7-flash"
    synthesizer_model: str = "zai.glm-4.7-flash"

    # Guardrails
    max_worker_steps: int = 4
    max_scraped_chars: int = 12_000


settings = Settings()