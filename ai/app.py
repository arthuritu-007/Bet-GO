"""Servicio FastAPI del módulo de IA de BetGO (puerto 8001).

Todas las rutas exigen la cabecera X-AI-Service-Token.
"""

from __future__ import annotations

import csv
import json
import sys
import traceback
from functools import lru_cache
from pathlib import Path
from typing import Any, Literal

from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, ValidationError

sys.path.insert(0, str(Path(__file__).resolve().parent))

from config import (  # noqa: E402
    ADVERTENCIA,
    AI_DB_PATH,
    AI_SERVICE_TOKEN,
    DATASET_SEED,
    DATASET_VERSION,
    LIGAS,
    MODEL_VERSION,
    RESULTADOS,
    llm_configured,
)
from ml import predict as mlpredict  # noqa: E402
from assistant import conversacion as conversacion_mod  # noqa: E402
from assistant.retriever import (  # noqa: E402
    Retriever,
    fragments_as_context,
    sources_from_fragments,
)
from assistant.llm import try_chat_completion  # noqa: E402
from assistant.prompts import build_local_answer, build_llm_messages  # noqa: E402
from recommender.engine import analyze_user  # noqa: E402

app = FastAPI(
    title="BetGO AI Service",
    version=MODEL_VERSION,
    description="Módulo educativo de IA (sin dinero real). Uso interno desde Express.",
)


# ---------------------------------------------------------------------------
# Auth
# ---------------------------------------------------------------------------
def _check_token(x_ai_service_token: str | None) -> None:
    if not x_ai_service_token or x_ai_service_token != AI_SERVICE_TOKEN:
        raise HTTPException(
            status_code=401,
            detail="Token de servicio inválido o ausente (X-AI-Service-Token).",
        )


# ---------------------------------------------------------------------------
# Error handlers JSON
# ---------------------------------------------------------------------------
@app.exception_handler(HTTPException)
async def http_exc_handler(request: Request, exc: HTTPException):
    key = "detail" if "detail" in (exc.detail if isinstance(exc.detail, dict) else {}) or True else "error"
    detail = exc.detail
    if isinstance(detail, dict):
        body = detail
    else:
        body = {"detail": str(detail)}
    return JSONResponse(status_code=exc.status_code, content=body)


@app.exception_handler(Exception)
async def unhandled_exc_handler(request: Request, exc: Exception):
    traceback.print_exc()
    return JSONResponse(
        status_code=500,
        content={"error": f"error interno del servicio de IA: {exc.__class__.__name__}"},
    )


# ---------------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------------
class Features(BaseModel):
    # Permitimos extras para tolerancia, pero validamos las conocidas
    es_local_bin: float | None = Field(default=None, ge=0, le=1)
    forma_puntos_5: float | None = Field(default=None, ge=0, le=12)
    prom_goles_favor: float | None = Field(default=None, ge=0, le=15)
    prom_goles_contra: float | None = Field(default=None, ge=0, le=15)
    prom_tiros_puerta: float | None = Field(default=None, ge=0, le=40)
    prom_posesion_pct: float | None = Field(default=None, ge=0, le=100)
    dias_descanso: float | None = Field(default=None, ge=0, le=30)
    racha_sin_ganar: float | None = Field(default=None, ge=0, le=20)
    rating_elo: float | None = Field(default=None, ge=800, le=2200)
    liga: str | None = None

    model_config = {"extra": "allow"}


class AnalyzeScenarioBody(BaseModel):
    partido_id: int | None = None
    equipo_local: str
    equipo_visitante: str
    liga: str
    features: dict[str, Any] | None = None
    cuota_local: float | None = Field(default=None, ge=1.01)
    cuota_empate: float | None = Field(default=None, ge=1.01)
    cuota_visitante: float | None = Field(default=None, ge=1.01)
    resultado_elegido: Literal["local", "empate", "visitante"] | None = None
    stake: float | None = Field(default=None, gt=0)


class PredictBody(BaseModel):
    features: dict[str, Any]


class MessageIn(BaseModel):
    rol: Literal["usuario", "asistente"]
    texto: str = Field(min_length=1, max_length=4000)


class AssistantBody(BaseModel):
    mensaje: str = Field(min_length=1, max_length=4000)
    historial: list[MessageIn] | None = None


class RecommendationsBody(BaseModel):
    usuario_id: int = Field(ge=1)


class ConversacionFila(BaseModel):
    intent: str = Field(min_length=1, max_length=300)
    ejemplo_usuario: str = Field(min_length=1, max_length=300)
    variante_respuesta: str = Field(min_length=1, max_length=300)
    tono: str | None = Field(default=None, max_length=100)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _error(status: int, key: str, msg: str) -> JSONResponse:
    return JSONResponse(status_code=status, content={key: msg})


def _features_from_db(partido_id: int) -> dict[str, Any] | None:
    """Deriva features del partido: primero estadísticas explícitas y, si no
    existen, del historial real de partidos finalizados (ml.derive)."""
    try:
        import sqlite3

        if not Path(AI_DB_PATH).is_file():
            return None
        conn = sqlite3.connect(f"file:{AI_DB_PATH}?mode=ro", uri=True)
        conn.row_factory = sqlite3.Row
        try:
            row = conn.execute(
                "SELECT * FROM partidos WHERE id = ?", (int(partido_id),)
            ).fetchone()
            if not row:
                return None
            d = dict(row)
            stats_raw = d.get("estadisticas")
            stats: dict[str, Any] = {}
            if stats_raw:
                import json

                try:
                    parsed = json.loads(stats_raw)
                    if isinstance(parsed, dict):
                        stats = parsed
                except Exception:
                    stats = {}

            def pick(*keys: str) -> float | None:
                for k in keys:
                    if k in stats and stats[k] is not None:
                        try:
                            return float(stats[k])
                        except (TypeError, ValueError):
                            continue
                return None

            feats: dict[str, Any] = {
                "es_local_bin": 1.0,
                "forma_puntos_5": pick("forma_puntos_5", "forma"),
                "prom_goles_favor": pick("prom_goles_favor", "goles_favor", "gf"),
                "prom_goles_contra": pick("prom_goles_contra", "goles_contra", "gc"),
                "prom_tiros_puerta": pick("prom_tiros_puerta", "tiros_puerta", "shots"),
                "prom_posesion_pct": pick("prom_posesion_pct", "posesion", "possession"),
                "dias_descanso": pick("dias_descanso", "descanso"),
                "racha_sin_ganar": pick("racha_sin_ganar", "racha"),
                "rating_elo": pick("rating_elo", "elo"),
                "liga": d.get("liga"),
            }
            # Respaldo: features derivadas del historial real de la BD.
            if all(v is None for k, v in feats.items() if k not in ("liga", "es_local_bin")):
                from ml.derive import build_elo_map, derive_features

                rows = [
                    dict(r)
                    for r in conn.execute(
                        "SELECT equipo_local, equipo_visit, fecha, marcador_local, marcador_visit FROM partidos "
                        "WHERE estado = 'finalizado' AND marcador_local IS NOT NULL"
                    ).fetchall()
                ]
                elo_map = build_elo_map(rows)
                deriv = derive_features(
                    rows,
                    d.get("equipo_local"),
                    d.get("liga"),
                    elo_map,
                    is_home=True,
                )
                if deriv is None:
                    return None
                deriv["_derivado"] = "historial"
                return deriv
            return feats
        finally:
            conn.close()
    except Exception:
        return None


# ---------------------------------------------------------------------------
# Helpers de estado (/ai/status)
# ---------------------------------------------------------------------------
@lru_cache(maxsize=8)
def _load_json_cached(path_str: str) -> dict:
    p = Path(path_str)
    if not p.is_file():
        return {}
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _metadatos() -> dict:
    """Lee metadatos del modelo (nunca inventa: si falta, devuelve {})."""
    import config as cfg

    return _load_json_cached(str(cfg.METADATA_PATH))


def _dataset_fuente(nombre: str) -> str | None:
    known = {
        "dataset_partidos.csv": "sintetico",
        "dataset_cuotas.csv": "sintetico",
        "dataset_partidos_preparado.csv": "sintetico",
        "dataset_ejercicios.csv": "bd",
        "dataset_conversacion.csv": "manual",
    }
    return known.get(nombre)


@lru_cache(maxsize=2)
def _datasets_info_cached(data_dir_str: str) -> list[dict]:
    """Filas/columnas reales de los .csv en data/. Sin inventar."""
    data_dir = Path(data_dir_str)
    out: list[dict] = []
    if not data_dir.is_dir():
        return out
    for path in sorted(data_dir.glob("*.csv")):
        filas = None
        columnas = None
        try:
            with path.open("r", encoding="utf-8", newline="") as fh:
                reader = csv.reader(fh)
                header = next(reader, None)
                if header is not None:
                    columnas = len(header)
                    filas = sum(1 for _ in reader)
        except Exception:
            filas = None
            columnas = None
        out.append(
            {
                "archivo": path.name,
                "filas": filas,
                "columnas": columnas,
                "fuente": _dataset_fuente(path.name),
            }
        )
    return out


def _build_status() -> dict:
    import config as cfg

    meta = _metadatos()
    seleccion = meta.get("seleccion") or {}
    ganador = seleccion.get("ganador")
    metricas_sel = meta.get("metricas_seleccionado") or {}
    test_m = metricas_sel.get("test") or {}

    def _num(v):
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            return float(v)
        return None

    metricas = {
        "accuracy": _num(test_m.get("accuracy")),
        "f1_macro": _num(test_m.get("f1_macro")),
        "roc_auc_ovr_macro": _num(test_m.get("roc_auc_ovr_macro")),
        "log_loss": _num(test_m.get("log_loss")),
        "precision_macro": _num(test_m.get("precision_macro")),
        "recall_macro": _num(test_m.get("recall_macro")),
    }

    comparativa: list[dict] = []
    por_modelo = meta.get("metricas_por_modelo") or {}
    for nombre, info in por_modelo.items():
        if not isinstance(info, dict):
            continue
        t = info.get("test") or {}
        comparativa.append(
            {
                "modelo": nombre,
                "f1_macro": _num(t.get("f1_macro")),
                "accuracy": _num(t.get("accuracy")),
                "roc_auc_ovr_macro": _num(t.get("roc_auc_ovr_macro")),
                "cv_f1_macro_mean": _num(info.get("cv_f1_macro_mean")),
            }
        )

    datasets = _datasets_info_cached(str(cfg.DATA_DIR))
    conv_stats = conversacion_mod.estadisticas()

    clases = meta.get("conteo_clases")
    if not isinstance(clases, dict):
        clases = meta.get("distribucion_clases")
    if not isinstance(clases, dict):
        clases = None

    entrenamiento = {
        "fecha": meta.get("fecha_entrenamiento"),
        "features": meta.get("features"),
        "clases": clases,
    }

    return {
        "status": "ok",
        "model_loaded": bool(mlpredict.is_model_loaded()),
        "model_version": mlpredict.model_version_loaded() or meta.get("model_version"),
        "dataset_version": DATASET_VERSION,
        "llm_provider": "llm" if llm_configured() else "recuperacion_local",
        "ganador": ganador,
        "metricas": metricas,
        "comparativa_modelos": comparativa,
        "datasets": datasets,
        "conversacion": {
            "intents": conv_stats.get("intents"),
            "ejemplos": conv_stats.get("ejemplos"),
            "variantes": conv_stats.get("variantes"),
            "archivos": conv_stats.get("archivos", []),
        },
        "entrenamiento": entrenamiento,
        "advertencia": ADVERTENCIA,
    }


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------
@app.get("/health")
def health(x_ai_service_token: str | None = Header(default=None)) -> dict:
    _check_token(x_ai_service_token)
    model_loaded = mlpredict.is_model_loaded()
    return {
        "status": "ok",
        "model_loaded": bool(model_loaded),
        "model_version": mlpredict.model_version_loaded(),
        "llm_provider": "llm" if llm_configured() else "recuperacion_local",
        "dataset_version": DATASET_VERSION,
    }


@app.get("/ai/status")
def ai_status(x_ai_service_token: str | None = Header(default=None)) -> dict:
    """Estado completo del módulo IA para el frontend (contrato fijo)."""
    _check_token(x_ai_service_token)
    return _build_status()


@app.get("/conversacion")
def conversacion_list(
    x_ai_service_token: str | None = Header(default=None),
) -> dict:
    """Agregado del dataset de conversación (CSV principal + extras)."""
    _check_token(x_ai_service_token)
    return conversacion_mod.resumen()


@app.post("/conversacion")
def conversacion_add(
    body: ConversacionFila,
    x_ai_service_token: str | None = Header(default=None),
) -> dict:
    """Añade una fila al CSV principal de conversación y la registra en memoria."""
    _check_token(x_ai_service_token)
    intent = (body.intent or "").strip()
    ejemplo = (body.ejemplo_usuario or "").strip()
    variante = (body.variante_respuesta or "").strip()
    tono = (body.tono or "").strip() if body.tono else ""
    if not intent or not ejemplo or not variante:
        raise HTTPException(
            status_code=422,
            detail="intent, ejemplo_usuario y variante_respuesta no pueden estar vacíos",
        )
    if len(intent) > 300 or len(ejemplo) > 300 or len(variante) > 300:
        raise HTTPException(
            status_code=422,
            detail="Los textos no pueden superar 300 caracteres",
        )
    try:
        fila = conversacion_mod.agregar_fila(intent, ejemplo, variante, tono)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {
        "ok": True,
        "fila": fila,
        "total_filas": conversacion_mod.total_filas(),
    }



@app.post("/ml/analyze-scenario")
def analyze_scenario(
    body: AnalyzeScenarioBody,
    x_ai_service_token: str | None = Header(default=None),
) -> dict:
    _check_token(x_ai_service_token)

    raw_features: dict[str, Any] | None = body.features
    if raw_features is None and body.partido_id is not None:
        raw_features = _features_from_db(body.partido_id)
    if raw_features is None:
        raw_features = {}

    # Marca interna de derivación (no es una feature del modelo).
    derivado = raw_features.pop("_derivado", None)
    historial_n = raw_features.pop("_historial_n", None)

    # Completamos liga desde el body si no viene en features
    if not raw_features.get("liga") and body.liga:
        raw_features = {**raw_features, "liga": body.liga}

    try:
        result = mlpredict.predict_features(
            raw_features,
            clase_objetivo=body.resultado_elegido,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))

    if derivado == "historial" and result.get("datos_suficientes"):
        nota = " Las variables se derivaron del historial real de partidos; tiros a puerta y posesión son estimaciones neutrales por falta de esos datos en la base."
        if isinstance(historial_n, int) and historial_n < 3:
            nota += f" Historial limitado ({historial_n} partido(s) finalizado(s)): la estimación tiene alta incertidumbre."
        result["explicacion"] = (result.get("explicacion") or "") + nota

    # comparativa de cuota
    comp = mlpredict.build_comparativa_cuota(
        result.get("probabilidades"),
        body.cuota_local,
        body.cuota_empate,
        body.cuota_visitante,
        body.resultado_elegido,
        body.stake,
    )
    result["comparativa_cuota"] = comp

    # Contexto de equipos en la explicación
    if result.get("datos_suficientes"):
        base = result.get("explicacion") or ""
        result["explicacion"] = (
            f"Análisis de {body.equipo_local} vs {body.equipo_visitante} ({body.liga}). "
            + base
        )
    else:
        base = result.get("explicacion") or ""
        result["explicacion"] = (
            f"Análisis de {body.equipo_local} vs {body.equipo_visitante} ({body.liga}). "
            + base
        )

    # Garantiza shape completo
    result.setdefault("probabilidades", None)
    result.setdefault("datos_suficientes", False)
    result.setdefault("variables_influyentes", [])
    result.setdefault("comparativa_cuota", comp)
    result.setdefault("advertencia", ADVERTENCIA)
    result.setdefault("modelo_version", mlpredict.model_version_loaded())
    return result


@app.post("/ml/predict")
def predict(
    body: PredictBody,
    x_ai_service_token: str | None = Header(default=None),
) -> dict:
    _check_token(x_ai_service_token)
    if not body.features or not isinstance(body.features, dict):
        raise HTTPException(status_code=422, detail="features es obligatorio")
    try:
        # Validación estricta de formato
        feats = mlpredict.normalize_features(body.features)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    # Si faltan mínimas, respondemos con datos_suficientes:false (no 422)
    result = mlpredict.predict_features(body.features)
    return result


@app.post("/assistant")
def assistant(
    body: AssistantBody,
    x_ai_service_token: str | None = Header(default=None),
) -> dict:
    _check_token(x_ai_service_token)

    # 1) Capa conversacional (saludo, despedida, etc.): NO es un LLM falso.
    intent_conv = conversacion_mod.detectar(body.mensaje)
    if intent_conv:
        if llm_configured():
            messages = [
                {
                    "role": "system",
                    "content": (
                        "Eres el asistente educativo de BetGO (18+, sin dinero real). "
                        "Responde de forma breve, cercana y natural a este mensaje "
                        "conversacional. No inventes contenido del curso."
                    ),
                },
                {"role": "user", "content": body.mensaje},
            ]
            texto, proveedor_llm, _ = try_chat_completion(messages)
            if proveedor_llm == "llm" and texto:
                return {
                    "respuesta": str(texto).strip(),
                    "fuentes": [],
                    "proveedor": "llm",
                }
        resp_conv = conversacion_mod.responder(body.mensaje)
        return {
            "respuesta": resp_conv or "",
            "fuentes": [],
            "proveedor": "conversacion_local",
        }

    # 2) Flujo educativo habitual: retriever + LLM o recuperacion_local.
    historial: list[dict] = []
    if body.historial:
        historial = [{"rol": h.rol, "texto": h.texto} for h in body.historial]

    retriever = Retriever(db_path=Path(AI_DB_PATH))
    try:
        fragments = retriever.score(body.mensaje, top_k=5)
    except Exception:
        fragments = []

    # Fuentes: prioriza lecciones/cursos; si no, knowledge no se expone como fuente de API
    fuentes = sources_from_fragments(fragments)
    contexto = fragments_as_context([f for f in fragments if f.get("tipo") in ("leccion", "curso")])
    if not contexto:
        contexto = fragments_as_context(fragments)

    messages = build_llm_messages(body.mensaje, contexto, historial)
    texto, proveedor, detalle = try_chat_completion(messages)

    if proveedor == "llm" and texto:
        respuesta = str(texto).strip()
    else:
        respuesta = build_local_answer(body.mensaje, [f for f in fragments if f.get("tipo") in ("leccion", "curso")] or fragments)

    return {
        "respuesta": respuesta,
        "fuentes": fuentes,
        "proveedor": proveedor,
    }


@app.post("/recommendations")
def recommendations(
    body: RecommendationsBody,
    x_ai_service_token: str | None = Header(default=None),
) -> dict:
    _check_token(x_ai_service_token)
    try:
        data = analyze_user(body.usuario_id)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=f"BD no disponible: {exc}")
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"error generando recomendaciones: {exc}")
    return {
        "temas_debiles": data.get("temas_debiles", []),
        "recomendaciones": data.get("recomendaciones", []),
        "explicacion": data.get("explicacion", ""),
    }
