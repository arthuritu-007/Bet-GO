"""Tests de POST /ml/analyze-scenario."""

from __future__ import annotations

VALID_FEATURES = {
    "es_local_bin": 1.0,
    "forma_puntos_5": 8.0,
    "prom_goles_favor": 2.0,
    "prom_goles_contra": 0.8,
    "prom_tiros_puerta": 16.0,
    "prom_posesion_pct": 58.0,
    "dias_descanso": 6.0,
    "racha_sin_ganar": 0.0,
    "rating_elo": 1750.0,
    "liga": "Premier League",
}


def test_analyze_con_features_y_cuotas(client, auth_headers):
    body = {
        "partido_id": None,
        "equipo_local": "Arsenal",
        "equipo_visitante": "Chelsea",
        "liga": "Premier League",
        "features": VALID_FEATURES,
        "cuota_local": 1.80,
        "cuota_empate": 3.60,
        "cuota_visitante": 4.20,
        "resultado_elegido": "local",
        "stake": 50.0,
    }
    r = client.post("/ml/analyze-scenario", json=body, headers=auth_headers)
    assert r.status_code == 200
    data = r.json()
    assert data["datos_suficientes"] is True
    assert data["probabilidades"] is not None
    comp = data["comparativa_cuota"]
    assert comp["prob_implicita"] is not None
    assert comp["prob_modelo"] is not None
    assert comp["margen_pct"] is not None
    assert comp["valor_esperado_bg"] is not None
    assert comp["lectura"]
    assert data["advertencia"]
    assert data["modelo_version"]
    assert isinstance(data["variables_influyentes"], list)


def test_analyze_sin_features_sin_partido(client, auth_headers):
    body = {
        "partido_id": None,
        "equipo_local": "A",
        "equipo_visitante": "B",
        "liga": "LaLiga",
        "features": None,
    }
    r = client.post("/ml/analyze-scenario", json=body, headers=auth_headers)
    assert r.status_code == 200
    data = r.json()
    assert data["datos_suficientes"] is False
    assert data["probabilidades"] is None
    # no se inventan probabilidades
    assert data["comparativa_cuota"]["prob_modelo"] is None
    assert "advertencia" in data


def test_analyze_con_cuotas_parciales(client, auth_headers):
    body = {
        "equipo_local": "Real Madrid",
        "equipo_visitante": "Barcelona",
        "liga": "LaLiga",
        "features": VALID_FEATURES,
        "cuota_local": 2.10,
        "cuota_empate": None,
        "cuota_visitante": None,
        "resultado_elegido": "local",
        "stake": 10.0,
    }
    r = client.post("/ml/analyze-scenario", json=body, headers=auth_headers)
    assert r.status_code == 200
    data = r.json()
    comp = data["comparativa_cuota"]
    assert comp["prob_implicita"] is not None or comp["lectura"]


def test_analyze_partido_en_bd_sin_stats(client, auth_headers, tmp_db_path):
    import sqlite3

    conn = sqlite3.connect(tmp_db_path)
    conn.execute(
        "INSERT INTO partidos (id, liga, equipo_local, equipo_visit, estado, estadisticas) "
        "VALUES (999, 'LaLiga', 'Betis', 'Valencia', 'programado', NULL)"
    )
    conn.commit()
    conn.close()
    body = {
        "partido_id": 999,
        "equipo_local": "Betis",
        "equipo_visitante": "Valencia",
        "liga": "LaLiga",
        "features": None,
    }
    r = client.post("/ml/analyze-scenario", json=body, headers=auth_headers)
    assert r.status_code == 200
    data = r.json()
    # sin estadísticas no hay features mínimas
    assert data["datos_suficientes"] is False
