"""Tests del asistente educativo: recuperacion_local y mock de proveedor LLM."""

from __future__ import annotations

import pytest


def test_assistant_sin_clave_recuperacion_local(client, auth_headers):
    body = {"mensaje": "¿Qué es la probabilidad implícita de una cuota?"}
    r = client.post("/assistant", json=body, headers=auth_headers)
    assert r.status_code == 200
    data = r.json()
    assert data["proveedor"] == "recuperacion_local"
    assert data["respuesta"]
    assert isinstance(data["fuentes"], list)
    # fuentes con títulos reales de lecciones de prueba
    titulos = [f["titulo"] for f in data["fuentes"]]
    assert any("implícita" in t or "implicita" in t.lower() or "Probabilidad" in t for t in titulos)
    for f in data["fuentes"]:
        assert f["tipo"] in ("leccion", "curso")
        assert f["id"] >= 1
        assert f["titulo"]


def test_assistant_sin_relacion_admite_falta_material(client, auth_headers):
    body = {
        "mensaje": "¿Cuál es la capital de la provincia de Marte y la receta del cocido marciano?"
    }
    r = client.post("/assistant", json=body, headers=auth_headers)
    assert r.status_code == 200
    data = r.json()
    low = data["respuesta"].lower()
    assert ("no" in low) or ("material" in low)
    assert data["proveedor"] == "recuperacion_local"


def test_assistant_con_mock_llm(client, auth_headers, monkeypatch):
    """Simula proveedor LLM (monkeypatch de try_chat_completion)."""
    import app as app_mod

    def fake_try(messages, **kwargs):
        return (
            "Respuesta simulada del proveedor sobre cuotas. Fuente: «Cuotas decimales».",
            "llm",
            "",
        )

    monkeypatch.setattr(app_mod, "try_chat_completion", fake_try)
    body = {"mensaje": "Explícame las cuotas decimales"}
    r = client.post("/assistant", json=body, headers=auth_headers)
    assert r.status_code == 200
    data = r.json()
    assert data["proveedor"] == "llm"
    assert "cuotas" in data["respuesta"].lower()
    assert isinstance(data["fuentes"], list)


def test_assistant_con_historial(client, auth_headers):
    body = {
        "mensaje": "¿Y el valor esperado?",
        "historial": [
            {"rol": "usuario", "texto": "Hola"},
            {"rol": "asistente", "texto": "Hola, ¿en qué puedo ayudarte?"},
        ],
    }
    r = client.post("/assistant", json=body, headers=auth_headers)
    assert r.status_code == 200
    data = r.json()
    assert data["respuesta"]
    assert data["proveedor"] in ("llm", "recuperacion_local")


def test_retriever_top_k():
    from assistant.retriever import Retriever
    from config import AI_DB_PATH

    r = Retriever()
    frags = r.score("cuotas decimales ganancia neta stake", top_k=3)
    assert len(frags) >= 1
    assert frags[0]["score"] > 0
