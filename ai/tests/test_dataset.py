"""Tests de generación de datasets y diccionario."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from ml.dataset import (
    _validate_cuotas,
    _validate_ejercicios,
    _validate_partidos,
    generate_cuotas,
    generate_ejercicios,
    generate_partidos,
    write_diccionario,
)


def test_partidos_determinista():
    a = generate_partidos(n=200, seed=42)
    b = generate_partidos(n=200, seed=42)
    pd.testing.assert_frame_equal(a, b)


def test_partidos_dominios():
    df = generate_partidos(n=300, seed=42)
    _validate_partidos(df)
    assert set(df["resultado"].unique()) <= {"local", "empate", "visitante"}
    assert set(df["liga"].unique()) <= {
        "LaLiga",
        "Premier League",
        "Serie A",
        "Bundesliga",
        "NFL",
        "NBA",
        "NHL",
    }
    assert df["forma_puntos_5"].between(0, 12).all()
    assert df["prom_goles_favor"].between(0, 15).all()
    assert df["prom_goles_contra"].between(0, 15).all()
    assert df["prom_tiros_puerta"].between(0, 40).all()
    assert df["prom_posesion_pct"].between(0, 100).all()
    assert df["dias_descanso"].between(0, 30).all()
    assert df["racha_sin_ganar"].between(0, 20).all()
    assert df["rating_elo"].between(800, 2200).all()
    assert df["es_local_bin"].isin([0, 1]).all()
    assert df["id_partido"].is_unique
    assert (df["fuente"] == "sintetico").all()


def test_cuotas_dominios():
    partidos = generate_partidos(n=150, seed=42)
    cuotas = generate_cuotas(partidos, seed=42)
    _validate_cuotas(cuotas)
    assert (cuotas["cuota_local"] >= 1.01).all()
    assert (cuotas["cuota_empate"] >= 1.01).all()
    assert (cuotas["cuota_visitante"] >= 1.01).all()
    assert cuotas["prob_implicita_local"].between(0, 1).all()
    assert cuotas["id_partido"].is_unique


def test_ejercicios_desde_bd(tmp_db_path):
    df = generate_ejercicios(db_path=tmp_db_path)
    _validate_ejercicios(df)
    assert len(df) >= 1
    assert "tasa_acierto" in df.columns
    assert "id_pregunta" in df.columns


def test_ejercicios_sin_bd(tmp_path):
    df = generate_ejercicios(db_path=tmp_path / "nope.sqlite")
    _validate_ejercicios(df)
    assert len(df) >= 1


def test_diccionario_existe_y_completo():
    text = write_diccionario()
    assert "dataset_partidos.csv" in text
    assert "dataset_cuotas.csv" in text
    assert "dataset_ejercicios.csv" in text
    for var in (
        "id_partido",
        "fecha",
        "liga",
        "es_local_bin",
        "forma_puntos_5",
        "prom_goles_favor",
        "prom_goles_contra",
        "prom_tiros_puerta",
        "prom_posesion_pct",
        "dias_descanso",
        "racha_sin_ganar",
        "rating_elo",
        "resultado",
        "fuente",
        "cuota_local",
        "prob_implicita_local",
        "margen_mercado_pct",
        "valor_esperado_bg",
        "tasa_acierto",
        "dificultad",
    ):
        assert var in text, f"falta {var} en el diccionario"


def test_generate_all_idempotente(tmp_path, tmp_db_path, monkeypatch):
    import ml.dataset as ds

    monkeypatch.setattr(ds, "AI_DB_PATH", tmp_db_path)
    paths1 = ds.generate_all(out_dir=tmp_path / "a", n=120, seed=42)
    paths2 = ds.generate_all(out_dir=tmp_path / "b", n=120, seed=42)
    d1 = pd.read_csv(paths1["partidos"])
    d2 = pd.read_csv(paths2["partidos"])
    pd.testing.assert_frame_equal(d1, d2)
    assert Path(paths1["diccionario"]).is_file()
