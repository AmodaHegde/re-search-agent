from langchain_core.language_models.chat_models import BaseChatModel

from app.core.config import settings


def get_llm(model_name: str, runtime_config: dict | None = None) -> BaseChatModel:
    config = runtime_config or {}
    if model_name.startswith("gemini"):
        from langchain_google_genai import ChatGoogleGenerativeAI

        return ChatGoogleGenerativeAI(
            model=model_name,
            api_key=config.get("google_api_key") or settings.google_api_key,
        )
    if "." in model_name:
        from langchain_aws import ChatBedrockConverse

        return ChatBedrockConverse(
            model=model_name,
            region_name=config.get("aws_region") or settings.aws_region,
            aws_access_key_id=config.get("aws_access_key_id") or settings.aws_access_key_id,
            aws_secret_access_key=config.get("aws_secret_access_key") or settings.aws_secret_access_key,
        )
    raise ValueError(f"Unsupported model: {model_name}")


def get_worker_llm(runtime_config: dict | None = None) -> BaseChatModel:
    config = runtime_config or {}
    model_name = config.get("worker_model") or settings.worker_model
    return get_llm(model_name, config)


def get_synthesizer_llm(runtime_config: dict | None = None) -> BaseChatModel:
    config = runtime_config or {}
    model_name = config.get("synthesizer_model") or settings.synthesizer_model
    return get_llm(model_name, config)