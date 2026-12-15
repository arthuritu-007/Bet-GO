"""Fixtures compartidas: BD temporal + app FastAPI + modelo mínimo para tests."""

from __future__ import annotations

import os
import sqlite3
import sys
import tempfile
from pathlib import Path

import numpy as np
import pytest
from fastapi.testclient import TestClient

AI_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(AI_DIR))

# Token por defecto ANTES de importar config/app
os.environ.setdefault("AI_SERVICE_TOKEN", "betgo-ai-dev-token")
os.environ["AI_LLM_API_KEY"] = ""  # fuerza recuperacion_local en tests por defecto


TEST_TOKEN = "betgo-ai-dev-token"


@pytest.fixture(scope="session")
def tmp_db_path(tmp_path_factory) -> Path:
    """BD temporal con el schema mínimo y filas de prueba."""
    root = tmp_path_factory.mktemp("betgo_db")
    db = root / "test_betgo.sqlite"
    conn = sqlite3.connect(db)
    cur = conn.cursor()
    cur.executescript(
        """
        CREATE TABLE cursos (
            id INTEGER PRIMARY KEY,
            codigo TEXT NOT NULL,
            titulo TEXT NOT NULL,
            descripcion TEXT,
            orden INTEGER NOT NULL,
            xp_minimo INTEGER NOT NULL DEFAULT 0
        );
        CREATE TABLE lecciones (
            id INTEGER PRIMARY KEY,
            curso_id INTEGER NOT NULL,
            titulo TEXT NOT NULL,
            resumen TEXT,
            contenido TEXT NOT NULL,
            minutos INTEGER NOT NULL DEFAULT 8,
            orden INTEGER NOT NULL
        );
        CREATE TABLE preguntas (
            id INTEGER PRIMARY KEY,
            leccion_id INTEGER NOT NULL,
            enunciado TEXT NOT NULL,
            opcion_a TEXT NOT NULL,
            opcion_b TEXT NOT NULL,
            opcion_c TEXT NOT NULL,
            opcion_d TEXT NOT NULL,
            correcta INTEGER NOT NULL
        );
        CREATE TABLE respuestas_usuario (
            id INTEGER PRIMARY KEY,
            usuario_id INTEGER NOT NULL,
            pregunta_id INTEGER NOT NULL,
            seleccion INTEGER NOT NULL,
            acertada INTEGER NOT NULL,
            fecha TEXT NOT NULL DEFAULT (datetime('now'))
        );
        CREATE TABLE progreso_lecciones (
            id INTEGER PRIMARY KEY,
            usuario_id INTEGER NOT NULL,
            leccion_id INTEGER NOT NULL,
            completada INTEGER NOT NULL DEFAULT 0,
            fecha TEXT NOT NULL DEFAULT (datetime('now')),
            UNIQUE (usuario_id, leccion_id)
        );
        CREATE TABLE simulaciones (
            id INTEGER PRIMARY KEY,
            usuario_id INTEGER NOT NULL,
            partido_id INTEGER NOT NULL,
            resultado_elegido TEXT NOT NULL,
            cuota REAL NOT NULL,
            probabilidad REAL NOT NULL,
            stake REAL NOT NULL,
            motivo TEXT,
            resultado TEXT NOT NULL,
            delta_saldo REAL NOT NULL DEFAULT 0,
            xp_otorgado INTEGER NOT NULL DEFAULT 20,
            fecha TEXT NOT NULL DEFAULT (datetime('now'))
        );
        CREATE TABLE partidos (
            id INTEGER PRIMARY KEY,
            liga TEXT NOT NULL,
            equipo_local TEXT NOT NULL,
            equipo_visit TEXT NOT NULL,
            fecha TEXT,
            estado TEXT NOT NULL DEFAULT 'programado',
            marcador_local INTEGER,
            marcador_visit INTEGER,
            cuota_local REAL,
            cuota_empate REAL,
            cuota_visit REAL,
            estadisticas TEXT
        );
        """
    )
    cur.executemany(
        "INSERT INTO cursos (id, codigo, titulo, descripcion, orden, xp_minimo) VALUES (?,?,?,?,?,?)",
        [
            (1, "fundamentos", "Fundamentos", "Cuotas y probabilidad básica.", 1, 0),
            (2, "probabilidad", "Probabilidad", "Implícita, riesgo y EV.", 2, 0),
        ],
    )
    cur.executemany(
        "INSERT INTO lecciones (id, curso_id, titulo, resumen, contenido, minutos, orden) VALUES (?,?,?,?,?,?,?)",
        [
            (
                1,
                1,
                "Cuotas decimales",
                "Cómo leer una cuota decimal.",
                "Ganancia neta = stake × (cuota − 1). Con cuota 2.00 y 100 BG el retorno total es 200 BG.",
                8,
                1,
            ),
            (
                2,
                1,
                "Probabilidad básica",
                "Frecuencia relativa y eventos simples.",
                "P(A) = casos favorables / casos posibles, con valores entre 0 y 1.",
                8,
                2,
            ),
            (
                3,
                2,
                "Probabilidad implícita",
                "Convertir cuotas en probabilidades y detectar el margen.",
                "Probabilidad implícita = 1 / cuota. La suma de todos los resultados supera el 100%: ese exceso es el margen.",
                10,
                1,
            ),
            (
                4,
                2,
                "Riesgo y valor esperado",
                "EV, volatilidad y por qué aciertos frecuentes no implican beneficio.",
                "EV = P(acierto) × ganancia neta − P(fallo) × stake. Un EV negativo indica que el escenario es desfavorable en media.",
                10,
                2,
            ),
        ],
    )
    cur.executemany(
        "INSERT INTO preguntas (id, leccion_id, enunciado, opcion_a, opcion_b, opcion_c, opcion_d, correcta) VALUES (?,?,?,?,?,?,?,?)",
        [
            (1, 1, "¿Qué retorno total da una cuota decimal de 2.00 con 100 BG?", "100", "200", "300", "150", 1),
            (2, 3, "La probabilidad implícita de una cuota de 2.00 es:", "0.25", "0.50", "0.75", "1.00", 1),
            (3, 4, "El valor esperado negativo indica que:", "ganarás", "perderás seguro", "en media es desfavorable", "no dice nada", 2),
            (4, 2, "P(A) se define como:", "casos posibles/favorables", "favorables/posibles", "1/2", "aleatorio", 1),
        ],
    )
    # usuario 100: tema débil en "probabilidad implícita" (falla mucho)
    # usuario 200: sin datos
    # usuario 300: todo bien
    cur.executemany(
        "INSERT INTO respuestas_usuario (usuario_id, pregunta_id, seleccion, acertada) VALUES (?,?,?,?)",
        [
            (100, 1, 1, 1),
            (100, 1, 1, 1),
            (100, 2, 0, 0),
            (100, 2, 0, 0),
            (100, 2, 1, 0),
            (100, 3, 2, 0),
            (300, 1, 1, 1),
            (300, 2, 1, 1),
            (300, 3, 2, 1),
            (300, 4, 1, 1),
        ],
    )
    cur.executemany(
        "INSERT INTO progreso_lecciones (usuario_id, leccion_id, completada) VALUES (?,?,?)",
        [
            (100, 1, 1),
            (300, 1, 1),
            (300, 2, 1),
            (300, 3, 1),
            (300, 4, 1),
        ],
    )
    conn.commit()
    conn.close()
    return db


@pytest.fixture(scope="session")
def trained_model_path(tmp_path_factory):
    """Entrena un modelo pequeño en un dataset sintético de muestra."""
    root = tmp_path_factory.mktemp("ml_models")
    data_dir = tmp_path_factory.mktemp("ml_data")

    from ml.dataset import generate_all
    from ml import train as train_mod
    from config import MODEL_PATH

    # Genera dataset pequeño determinista en carpeta temporal
    # generate_all escribe en DATA_DIR por defecto; lo hacemos a mano aquí
    from ml.dataset import generate_partidos, generate_cuotas, generate_ejercicios, _validate_partidos, _validate_cuotas, _validate_ejercicios

    partidos = generate_partidos(n=400, seed=42)
    _validate_partidos(partidos)
    cuotas = generate_cuotas(partidos, seed=42)
    _validate_cuotas(cuotas)
    p_path = data_dir / "dataset_partidos.csv"
    c_path = data_dir / "dataset_cuotas.csv"
    partidos.to_csv(p_path, index=False)
    cuotas.to_csv(c_path, index=False)

    # Entrena y exporta a un path controlado
    orig_model = train_mod.MODEL_PATH
    orig_meta = train_mod.METADATA_PATH
    orig_eval = train_mod.EVAL_REPORT_PATH
    model_out = root / "modelo_resultados.joblib"
    meta_out = root / "metadatos.json"
    eval_out = root / "reporte_evaluacion.json"
    train_mod.MODEL_PATH = model_out
    train_mod.METADATA_PATH = meta_out
    train_mod.EVAL_REPORT_PATH = eval_out

    # Evita escribir en dataset_cuotas global
    import config as cfg

    orig_cuotas = cfg.DATASET_CUOTAS
    cfg.DATASET_CUOTAS = c_path

    result = train_mod.train(data_path=p_path, n_estimators=30, seed=42)

    train_mod.MODEL_PATH = orig_model
    train_mod.METADATA_PATH = orig_meta
    train_mod.EVAL_REPORT_PATH = orig_eval
    cfg.DATASET_CUOTAS = orig_cuotas

    # Apunta el predictor al modelo recién entrenado
    import ml.predict as ml_pred

    ml_pred.load_model.cache_clear()
    # Monkeypatch a través del módulo config que usa predict
    cfg.MODEL_PATH = model_out
    cfg.METADATA_PATH = meta_out
    ml_pred.load_model.cache_clear()

    return {
        "model_path": model_out,
        "meta_path": meta_out,
        "eval_path": eval_out,
        "result": result,
        "data_dir": data_dir,
        "p_path": p_path,
    }


@pytest.fixture(scope="session")
def app_client(tmp_db_path, trained_model_path):
    """TestClient con la BD temporal."""
    os.environ["AI_DB_PATH"] = str(tmp_db_path)
    import importlib

    import config as cfg

    importlib.reload(cfg)
    cfg.AI_DB_PATH = tmp_db_path

    import app as app_mod
    importlib.reload(app_mod)

    # Asegura que el predictor usa el modelo del fixture
    import ml.predict as ml_pred

    ml_pred.load_model.cache_clear()
    import config as cfg2

    cfg2.MODEL_PATH = trained_model_path["model_path"]
    cfg2.METADATA_PATH = trained_model_path["meta_path"]
    ml_pred.load_model.cache_clear()

    client = TestClient(app_mod.app)
    client.headers.update({"X-AI-Service-Token": TEST_TOKEN})
    return client


@pytest.fixture()
def client(app_client):
    return app_client


@pytest.fixture()
def auth_headers():
    return {"X-AI-Service-Token": TEST_TOKEN}
