"""Configuración del servicio de IA de BetGO (solo variables de entorno)."""

from __future__ import annotations

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def _load_dotenv() -> None:
    """Carga .env mínimo si existe (sin dependencias externas)."""
    env_path = BASE_DIR / ".env"
    if not env_path.is_file():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


_load_dotenv()


def _env(name: str, default: str) -> str:
    return os.environ.get(name, default)


AI_SERVICE_TOKEN: str = _env("AI_SERVICE_TOKEN", "betgo-ai-dev-token")

_db_raw = _env("AI_DB_PATH", "../db/betgo.sqlite")
# Permite rutas relativas a la carpeta ai/ (por defecto ../db/betgo.sqlite)
if not os.path.isabs(_db_raw):
    _db_candidate = (BASE_DIR / _db_raw).resolve()
else:
    _db_candidate = Path(_db_raw)
AI_DB_PATH: Path = _db_candidate

AI_LLM_API_KEY: str = _env("AI_LLM_API_KEY", "")
AI_LLM_BASE_URL: str = _env("AI_LLM_BASE_URL", "https://api.openai.com/v1")
AI_LLM_MODEL: str = _env("AI_LLM_MODEL", "gpt-4o-mini")
AI_SERVICE_PORT: int = int(_env("AI_SERVICE_PORT", "8001"))

DATA_DIR: Path = BASE_DIR / "data"
MODELS_DIR: Path = BASE_DIR / "ml" / "models"
MODEL_PATH: Path = MODELS_DIR / "modelo_resultados.joblib"
METADATA_PATH: Path = MODELS_DIR / "metadatos.json"
EVAL_REPORT_PATH: Path = MODELS_DIR / "reporte_evaluacion.json"
DATASET_PARTIDOS: Path = DATA_DIR / "dataset_partidos.csv"
DATASET_CUOTAS: Path = DATA_DIR / "dataset_cuotas.csv"
DATASET_EJERCICIOS: Path = DATA_DIR / "dataset_ejercicios.csv"
DATASET_CONVERSACION: Path = DATA_DIR / "dataset_conversacion.csv"
DICCIONARIO_PATH: Path = DATA_DIR / "diccionario_datos.md"
KNOWLEDGE_PATH: Path = DATA_DIR / "knowledge.md"

MODEL_VERSION: str = "1.0.0"
DATASET_VERSION: str = "1.0.0"
DATASET_SEED: int = 42

FEATURE_COLUMNS: list[str] = [
    "es_local_bin",
    "forma_puntos_5",
    "prom_goles_favor",
    "prom_goles_contra",
    "prom_tiros_puerta",
    "prom_posesion_pct",
    "dias_descanso",
    "racha_sin_ganar",
    "rating_elo",
    "liga",
]

NUMERIC_FEATURES: list[str] = [
    "es_local_bin",
    "forma_puntos_5",
    "prom_goles_favor",
    "prom_goles_contra",
    "prom_tiros_puerta",
    "prom_posesion_pct",
    "dias_descanso",
    "racha_sin_ganar",
    "rating_elo",
]

CATEGORICAL_FEATURES: list[str] = ["liga"]

LIGAS: list[str] = [
    "LaLiga",
    "Premier League",
    "Serie A",
    "Bundesliga",
    "NFL",
    "NBA",
    "NHL",
]

RESULTADOS: list[str] = ["local", "empate", "visitante"]

# Rangos de validación deportiva (para imputación/corrección y detección)
FEATURE_RANGES: dict[str, tuple[float, float]] = {
    "es_local_bin": (0.0, 1.0),
    "forma_puntos_5": (0.0, 12.0),
    "prom_goles_favor": (0.0, 15.0),
    "prom_goles_contra": (0.0, 15.0),
    "prom_tiros_puerta": (0.0, 40.0),
    "prom_posesion_pct": (0.0, 100.0),
    "dias_descanso": (0.0, 30.0),
    "racha_sin_ganar": (0.0, 20.0),
    "rating_elo": (800.0, 2200.0),
}

MIN_REQUIRED_FEATURES: list[str] = [
    "es_local_bin",
    "forma_puntos_5",
    "prom_goles_favor",
    "prom_goles_contra",
    "rating_elo",
]

ADVERTENCIA = (
    "Estimación educativa; no garantiza resultados ni constituye asesoramiento financiero."
)


def llm_configured() -> bool:
    return bool(AI_LLM_API_KEY.strip())
