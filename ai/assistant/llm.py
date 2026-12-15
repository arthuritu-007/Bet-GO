"""Cliente HTTP a un proveedor compatible con OpenAI (chat/completions).

Si la llamada falla o no hay clave, se degrada a recuperacion_local declarando el proveedor.
"""

from __future__ import annotations

from typing import Any

import httpx

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from config import AI_LLM_API_KEY, AI_LLM_BASE_URL, AI_LLM_MODEL, llm_configured  # noqa: E402

DEFAULT_TIMEOUT = 30.0


class LLMError(RuntimeError):
    pass


def chat_completion(
    messages: list[dict],
    api_key: str | None = None,
    base_url: str | None = None,
    model: str | None = None,
    timeout: float = DEFAULT_TIMEOUT,
    client: httpx.Client | None = None,
) -> str:
    """Llamada REAL a {base}/chat/completions. Lanza LLMError si falla."""
    key = api_key if api_key is not None else AI_LLM_API_KEY
    if not key:
        raise LLMError("AI_LLM_API_KEY no configurada")
    base = (base_url or AI_LLM_BASE_URL).rstrip("/")
    mdl = model or AI_LLM_MODEL
    url = f"{base}/chat/completions"
    payload: dict[str, Any] = {
        "model": mdl,
        "messages": messages,
        "temperature": 0.3,
    }
    headers = {
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
    }
    try:
        if client is not None:
            resp = client.post(url, json=payload, headers=headers, timeout=timeout)
        else:
            with httpx.Client(timeout=timeout) as c:
                resp = c.post(url, json=payload, headers=headers, timeout=timeout)
        resp.raise_for_status()
        data = resp.json()
        choices = data.get("choices") or []
        if not choices:
            raise LLMError("respuesta sin choices")
        message = choices[0].get("message") or {}
        content = message.get("content")
        if not content:
            raise LLMError("contenido vacío en la respuesta del proveedor")
        return str(content)
    except LLMError:
        raise
    except Exception as exc:
        raise LLMError(f"error llamando al proveedor LLM: {exc}") from exc


def try_chat_completion(
    messages: list[dict],
    **kwargs: Any,
) -> tuple[str | None, str, str]:
    """Devuelve (texto|None, proveedor, detalle_error).

    proveedor = 'llm' si hay respuesta; 'recuperacion_local' si no.
    """
    if not llm_configured():
        return None, "recuperacion_local", "AI_LLM_API_KEY no configurada"
    try:
        text = chat_completion(messages, **kwargs)
        return text, "llm", ""
    except LLMError as exc:
        return None, "recuperacion_local", str(exc)
