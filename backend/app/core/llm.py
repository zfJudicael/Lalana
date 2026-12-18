from langchain_core.language_models.chat_models import BaseChatModel
from langchain_openrouter import ChatOpenRouter
from langchain_groq import ChatGroq
from app.core.config import settings

def get_llm(temperature: float = None, model: str = None) -> BaseChatModel:
    """
    Returns a configured instance of the LLM.
    Each parameter can be overridden if needed.
    """
    # OpenRouter
    # return ChatOpenRouter(
    #     model=model or settings.LLM_MODEL,
    #     temperature=temperature if temperature is not None else settings.LLM_TEMPERATURE,
    #     openrouter_api_base=settings.LLM_BASE_URL,
    #     openrouter_api_key=settings.LLM_API_KEY,
    # )

    # Groq
    return ChatGroq(
        model=model or settings.LLM_MODEL,
        temperature=temperature if temperature is not None else settings.LLM_TEMPERATURE,
        groq_api_base=settings.LLM_BASE_URL,
        groq_api_key=settings.LLM_API_KEY,
        max_tokens=900,
    )