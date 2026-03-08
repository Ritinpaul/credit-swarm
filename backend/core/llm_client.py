"""
LLM Factory — supports Groq, Cerebras, Gemini, Mistral, and OpenRouter.
All agents call get_llm() to get a cached LangChain-compatible chat model.

Priority (speed + cost): Groq → Cerebras → Gemini → Mistral → OpenRouter
"""
import os
from functools import lru_cache
from loguru import logger
from dotenv import load_dotenv

load_dotenv()

# ── Provider & Model Selection ─────────────────────────────────────────────────
# Default to Groq + llama-3.3-70b (fastest free inference for hackathons)
DEFAULT_PROVIDER = os.getenv("LLM_PROVIDER", "groq")
DEFAULT_MODEL    = os.getenv("LLM_MODEL", "llama-3.3-70b-versatile")


@lru_cache(maxsize=None)
def get_llm(temperature: float = 0.1, provider: str = None, model: str = None):
    """
    Returns a cached LangChain-compatible LLM client.
    - temperature=0.1 for analytical agents (structured output)
    - temperature=0.7 for narrative generation (CAM text, debate arguments)
    """
    _provider = (provider or DEFAULT_PROVIDER).lower()
    _model    = model or DEFAULT_MODEL

    logger.info(f"[LLMFactory] Initialising | provider={_provider} | model={_model}")

    # ── Groq (llama-3.3-70b | llama-3.1-8b | deepseek-r1-distill-llama-70b) ──
    if _provider == "groq":
        from langchain_groq import ChatGroq
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY not set in .env")
        return ChatGroq(
            model=_model,
            api_key=api_key,
            temperature=temperature,
        )

    # ── Cerebras (llama-3.3-70b — extremely fast inference on custom silicon) ──
    elif _provider == "cerebras":
        from langchain_cerebras import ChatCerebras
        api_key = os.getenv("CEREBRAS_API_KEY")
        if not api_key:
            raise ValueError("CEREBRAS_API_KEY not set in .env")
        return ChatCerebras(
            model=_model or "llama-3.3-70b",
            api_key=api_key,
            temperature=temperature,
        )

    # ── Gemini 2.0 Flash ──────────────────────────────────────────────────────
    elif _provider == "gemini":
        from langchain_google_genai import ChatGoogleGenerativeAI
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY not set in .env")
        return ChatGoogleGenerativeAI(
            model=_model or "gemini-2.0-flash",
            google_api_key=api_key,
            temperature=temperature,
            convert_system_message_to_human=True,
        )

    # ── Mistral ───────────────────────────────────────────────────────────────
    elif _provider == "mistral":
        from langchain_mistralai import ChatMistralAI
        api_key = os.getenv("MISTRAL_API_KEY")
        if not api_key:
            raise ValueError("MISTRAL_API_KEY not set in .env")
        return ChatMistralAI(
            model=_model or "mistral-large-latest",
            api_key=api_key,
            temperature=temperature,
        )

    # ── OpenRouter (meta-llama, qwen, etc via one unified endpoint) ───────────
    elif _provider == "openrouter":
        from langchain_openai import ChatOpenAI
        api_key = os.getenv("OPENROUTER_API_KEY")
        if not api_key:
            raise ValueError("OPENROUTER_API_KEY not set in .env")
        return ChatOpenAI(
            model=_model or "meta-llama/llama-3.3-70b-instruct:free",
            api_key=api_key,
            base_url="https://openrouter.ai/api/v1",
            temperature=temperature,
        )

    else:
        raise ValueError(
            f"Unknown LLM_PROVIDER='{_provider}'. "
            "Valid options: groq | cerebras | gemini | mistral | openrouter"
        )


def get_creative_llm():
    """High-temperature LLM for CAM narrative generation (debate arguments)."""
    # Use a fresh un-cached call for creative tasks
    return get_llm.__wrapped__(temperature=0.7, provider=None, model=None)
