"""Tests de inferencia y explicabilidad."""

from __future__ import annotations

import pytest

from ml.predict import (
    build_comparativa_cuota,
    detect_insufficient,
    normalize_features,
    predict_features,
)


VALID = {
    "es_local_bin": 1.0,
    "forma_puntos_5": 7.0,
    "prom_goles_favor": 1.6,
    "prom_goles_contra": 1.1,
    "prom_tiros_puerta": 14.0,
    "prom_posesion_pct": 55.0,
    "dias_descanso": 5.0,
    "racha_sin_ganar": 1.0,
    "rating_elo": 1650.0,
    "liga": "LaLiga",
}


def test_normalize_ok():
    feats = normalize_features(VALID)
    assert feats["liga"] == "LaLiga"
    assert feats["es_local_bin"] == 1.0


def test_normalize_fuera_de_rango():
    bad = dict(VALID, rating_elo=3000.0)
    with pytest.raises(ValueError):
        normalize_features(bad)


def test_normalize_liga_invalida():
    bad = dict(VALID, liga="Liga Fantasma")
    with pytest.raises(ValueError):
        normalize_features(bad)


def test_predict_features_validas():
    result = predict_features(VALID)
    assert result["datos_suficientes"] is True
    probs = result["probabilidades"]
    assert probs is not None
    total = probs["local"] + probs["empate"] + probs["visitante"]
    assert abs(total - 1.0) < 1e-3
    assert len(result["variables_influyentes"]) >= 1
    for v in result["variables_influyentes"]:
        assert "variable" in v and "peso" in v and "lectura" in v
        assert v["lectura"]
    assert result["advertencia"]
    assert result["modelo_version"]


def test_predict_features_incompletas():
    result = predict_features({"liga": "LaLiga"})
    assert result["datos_suficientes"] is False
    assert result["probabilidades"] is None
    assert result["advertencia"]


def test_detect_insufficient():
    assert detect_insufficient({}) is not None
    assert detect_insufficient(VALID) is None


def test_comparativa_cuota():
    probs = {"local": 0.5, "empate": 0.3, "visitante": 0.2}
    comp = build_comparativa_cuota(probs, 2.0, 3.5, 4.5, "local", 100.0)
    assert comp["prob_implicita"] == pytest.approx(0.5, abs=1e-3)
    assert comp["prob_modelo"] == pytest.approx(0.5, abs=1e-6)
    assert comp["margen_pct"] is not None
    assert comp["valor_esperado_bg"] is not None
    assert comp["lectura"]
