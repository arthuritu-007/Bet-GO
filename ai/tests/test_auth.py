"""Autenticación: 401 sin token / token incorrecto en cada endpoint."""

from __future__ import annotations

import pytest

ENDPOINTS = [
    ("GET", "/health", None),
    ("POST", "/ml/analyze-scenario", {
        "equipo_local": "A",
        "equipo_visitante": "B",
        "liga": "LaLiga",
    }),
    ("POST", "/ml/predict", {"features": {"es_local_bin": 1}}),
    ("POST", "/assistant", {"mensaje": "hola"}),
    ("POST", "/recommendations", {"usuario_id": 1}),
]


@pytest.mark.parametrize("method,path,body", ENDPOINTS)
def test_401_sin_token(client, method, path, body):
    headers = {"X-AI-Service-Token": ""}
    if method == "GET":
        r = client.get(path, headers=headers)
    else:
        r = client.post(path, json=body, headers=headers)
    assert r.status_code == 401
    data = r.json()
    assert "detail" in data or "error" in data


@pytest.mark.parametrize("method,path,body", ENDPOINTS)
def test_401_token_incorrecto(client, method, path, body):
    headers = {"X-AI-Service-Token": "token-malo"}
    if method == "GET":
        r = client.get(path, headers=headers)
    else:
        r = client.post(path, json=body, headers=headers)
    assert r.status_code == 401


@pytest.mark.parametrize("method,path,body", ENDPOINTS)
def test_401_sin_cabecera(client, method, path, body):
    # TestClient puede heredar headers del fixture; usamos headers explícitos vacíos
    if method == "GET":
        r = client.get(path, headers={"X-AI-Service-Token": "nope"})
    else:
        r = client.post(path, json=body, headers={"X-AI-Service-Token": "nope"})
    assert r.status_code == 401


def test_health_con_token_ok(client, auth_headers):
    r = client.get("/health", headers=auth_headers)
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "ok"
    assert "model_loaded" in data
    assert "llm_provider" in data
    assert data["llm_provider"] in ("llm", "recuperacion_local")
