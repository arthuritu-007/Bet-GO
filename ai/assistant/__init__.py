"""Paquete del asistente educativo BetGO."""

from assistant.retriever import Retriever, search_content, fragments_as_context, sources_from_fragments
from assistant.llm import chat_completion, try_chat_completion, LLMError
from assistant.prompts import SYSTEM_PROMPT, build_local_answer, build_llm_messages

__all__ = [
    "Retriever",
    "search_content",
    "fragments_as_context",
    "sources_from_fragments",
    "chat_completion",
    "try_chat_completion",
    "LLMError",
    "SYSTEM_PROMPT",
    "build_local_answer",
    "build_llm_messages",
]
