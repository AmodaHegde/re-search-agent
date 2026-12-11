from langchain_core.language_models.chat_models import BaseChatModel

from app.core.config import settings


def get_llm(model_name: str) -> BaseChatModel:
    if model_name.startswith("gemini"):
        from langchain_google_genai import ChatGoogleGenerativeAI

        return ChatGoogleGenerativeAI(
            model=model_name,
            api_key=settings.google_api_key,
        )
    if "." in model_name:
        from langchain_aws import ChatBedrockConverse

        return ChatBedrockConverse(
                    model=model_name,
                    region_name=settings.aws_region,
                    aws_access_key_id=settings.aws_access_key_id,
                    aws_secret_access_key=settings.aws_secret_access_key,
                )
    raise ValueError(f"Unsupported model: {model_name}")


def get_worker_llm() -> BaseChatModel:
    return get_llm(settings.worker_model)


def get_synthesizer_llm() -> BaseChatModel:
    return get_llm(settings.synthesizer_model)