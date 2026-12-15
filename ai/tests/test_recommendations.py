"""Tests de recomendaciones personalizadas."""

from __future__ import annotations


def test_recommendations_usuario_con_fallos(client, auth_headers):
    body = {"usuario_id": 100}
    r = client.post("/recommendations", json=body, headers=auth_headers)
    assert r.status_code == 200
    data = r.json()
    assert isinstance(data["temas_debiles"], list)
    assert isinstance(data["recomendaciones"], list)
    assert data["explicacion"]
    # usuario 100 falla la pregunta 2 (probabilidad implícita) 3 veces
    assert len(data["temas_debiles"]) >= 1
    for t in data["temas_debiles"]:
        assert t["tema"]
        assert 0.0 <= t["tasa_acierto"] <= 1.0
        assert t["intentos"] >= 2
    if data["recomendaciones"]:
        rec = data["recomendaciones"][0]
        assert rec["tipo"] in ("leccion", "ejercicio")
        assert rec["id"] >= 1
        assert rec["titulo"]
        assert rec["razon"]
        assert rec["razon"].strip() != ""
        # la razón debe ser concreta (fallaste / acierto / intentos / curso)
        low = rec["razon"].lower()
        assert any(
            k in low
            for k in ("falla", "acierto", "intentos", "curso", "lección", "leccion", "refuerza", "pendiente")
        )


def test_recommendations_usuario_sin_datos(client, auth_headers):
    body = {"usuario_id": 200}
    r = client.post("/recommendations", json=body, headers=auth_headers)
    assert r.status_code == 200
    data = r.json()
    assert data["temas_debiles"] == []
    assert data["recomendaciones"] == []
    assert data["explicacion"]
    assert "suficientes datos" in data["explicacion"].lower() or "aún no" in data["explicacion"].lower() or "todavía no" in data["explicacion"].lower()


def test_recommendations_usuario_alto_rendimiento(client, auth_headers):
    body = {"usuario_id": 300}
    r = client.post("/recommendations", json=body, headers=auth_headers)
    assert r.status_code == 200
    data = r.json()
    # usuario 300 acierta todo → sin temas débiles
    assert data["temas_debiles"] == []
    assert data["explicacion"]


def test_recommendations_engine_directo(tmp_db_path):
    from recommender.engine import analyze_user

    data = analyze_user(100, db_path=tmp_db_path)
    assert "temas_debiles" in data
    assert "explicacion" in data
    data2 = analyze_user(200, db_path=tmp_db_path)
    assert data2["temas_debiles"] == []
