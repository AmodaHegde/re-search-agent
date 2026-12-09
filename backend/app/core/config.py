from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # LLM Keys
    google_api_key: str = ""
    anthropic_api_key: str = ""

    # Tool Keys
    tavily_api_key: str = ""
    firecrawl_api_key: str = ""

    # Model Routing (fast/cheap for workers, stronger for synthesis)
    worker_model: str = "gemini-3.5-flash-lite"
    synthesizer_model: str = "gemini-3.8-flash"

    # Guardrails
    max_worker_steps: int = 4
    max_scraped_chars: int = 12_000


settings = Settings()