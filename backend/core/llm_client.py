"""
LLM client factory.
Supports: Gemini 2.0 Flash, OpenAI GPT-4o, OpenRouter (Qwen / Llama).
All agents import get_llm() to get a configured LangChain-compatible client.
"""
from functools import lru_cache
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_community.chat_models import ChatOpenAI
from loguru import logger
from backend.core.config import settings


@lru_cache(maxsize=None)
def get_llm(temperature: float = 0.1):
    """
    Returns a cached LangChain-compatible LLM client.
    Temperature 0.1 for analytical tasks (structured output).
    Temperature 0.7 for narrative generation (CAM text).
    """
    provider = settings.LLM_PROVIDER.lower()
    model = settings.LLM_MODEL

    logger.info(f"Initialising LLM | provider={provider} | model={model}")

    if provider == "gemini":
        if not settings.GOOGLE_API_KEY:
            raise ValueError("GOOGLE_API_KEY not set in .env")
        return ChatGoogleGenerativeAI(
            model=model,
            google_api_key=settings.GOOGLE_API_KEY,
            temperature=temperature,
            convert_system_message_to_human=True,
        )

    elif provider == "openai":
        if not settings.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY not set in .env")
        return ChatOpenAI(
            model=model,
            api_key=settings.OPENAI_API_KEY,
            temperature=temperature,
        )

    elif provider == "openrouter":
        if not settings.OPENROUTER_API_KEY:
            raise ValueError("OPENROUTER_API_KEY not set in .env")
        return ChatOpenAI(
            model=model,
            api_key=settings.OPENROUTER_API_KEY,
            base_url="https://openrouter.ai/api/v1",
            temperature=temperature,
        )

    else:
        raise ValueError(
            f"Unknown LLM_PROVIDER='{provider}'. "
            "Valid options: gemini | openai | openrouter"
        )


def get_creative_llm():
    """High-temperature LLM for CAM narrative generation."""
    return get_llm.__wrapped__(temperature=0.7)
