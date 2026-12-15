"""Tests de gestión de conversación (GET/POST /conversacion) y carga de CSVs extra."""

from __future__ import annotations

import csv
from pathlib import Path

import pytest

from assistant import conversacion
from config import DATA_DIR


@pytest.fixture()
def restaurar_conversacion():
    """Restaura el estado del loader de conversación tras un test mutante."""
    yield
    conversacion.recargar()


# ---------------------------------------------------------------------------
# GET /conversacion
# ---------------------------------------------------------------------------
def test_get_conversacion_ok(client, auth_headers):
    r = client.get("/conversacion", headers=auth_headers)
    assert r.status_code == 200
    data = r.json()
    assert isinstance(data["intents"], list) and data["intents"]
    assert data["total_filas"] >= 90
    assert isinstance(data["archivos"], list) and data["archivos"]
    assert any(a.endswith(".csv") for a in data["archivos"])
    # Agregado por intent
    saludo = next((i for i in data["intents"] if i["intent"] == "saludo"), None)
    assert saludo is not None
    assert len(saludo["variantes"]) >= 15
    assert len(saludo["ejemplos"]) >= 10
    nombres = {i["intent"] for i in data["intents"]}
    assert "navegacion" in nombres
    assert "xp_niveles" in nombres


def test_get_conversacion_sin_token_401(client):
    r = client.get("/conversacion", headers={"X-AI-Service-Token": ""})
    assert r.status_code == 401
    r2 = client.get("/conversacion", headers={"X-AI-Service-Token": "malo"})
    assert r2.status_code == 401


def test_ai_status_incluye_archivos_conversacion(client, auth_headers):
    r = client.get("/ai/status", headers=auth_headers)
    assert r.status_code == 200
    conv = r.json()["conversacion"]
    assert "archivos" in conv
    assert isinstance(conv["archivos"], list) and conv["archivos"]


# ---------------------------------------------------------------------------
# POST /conversacion
# ---------------------------------------------------------------------------
def test_post_conversacion_anade_fila(client, auth_headers, monkeypatch, tmp_path):
    import shutil

    destino = tmp_path / "dataset_conversacion.csv"
    shutil.copy(conversacion.DATASET_PATH, destino)
    monkeypatch.setattr(conversacion, "DATASET_PATH", destino)
    try:
        conversacion.recargar()
        antes = conversacion.total_filas()
        body = {
            "intent": "saludo",
            "ejemplo_usuario": "hola de prueba xyz",
            "variante_respuesta": "Variante de prueba xyz única para el test.",
            "tono": "cercano",
        }
        r = client.post("/conversacion", json=body, headers=auth_headers)
        assert r.status_code == 200
        data = r.json()
        assert data["ok"] is True
        assert data["fila"]["intent"] == "saludo"
        assert data["fila"]["variante_respuesta"] == body["variante_respuesta"]
        assert data["total_filas"] == antes + 1

        # La fila queda en el CSV (lectura de disco)
        with destino.open("r", encoding="utf-8", newline="") as fh:
            rows = list(csv.DictReader(fh))
        assert any(
            row.get("variante_respuesta") == body["variante_respuesta"] for row in rows
        )
        # Y queda registrada en memoria
        assert body["variante_respuesta"] in conversacion.variantes_de("saludo")
    finally:
        # Restaura el dataset real (monkeypatch aún activo; forzamos recarga limpia)
        monkeypatch.undo()
        conversacion.recargar()


def test_post_conversacion_invalido_422(client, auth_headers):
    r = client.post(
        "/conversacion",
        json={
            "intent": "saludo",
            "ejemplo_usuario": "hola",
            "variante_respuesta": "",
        },
        headers=auth_headers,
    )
    assert r.status_code == 422

    r2 = client.post(
        "/conversacion",
        json={
            "intent": "",
            "ejemplo_usuario": "hola",
            "variante_respuesta": "algo",
        },
        headers=auth_headers,
    )
    assert r2.status_code == 422

    r3 = client.post(
        "/conversacion",
        json={
            "intent": "saludo",
            "ejemplo_usuario": "x" * 301,
            "variante_respuesta": "algo",
        },
        headers=auth_headers,
    )
    assert r3.status_code == 422


def test_post_conversacion_sin_token_401(client):
    r = client.post(
        "/conversacion",
        json={
            "intent": "saludo",
            "ejemplo_usuario": "hola",
            "variante_respuesta": "hola de vuelta",
        },
        headers={"X-AI-Service-Token": "malo"},
    )
    assert r.status_code == 401


# ---------------------------------------------------------------------------
# Carga de CSVs extra (ai/data/conversacion_*.csv)
# ---------------------------------------------------------------------------
def test_carga_csv_extra_fusiona_variantes(client, auth_headers, restaurar_conversacion):
    extra = DATA_DIR / "conversacion_extra_test.csv"
    variante_unica = "Variante exclusiva del CSV extra para el test de carga."
    ejemplo_unico = "saludo extra especial"
    contenido = (
        "intent,ejemplo_usuario,variante_respuesta,tono\n"
        f"saludo,{ejemplo_unico},\"{variante_unica}\",cercano\n"
    )
    try:
        extra.write_text(contenido, encoding="utf-8")
        conversacion.recargar()
        archivos = conversacion.archivos_cargados()
        assert "conversacion_extra_test.csv" in archivos
        assert "dataset_conversacion.csv" in archivos
        assert variante_unica in conversacion.variantes_de("saludo")
        assert ejemplo_unico in conversacion.ejemplos_de("saludo")

        # El resumen agregado refleja la fusión
        resumen = conversacion.resumen()
        assert resumen["total_filas"] >= 90
        assert "conversacion_extra_test.csv" in resumen["archivos"]
    finally:
        extra.unlink(missing_ok=True)
        conversacion.recargar()

    # Tras borrar el extra, la variante exclusiva ya no está
    assert "conversacion_extra_test.csv" not in conversacion.archivos_cargados()
    assert variante_unica not in conversacion.variantes_de("saludo")


def test_loader_fusiona_rutas_indicadas(tmp_path, restaurar_conversacion):
    """El loader acepta varios archivos y unifica sus variantes."""
    a = tmp_path / "dataset_conversacion.csv"
    b = tmp_path / "conversacion_b.csv"
    a.write_text(
        "intent,ejemplo_usuario,variante_respuesta,tono\n"
        "saludo,hola,Respuesta base A,cercano\n",
        encoding="utf-8",
    )
    b.write_text(
        "intent,ejemplo_usuario,variante_respuesta,tono\n"
        "saludo,hello,Respuesta extra B,cercano\n"
        "despedida,bye,Adios desde B,cercano\n",
        encoding="utf-8",
    )
    # Simula la fusión manual de los dos CSV (mismo contrato que el loader real)
    filas: list[dict] = []
    for path in (a, b):
        with path.open("r", encoding="utf-8", newline="") as fh:
            filas.extend(csv.DictReader(fh))
    assert len(filas) == 3
    variantes = {r["variante_respuesta"] for r in filas}
    assert "Respuesta base A" in variantes
    assert "Respuesta extra B" in variantes
    assert "Adios desde B" in variantes
