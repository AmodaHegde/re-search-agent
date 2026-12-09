from langchain_core.language_models.chat_models import BaseChatModel
from langchain_google_genai import ChatGoogleGenerativeAI

from app.core.config import settings


def get_llm(model_name: str, temperature: float = 0.0) -> BaseChatModel:
    if model_name.startswith("gemini"):
        return ChatGoogleGenerativeAI(
            model=model_name,
            api_key=settings.google_api_key
        )
    raise ValueError(f"Unsupported model prefix: {model_name}")


def get_worker_llm() -> BaseChatModel:
    return get_llm(settings.worker_model, temperature=0.0)


def get_synthesizer_llm() -> BaseChatModel:
    return get_llm(settings.synthesizer_model, temperature=0.1)