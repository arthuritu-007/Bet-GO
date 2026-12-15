"""Pipeline de preparación + entrenamiento sobre una muestra pequeña."""

from __future__ import annotations

import json

import numpy as np
import pandas as pd
import pytest

from ml.dataset import generate_partidos
from ml.prepare import (
    apply_domain_rules,
    build_model_pipeline,
    compare_scalers,
    dedupe,
    impute,
    prepare,
)


@pytest.fixture(scope="module")
def small_df():
    return generate_partidos(n=250, seed=42)


def test_dedupe_y_reglas(small_df):
    df = small_df.copy()
    df.loc[len(df)] = df.iloc[0]  # duplicado
    df.loc[0, "prom_goles_favor"] = 99  # fuera de rango
    df.loc[1, "dias_descanso"] = 99  # recorte
    df2 = dedupe(df)
    assert df2["id_partido"].is_unique
    df3 = apply_domain_rules(df2)
    assert df3["prom_goles_favor"].between(0, 15).all()
    assert df3["dias_descanso"].between(0, 30).all()


def test_imputacion(small_df):
    df = small_df.copy()
    df.loc[0, "forma_puntos_5"] = np.nan
    df.loc[1, "liga"] = None
    df2 = impute(apply_domain_rules(dedupe(df)))
    assert df2["forma_puntos_5"].notna().all()
    assert df2["liga"].notna().all()


def test_compare_scalers(small_df):
    rep = compare_scalers(apply_domain_rules(dedupe(small_df.copy())))
    assert rep["adoptado"] == "standard"
    assert "minmax" in rep and "standard" in rep


def test_prepare_export_y_relectura(small_df, tmp_path):
    out = tmp_path / "prep.csv"
    result = prepare(small_df.copy(), export_path=out)
    assert out.is_file()
    back = pd.read_csv(out)
    assert len(back) == result["n_final"]
    assert "resultado" in back.columns
    assert result["X_train"].shape[0] > 0
    assert result["X_test"].shape[0] > 0
    assert abs(result["X_test"].shape[0] / result["n_final"] - 0.2) < 0.05


def test_train_y_predict_muestra(small_df, tmp_path):
    from sklearn.linear_model import LogisticRegression
    from ml import train as train_mod

    p_path = tmp_path / "partidos.csv"
    apply_domain_rules(dedupe(small_df.copy())).to_csv(p_path, index=False)

    orig = (
        train_mod.MODEL_PATH,
        train_mod.METADATA_PATH,
        train_mod.EVAL_REPORT_PATH,
    )
    train_mod.MODEL_PATH = tmp_path / "m.joblib"
    train_mod.METADATA_PATH = tmp_path / "meta.json"
    train_mod.EVAL_REPORT_PATH = tmp_path / "eval.json"

    result = train_mod.train(data_path=p_path, n_estimators=25, seed=42)
    train_mod.MODEL_PATH, train_mod.METADATA_PATH, train_mod.EVAL_REPORT_PATH = orig

    assert result["winner"] in (
        "logistic_regression",
        "decision_tree",
        "random_forest",
    )
    assert (tmp_path / "m.joblib").is_file()
    meta = json.loads((tmp_path / "meta.json").read_text(encoding="utf-8"))
    assert "metricas_por_modelo" in meta
    assert "metricas_seleccionado" in meta
    assert "features" in meta
    assert meta["dataset"]["hash_sha256"]
    for name, m in meta["metricas_por_modelo"].items():
        assert 0.0 <= m["test"]["accuracy"] <= 1.0
        assert 0.0 <= m["test"]["f1_macro"] <= 1.0
        assert "log_loss" in m["test"]
    evalr = json.loads((tmp_path / "eval.json").read_text(encoding="utf-8"))
    assert "matriz_confusion" in evalr
    assert "comparacion_modelos" in evalr

    # predice con el pipeline cargado
    import joblib

    pipe = joblib.load(tmp_path / "m.joblib")
    row = apply_domain_rules(dedupe(small_df.copy())).iloc[0:1]
    from config import FEATURE_COLUMNS

    proba = pipe.predict_proba(row[FEATURE_COLUMNS])[0]
    assert abs(float(np.sum(proba)) - 1.0) < 1e-5
