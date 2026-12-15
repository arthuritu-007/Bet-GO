"""Capa de conversación local del asistente BetGO.

NO es un LLM: detecta intents conversacionales (saludo, despedida, etc.)
sobre un dataset CSV y elige una variante de respuesta orgánica.
El proveedor de estas respuestas es «conversacion_local».
"""

from __future__ import annotations

import csv
import hashlib
import re
import sys
import unicodedata
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from config import DATA_DIR  # noqa: E402

DATASET_PATH: Path = DATA_DIR / "dataset_conversacion.csv"

# Orden de prioridad: los intents más específicos se evalúan primero.
# «gracias» gana sobre ambigüedades; «hola que tal» cae en saludo.
_PRIORIDAD_INTENTS: tuple[str, ...] = (
    "agradecimiento",
    "despedida",
    "identidad",
    "capacidades",
    "estado_animo",
    "broma",
    "animo",
    "saludo",
    "fuera_de_tema",
)

# Patrones sobre el texto normalizado (sin tildes, sin signos).
_PATRONES: dict[str, tuple[str, ...]] = {
    "agradecimiento": (
        r"\bgracias\b",
        r"\bgrax\b",
        r"\bthx\b",
        r"\bagradezc[oa]\b",
        r"\bmil gracias\b",
    ),
    "despedida": (
        r"\badios\b",
        r"\bhasta luego\b",
        r"\bhasta pronto\b",
        r"\bnos vemos\b",
        r"\bchao\b",
        r"\bbye\b",
        r"\bme voy\b",
        r"\bhasta la proxima\b",
    ),
    "identidad": (
        r"\bquien eres\b",
        r"\bque eres\b",
        r"\bcomo te llamas\b",
        r"\btu nombre\b",
        r"\beres un bot\b",
        r"\beres una ia\b",
        r"\beres un robot\b",
    ),
    "capacidades": (
        r"\bque puedes hacer\b",
        r"\bpara que sirves\b",
        r"\bque sabes hacer\b",
        r"\ben que me ayudas\b",
        r"\bque haces\b",
        r"\bque me ofreces\b",
        r"\bayuda\b",
        r"\bhelp\b",
    ),
    "estado_animo": (
        r"\bcomo estas\b",
        r"\bque tal estas\b",
        r"\bcomo te va\b",
        r"\bcomo andas\b",
        r"\btodo bien\b",
        r"\bque tal te va\b",
    ),
    "broma": (
        r"\bchiste\b",
        r"\bhazme reir\b",
        r"\bgracioso\b",
        r"\bbroma\b",
        r"\beres aburrido\b",
        r"\bcuentame algo divertido\b",
    ),
    "animo": (
        r"\banimo\b",
        r"\bmotivad[oa]\b",
        r"\bganas de aprender\b",
        r"\bvamos a por ello\b",
        r"\bvamos alla\b",
        r"\ba tope\b",
        r"\bgenial vamos\b",
    ),
    "saludo": (
        r"\bhola+\b",
        r"\bhey\b",
        r"\bholaaa\b",
        r"\bbuenas\b",
        r"\bbuenos dias\b",
        r"\bbuenas tardes\b",
        r"\bbuenas noches\b",
        r"\bque tal\b",
        r"\bsaludos\b",
        r"\bque hay\b",
    ),
    "fuera_de_tema": (
        r"\bclima\b",
        r"\btiempo hace\b",
        r"\bque tiempo\b",
        r"\bnoticias\b",
        r"\bnobel\b",
        r"\breceta\b",
        r"\bcocina\b",
        r"\bpelicula\b",
        r"\bmusica\b",
        r"\bquien gano\b",
        r"\bhora es\b",
        r"\bque hora\b",
    ),
}

# Términos sueltos (fallback) por intent, ya normalizados.
_TERMINOS: dict[str, tuple[str, ...]] = {
    "agradecimiento": ("gracias", "grax", "agradezco", "agradecido"),
    "despedida": ("adios", "chao", "bye", "vemos", "luego"),
    "identidad": ("eres", "llamas", "nombre", "bot", "robot"),
    "capacidades": ("puedes", "sirves", "ayudas", "ayuda", "haces", "capacidades"),
    "estado_animo": ("estas", "andas", "cuentame estas"),
    "broma": ("chiste", "reir", "gracioso", "broma", "aburrido"),
    "animo": ("animo", "motivado", "motivada", "ganar", "tope", "vamos"),
    "saludo": ("hola", "holaa", "hey", "buenas", "saludos"),
    "fuera_de_tema": ("clima", "tiempo", "noticias", "nobel", "receta", "cocina", "pelicula"),
}


def normalizar(texto: str) -> str:
    """Minúsculas, sin tildes, sin signos, espacios colapsados."""
    if not texto:
        return ""
    t = texto.lower().strip()
    t = unicodedata.normalize("NFD", t)
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    t = re.sub(r"[^\w\s]", " ", t, flags=re.UNICODE)
    t = re.sub(r"\s+", " ", t).strip()
    return t


@lru_cache(maxsize=1)
def _cargar_dataset() -> dict[str, dict[str, list[str]]]:
    """Carga dataset_conversacion.csv (cacheado al primer uso).

    Devuelve {intent: {"ejemplos": [...], "variantes": [...], "tonos": [...]}}
    preservando el orden de primera aparición.
    """
    data: dict[str, dict[str, list[str]]] = {}
    if not DATASET_PATH.is_file():
        return data
    with DATASET_PATH.open("r", encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            intent = (row.get("intent") or "").strip()
            ejemplo = (row.get("ejemplo_usuario") or "").strip()
            variante = (row.get("variante_respuesta") or "").strip()
            tono = (row.get("tono") or "").strip()
            if not intent or not ejemplo or not variante:
                continue
            bucket = data.setdefault(intent, {"ejemplos": [], "variantes": [], "tonos": []})
            if ejemplo not in bucket["ejemplos"]:
                bucket["ejemplos"].append(ejemplo)
            if variante not in bucket["variantes"]:
                bucket["variantes"].append(variante)
            if tono and tono not in bucket["tonos"]:
                bucket["tonos"].append(tono)
    return data


def variantes_de(intent: str) -> list[str]:
    data = _cargar_dataset()
    return list(data.get(intent, {}).get("variantes", []))


def ejemplos_de(intent: str) -> list[str]:
    data = _cargar_dataset()
    return list(data.get(intent, {}).get("ejemplos", []))


def intents_disponibles() -> list[str]:
    return list(_cargar_dataset().keys())


def estadisticas() -> dict[str, int]:
    """Conteos reales del dataset de conversación."""
    data = _cargar_dataset()
    ejemplos = sum(len(v["ejemplos"]) for v in data.values())
    variantes = sum(len(v["variantes"]) for v in data.values())
    return {
        "intents": len(data),
        "ejemplos": ejemplos,
        "variantes": variantes,
    }


def _match_ejemplo(norm: str) -> str | None:
    """Coincidencia exacta (normalizada) contra los ejemplos del dataset."""
    if not norm:
        return None
    data = _cargar_dataset()
    # Prioriza el orden de _PRIORIDAD_INTENTS si un ejemplo estuviera duplicado.
    for intent in _PRIORIDAD_INTENTS:
        for ej in data.get(intent, {}).get("ejemplos", []):
            if normalizar(ej) == norm:
                return intent
    for intent, bucket in data.items():
        if intent in _PRIORIDAD_INTENTS:
            continue
        for ej in bucket.get("ejemplos", []):
            if normalizar(ej) == norm:
                return intent
    return None


def _match_patron(norm: str) -> str | None:
    for intent in _PRIORIDAD_INTENTS:
        for pat in _PATRONES.get(intent, ()):
            if re.search(pat, norm):
                return intent
    return None


def _match_termino(norm: str) -> str | None:
    tokens = set(norm.split())
    if not tokens:
        return None
    for intent in _PRIORIDAD_INTENTS:
        for term in _TERMINOS.get(intent, ()):
            if term in tokens or term in norm:
                return intent
    return None


def _es_frase_corta(norm: str) -> bool:
    """La capa conversacional cubre frases cortas típicas, no preguntas de contenido."""
    return len(norm) <= 60 and len(norm.split()) <= 10


def detectar(mensaje: str) -> str | None:
    """Devuelve el intent conversacional o None si no es un mensaje de conversación."""
    norm = normalizar(mensaje)
    if not norm:
        return None
    intent = _match_ejemplo(norm)
    if intent:
        return intent
    if not _es_frase_corta(norm):
        return None
    intent = _match_patron(norm)
    if intent:
        return intent
    return _match_termino(norm)


def _indice_variante(mensaje: str, seed: int | None, n: int) -> int:
    if n <= 0:
        return 0
    if seed is not None:
        raw = f"{normalizar(mensaje)}|{seed}"
    else:
        raw = normalizar(mensaje)
    digest = hashlib.md5(raw.encode("utf-8")).hexdigest()
    return int(digest, 16) % n


_CONTADORES: dict[str, int] = {}


def responder(mensaje: str, seed: int | None = None) -> str | None:
    """Elige una variante de respuesta para el intent detectado.

    Con `seed` la elección es determinista (hash de mensaje+seed).
    Sin `seed` rota por intent (contador) para que turnos sucesivos varíen.
    """
    intent = detectar(mensaje)
    if not intent:
        return None
    variantes = variantes_de(intent)
    if not variantes:
        return None
    if seed is not None:
        idx = _indice_variante(mensaje, seed, len(variantes))
    else:
        idx = _CONTADORES.get(intent, 0) % len(variantes)
        _CONTADORES[intent] = _CONTADORES.get(intent, 0) + 1
    return variantes[idx]


def reiniciar_contadores() -> None:
    """Útil en tests: limpia la rotación de variantes."""
    _CONTADORES.clear()
