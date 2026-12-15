"""Inferencia + explicabilidad del modelo de resultados deportivos BetGO.

Carga el joblib UNA vez (al arrancar el servicio).
"""

from __future__ import annotations

import json
import sys
from functools import lru_cache
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from config import (  # noqa: E402
    ADVERTENCIA,
    FEATURE_COLUMNS,
    FEATURE_RANGES,
    LIGAS,
    METADATA_PATH,
    MIN_REQUIRED_FEATURES,
    MODEL_PATH,
    MODEL_VERSION,
    NUMERIC_FEATURES,
    RESULTADOS,
)

# Lecturas educativas por variable (sesgo del signo = a favor del local)
LECTURAS: dict[str, dict[str, str]] = {
    "forma_puntos_5": {
        "pos": "La forma reciente favorece al equipo analizado",
        "neg": "La forma reciente perjudica al equipo analizado",
    },
    "prom_goles_favor": {
        "pos": "El promedio de goles a favor apoya al equipo analizado",
        "neg": "El promedio de goles a favor es bajo para el equipo analizado",
    },
    "prom_goles_contra": {
        "pos": "La defensa encaja bastantes goles y perjudica al equipo analizado",
        "neg": "La defensa encaja pocos goles y ayuda al equipo analizado",
    },
    "prom_tiros_puerta": {
        "pos": "El volumen de tiros a puerta respalda al equipo analizado",
        "neg": "El volumen de tiros a puerta es modesto para el equipo analizado",
    },
    "prom_posesion_pct": {
        "pos": "La posesión media apoya el control del equipo analizado",
        "neg": "La posesión media es baja para el equipo analizado",
    },
    "dias_descanso": {
        "pos": "El descanso acumulado es favorable",
        "neg": "El descanso acumulado es escaso",
    },
    "racha_sin_ganar": {
        "pos": "La racha sin ganar pesa en contra",
        "neg": "No hay racha negativa relevante",
    },
    "rating_elo": {
        "pos": "El rating de fuerza (Elo) apoya al equipo analizado",
        "neg": "El rating de fuerza (Elo) es inferior al esperado",
    },
    "es_local_bin": {
        "pos": "Jugar como local suele favorecer al equipo analizado",
        "neg": "Jugar como visitante suele dificultar el resultado",
    },
    "liga": {
        "pos": "La competición encaja con el patrón habitual del modelo",
        "neg": "La competición aporta un matiz distinto al patrón del modelo",
    },
}

LIGA_LECTURAS = {
    "LaLiga": "El contexto de LaLiga encaja con el patrón de competición del modelo",
    "Premier League": "El ritmo de la Premier League matiza la estimación",
    "Serie A": "El contexto táctico de la Serie A matiza la estimación",
    "Bundesliga": "El ritmo de la Bundesliga matiza la estimación",
    "NFL": "El formato de la NFL cambia la escala de las métricas",
    "NBA": "El alto marcador de la NBA cambia la escala de las métricas",
    "NHL": "El bajo marcador de la NHL eleva la incertidumbre del empate/resultado",
}


class InsufficientDataError(ValueError):
    """Señal de datos insuficientes para emitir probabilidades."""


def _to_float(value: Any) -> float | None:
    if value is None:
        return None
    if isinstance(value, (int, float, np.integer, np.floating)):
        if isinstance(value, float) and np.isnan(value):
            return None
        return float(value)
    try:
        return float(str(value).replace(",", "."))
    except (TypeError, ValueError):
        return None


def normalize_features(raw: dict[str, Any] | None) -> dict[str, Any]:
    """Normaliza y valida features de entrada. Lanza ValueError si el formato es inválido."""
    if raw is None:
        raise ValueError("features es obligatorio")
    if not isinstance(raw, dict):
        raise ValueError("features debe ser un objeto")

    out: dict[str, Any] = {}
    # numéricas
    for col in NUMERIC_FEATURES:
        if col not in raw or raw[col] is None:
            out[col] = None
            continue
        val = _to_float(raw[col])
        if val is None:
            raise ValueError(f"feature inválida: {col}")
        lo, hi = FEATURE_RANGES[col]
        # Validación estricta: fuera de rango duro = 422
        if val < lo - 1e-9 or val > hi + 1e-9:
            raise ValueError(f"feature fuera de rango: {col}={val} (rango {lo}-{hi})")
        out[col] = val

    # liga
    liga = raw.get("liga")
    if liga is None or liga == "":
        out["liga"] = None
    else:
        liga_s = str(liga)
        if liga_s not in LIGAS:
            raise ValueError(f"liga desconocida: {liga_s}")
        out["liga"] = liga_s

    return out


def has_min_features(feats: dict[str, Any]) -> bool:
    return all(feats.get(c) is not None for c in MIN_REQUIRED_FEATURES)


def detect_insufficient(feats: dict[str, Any]) -> str | None:
    """Devuelve motivo si los datos son insuficientes; None si hay datos suficientes."""
    missing = [c for c in MIN_REQUIRED_FEATURES if feats.get(c) is None]
    if missing:
        return f"faltan features mínimas: {', '.join(missing)}"
    # extremos fuera de rango de entrenamiento
    extremes = []
    for col, (lo, hi) in FEATURE_RANGES.items():
        v = feats.get(col)
        if v is None:
            continue
        # margen de tolerancia del 15% del rango
        span = hi - lo
        if v < lo - 0.15 * span or v > hi + 0.15 * span:
            extremes.append(col)
    if len(extremes) >= 3:
        return "múltiples features en extremos no representativos"
    return None


def _feature_frame(feats: dict[str, Any]) -> pd.DataFrame:
    return pd.DataFrame([{c: feats.get(c) for c in FEATURE_COLUMNS}], columns=FEATURE_COLUMNS)


def _top_influences(model, feats: dict[str, Any], clase_objetivo: str, top_k: int = 5) -> list[dict]:
    """Top-k variables influyentes con lectura en español."""
    clf = model.named_steps["clf"]
    pre = model.named_steps["pre"]
    contributions: list[tuple[str, float]] = []

    try:
        names: list[str] = list(pre.get_feature_names_out())
    except Exception:
        names = []

    if hasattr(clf, "coef_"):
        coef = np.asarray(clf.coef_)
        classes = list(clf.classes_)
        if clase_objetivo in classes:
            idx = classes.index(clase_objetivo)
            row = coef[idx] if coef.ndim == 2 else coef
        else:
            row = coef[0] if coef.ndim == 2 else coef
        for name, c in zip(names, row):
            contributions.append((str(name), float(c)))
    elif hasattr(clf, "feature_importances_"):
        for name, c in zip(names, clf.feature_importances_):
            contributions.append((str(name), float(c)))
    else:
        return []

    # Agrega contribuciones de dummies de liga en "liga"
    agg: dict[str, float] = {}
    for name, val in contributions:
        base = name
        for prefix in ("num__", "cat__", "liga_"):
            if name.startswith(prefix):
                base = name[len(prefix) :]
                break
        if name.startswith("cat__onehot__liga_") or name.startswith("onehot__liga_") or name.startswith("liga_"):
            base = "liga"
        # Quitar escala num__ si está
        if name.startswith("num__"):
            base = name[len("num__") :]
        key = base if base in FEATURE_COLUMNS or base in NUMERIC_FEATURES else base
        # Normaliza nombres del pipeline
        for col in FEATURE_COLUMNS:
            if name.endswith(col) or col in name:
                key = col
                break
        agg[key] = agg.get(key, 0.0) + abs(val)

    # Ordena por magnitud
    ranked = sorted(agg.items(), key=lambda kv: -kv[1])[:top_k]
    result = []
    for var, peso in ranked:
        signo = 1.0
        # Recupera el signo original si es coef
        if hasattr(clf, "coef_"):
            coef = np.asarray(clf.coef_)
            classes = list(clf.classes_)
            idx = classes.index(clase_objetivo) if clase_objetivo in classes else 0
            row = coef[idx] if coef.ndim == 2 else coef
            for name, c in zip(names, row):
                matched = False
                for col in FEATURE_COLUMNS:
                    if col in name:
                        matched = col == var
                        break
                if matched:
                    signo = 1.0 if float(c) >= 0 else -1.0
                    break
        lectura_map = LECTURAS.get(var, {})
        if var == "liga":
            liga = feats.get("liga") or ""
            lectura = LIGA_LECTURAS.get(liga, lectura_map.get("pos", "La competición matiza la estimación"))
        else:
            lectura = lectura_map.get("pos" if signo > 0 else "neg", f"{var} influye en la estimación")
        result.append(
            {
                "variable": var,
                "peso": round(peso, 6),
                "lectura": lectura,
            }
        )
    return result


def empty_prediction(explicacion: str, reason: str) -> dict:
    return {
        "probabilidades": None,
        "datos_suficientes": False,
        "variables_influyentes": [],
        "comparativa_cuota": {
            "prob_implicita": None,
            "prob_modelo": None,
            "margen_pct": None,
            "valor_esperado_bg": None,
            "lectura": "Sin datos suficientes no se compara con la cuota.",
        },
        "explicacion": explicacion or reason,
        "advertencia": ADVERTENCIA,
        "modelo_version": MODEL_VERSION,
    }


@lru_cache(maxsize=1)
def load_model():
    """Carga el pipeline una sola vez. Devuelve (model, metadata) o (None, metadata|{})."""
    if not MODEL_PATH.is_file():
        return None, {}
    model = joblib.load(MODEL_PATH)
    meta = {}
    if METADATA_PATH.is_file():
        try:
            meta = json.loads(METADATA_PATH.read_text(encoding="utf-8"))
        except Exception:
            meta = {}
    return model, meta


def is_model_loaded() -> bool:
    model, _ = load_model()
    return model is not None


def model_version_loaded() -> str:
    _, meta = load_model()
    return str(meta.get("model_version", MODEL_VERSION))


def predict_features(raw_features: dict[str, Any], clase_objetivo: str | None = None) -> dict:
    """Predicción con forma de respuesta de analyze-scenario."""
    model, meta = load_model()
    feats = normalize_features(raw_features)

    reason = detect_insufficient(feats)
    if reason:
        return empty_prediction(
            f"No se emite estimación porque {reason}. Recomendamos analizar el escenario de forma manual o con más datos.",
            reason,
        )
    if model is None:
        return empty_prediction(
            "El modelo de ML no está cargado. Genera y entrena con `python -m ml.dataset` y `python -m ml.train`.",
            "modelo_no_cargado",
        )

    frame = _feature_frame(feats)
    # Imputa nulos restantes con medianas del pipeline (SimpleImputer)
    proba = model.predict_proba(frame)[0]
    classes = list(model.named_steps["clf"].classes_)
    probs = {c: float(p) for c, p in zip(classes, proba)}
    # Asegura las 3 clases
    full = {"local": 0.0, "empate": 0.0, "visitante": 0.0}
    full.update({k: v for k, v in probs.items() if k in full})
    total = sum(full.values()) or 1.0
    full = {k: v / total for k, v in full.items()}

    target = clase_objetivo if clase_objetivo in full else max(full, key=full.get)
    influyentes = _top_influences(model, feats, target)

    explicacion = (
        f"Estimación educativa para {feats.get('liga') or 'la competición indicada'}: "
        f"el modelo atribuye local {full['local']:.1%}, empate {full['empate']:.1%} y "
        f"visitante {full['visitante']:.1%}. "
    )
    if influyentes:
        top = influyentes[0]
        explicacion += f"La variable más influyente en este escenario es «{top['variable']}»: {top['lectura'].lower()}. "
    explicacion += "Recuerda que es una herramienta didáctica y no garantiza el resultado."

    return {
        "probabilidades": {
            "local": round(full["local"], 6),
            "empate": round(full["empate"], 6),
            "visitante": round(full["visitante"], 6),
        },
        "datos_suficientes": True,
        "variables_influyentes": influyentes,
        "comparativa_cuota": {
            "prob_implicita": None,
            "prob_modelo": None,
            "margen_pct": None,
            "valor_esperado_bg": None,
            "lectura": "Sin cuotas en la petición no se calcula la comparativa de mercado.",
        },
        "explicacion": explicacion,
        "advertencia": ADVERTENCIA,
        "modelo_version": str(meta.get("model_version", MODEL_VERSION)),
    }


def build_comparativa_cuota(
    probabilidades: dict[str, float] | None,
    cuota_local: float | None,
    cuota_empate: float | None,
    cuota_visitante: float | None,
    resultado_elegido: str | None,
    stake: float | None,
) -> dict:
    if not probabilidades:
        return {
            "prob_implicita": None,
            "prob_modelo": None,
            "margen_pct": None,
            "valor_esperado_bg": None,
            "lectura": "Sin probabilidades del modelo no se compara con la cuota.",
        }

    cuotas = {
        "local": cuota_local,
        "empate": cuota_empate,
        "visitante": cuota_visitante,
    }
    available = {k: v for k, v in cuotas.items() if v is not None and float(v) >= 1.01}
    if not available:
        return {
            "prob_implicita": None,
            "prob_modelo": None,
            "margen_pct": None,
            "valor_esperado_bg": None,
            "lectura": "No se proporcionaron cuotas válidas (>= 1.01) para la comparativa.",
        }

    implicitas = {k: 1.0 / float(v) for k, v in available.items()}
    suma = sum(implicitas.values())
    margen = (suma - 1.0) * 100.0 if suma > 0 else None

    elegido = resultado_elegido if resultado_elegido in probabilidades else None
    if elegido is None:
        elegido = max(probabilidades, key=probabilidades.get)

    prob_implicita = implicitas.get(elegido)
    prob_modelo = probabilidades.get(elegido)
    cuota_e = cuotas.get(elegido)
    stake_v = float(stake) if stake is not None and float(stake) > 0 else 100.0

    ev = None
    if cuota_e is not None and prob_modelo is not None:
        c = float(cuota_e)
        ev = prob_modelo * (c - 1.0) * stake_v - (1.0 - prob_modelo) * stake_v

    if prob_implicita is not None and prob_modelo is not None:
        if prob_modelo > prob_implicita + 0.02:
            lectura = (
                f"Para «{elegido}» el modelo da más probabilidad ({prob_modelo:.1%}) que la implícita "
                f"({prob_implicita:.1%}): hay valor educativo positivo en la cuota."
            )
        elif prob_modelo < prob_implicita - 0.02:
            lectura = (
                f"Para «{elegido}» el modelo da menos probabilidad ({prob_modelo:.1%}) que la implícita "
                f"({prob_implicita:.1%}): la cuota está cara desde la estimación del modelo."
            )
        else:
            lectura = (
                f"Para «{elegido}» modelo e implícita se alinean ({prob_modelo:.1%} vs "
                f"{prob_implicita:.1%}): sin valor diferencial apreciable."
            )
    else:
        lectura = "Comparativa parcial: solo se disponía de parte de las cuotas."

    return {
        "prob_implicita": round(float(prob_implicita), 6) if prob_implicita is not None else None,
        "prob_modelo": round(float(prob_modelo), 6) if prob_modelo is not None else None,
        "margen_pct": round(float(margen), 4) if margen is not None else None,
        "valor_esperado_bg": round(float(ev), 4) if ev is not None else None,
        "lectura": lectura,
    }
