"""Capa de conversación local del asistente BetGO.

NO es un LLM: detecta intents conversacionales (saludo, despedida, etc.)
sobre datasets CSV y elige una variante de respuesta orgánica.
El proveedor de estas respuestas es «conversacion_local».

Carga fusionada:
  - ai/data/dataset_conversacion.csv  (principal; el POST /conversacion añade aquí)
  - ai/data/conversacion_*.csv        (extras, mismo esquema; se fusionan al iniciar)
"""

from __future__ import annotations

import csv
import hashlib
import random
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from config import DATA_DIR  # noqa: E402

DATASET_PATH: Path = DATA_DIR / "dataset_conversacion.csv"
EXTRA_GLOB: str = "conversacion_*.csv"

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
    "navegacion",
    "xp_niveles",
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
    "navegacion": (
        r"\bdonde (esta|estan|encuentro|encuentran|hay)\b",
        r"\bcomo (uso|utilizo|navego|cambio|funciona|me muevo)\b",
        r"\bsecciones?\b",
        r"\bmenu\b",
        r"\bnavegar\b",
    ),
    "xp_niveles": (
        r"\bxp\b",
        r"\bpuntos de experiencia\b",
        r"\bsub[io] (de )?nivel\b",
        r"\bniveles?\b",
        r"\bracha\b",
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
    "navegacion": (
        "lecciones",
        "seccion",
        "secciones",
        "navegar",
        "menu",
        "simulador",
        "aprendizaje",
        "misiones",
        "ranking",
    ),
    "xp_niveles": ("xp", "experiencia", "racha", "nivel", "niveles"),
    "saludo": ("hola", "holaa", "hey", "buenas", "saludos"),
    "fuera_de_tema": ("clima", "tiempo", "noticias", "nobel", "receta", "cocina", "pelicula"),
}

# Estado de datos (fusión de CSVs + filas añadidas en caliente).
_DATOS: dict[str, dict[str, list[str]]] | None = None
_ARCHIVOS: list[str] = []
_FILAS: int = 0
_RNG = random.Random()  # sin semilla fija: varía en cada llamada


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


def _rutas_csv() -> list[Path]:
    """Principal + extras conversacion_*.csv (mismo esquema de columnas)."""
    rutas = [DATASET_PATH]
    if DATA_DIR.is_dir():
        for path in sorted(DATA_DIR.glob(EXTRA_GLOB)):
            if path.resolve() != DATASET_PATH.resolve() and path.is_file():
                rutas.append(path)
    return rutas


def _filas_de(path: Path) -> list[dict[str, str]]:
    if not path.is_file():
        return []
    out: list[dict[str, str]] = []
    try:
        with path.open("r", encoding="utf-8", newline="") as fh:
            reader = csv.DictReader(fh)
            for row in reader:
                intent = (row.get("intent") or "").strip()
                ejemplo = (row.get("ejemplo_usuario") or "").strip()
                variante = (row.get("variante_respuesta") or "").strip()
                tono = (row.get("tono") or "").strip()
                if not intent or not ejemplo or not variante:
                    continue
                out.append(
                    {
                        "intent": intent,
                        "ejemplo_usuario": ejemplo,
                        "variante_respuesta": variante,
                        "tono": tono,
                    }
                )
    except Exception:
        return []
    return out


def recargar() -> None:
    """Fuerza la recarga de todos los CSV de conversación (tras añadir extras)."""
    global _DATOS, _ARCHIVOS, _FILAS
    data: dict[str, dict[str, list[str]]] = {}
    archivos: list[str] = []
    filas = 0
    for path in _rutas_csv():
        rows = _filas_de(path)
        if not rows and path == DATASET_PATH and not path.is_file():
            continue
        if path.is_file():
            archivos.append(path.name)
        for row in rows:
            filas += 1
            intent = row["intent"]
            bucket = data.setdefault(intent, {"ejemplos": [], "variantes": [], "tonos": []})
            if row["ejemplo_usuario"] not in bucket["ejemplos"]:
                bucket["ejemplos"].append(row["ejemplo_usuario"])
            if row["variante_respuesta"] not in bucket["variantes"]:
                bucket["variantes"].append(row["variante_respuesta"])
            if row["tono"] and row["tono"] not in bucket["tonos"]:
                bucket["tonos"].append(row["tono"])
    _DATOS = data
    _ARCHIVOS = archivos
    _FILAS = filas


def _cargar_dataset() -> dict[str, dict[str, list[str]]]:
    """Cache de la fusión de CSVs (principal + extras)."""
    global _DATOS
    if _DATOS is None:
        recargar()
    assert _DATOS is not None
    return _DATOS


def archivos_cargados() -> list[str]:
    _cargar_dataset()
    return list(_ARCHIVOS)


def total_filas() -> int:
    _cargar_dataset()
    return _FILAS


def variantes_de(intent: str) -> list[str]:
    data = _cargar_dataset()
    return list(data.get(intent, {}).get("variantes", []))


def ejemplos_de(intent: str) -> list[str]:
    data = _cargar_dataset()
    return list(data.get(intent, {}).get("ejemplos", []))


def intents_disponibles() -> list[str]:
    return list(_cargar_dataset().keys())


def estadisticas() -> dict[str, object]:
    """Conteos reales del dataset de conversación (fusión de CSVs)."""
    data = _cargar_dataset()
    ejemplos = sum(len(v["ejemplos"]) for v in data.values())
    variantes = sum(len(v["variantes"]) for v in data.values())
    return {
        "intents": len(data),
        "ejemplos": ejemplos,
        "variantes": variantes,
        "total_filas": _FILAS,
        "archivos": list(_ARCHIVOS),
    }


def resumen() -> dict[str, object]:
    """Agregado para GET /conversacion (panel admin)."""
    data = _cargar_dataset()
    intents = [
        {
            "intent": intent,
            "ejemplos": list(bucket.get("ejemplos", [])),
            "variantes": list(bucket.get("variantes", [])),
        }
        for intent, bucket in data.items()
    ]
    return {
        "intents": intents,
        "total_filas": _FILAS,
        "archivos": list(_ARCHIVOS),
    }


def agregar_fila(
    intent: str,
    ejemplo_usuario: str,
    variante_respuesta: str,
    tono: str = "",
) -> dict[str, str]:
    """Añade una fila al CSV principal y la registra en memoria."""
    global _FILAS
    fila = {
        "intent": (intent or "").strip(),
        "ejemplo_usuario": (ejemplo_usuario or "").strip(),
        "variante_respuesta": (variante_respuesta or "").strip(),
        "tono": (tono or "").strip(),
    }
    if not fila["intent"] or not fila["ejemplo_usuario"] or not fila["variante_respuesta"]:
        raise ValueError("intent, ejemplo_usuario y variante_respuesta son obligatorios")
    if len(fila["intent"]) > 300 or len(fila["ejemplo_usuario"]) > 300 or len(fila["variante_respuesta"]) > 300:
        raise ValueError("Los textos no pueden superar 300 caracteres")

    fieldnames = ["intent", "ejemplo_usuario", "variante_respuesta", "tono"]
    nuevo = not DATASET_PATH.is_file()
    with DATASET_PATH.open("a", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames, quoting=csv.QUOTE_MINIMAL)
        if nuevo:
            writer.writeheader()
        writer.writerow(fila)

    # Registra en memoria sin reabrir todo el disco si ya está cargado.
    data = _cargar_dataset()
    bucket = data.setdefault(
        fila["intent"], {"ejemplos": [], "variantes": [], "tonos": []}
    )
    if fila["ejemplo_usuario"] not in bucket["ejemplos"]:
        bucket["ejemplos"].append(fila["ejemplo_usuario"])
    if fila["variante_respuesta"] not in bucket["variantes"]:
        bucket["variantes"].append(fila["variante_respuesta"])
    if fila["tono"] and fila["tono"] not in bucket["tonos"]:
        bucket["tonos"].append(fila["tono"])
    _FILAS += 1
    return fila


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
            # Palabra completa o prefijo de palabra (nivel ~ niveles).
            # Evita falsos positivos por subcadena (p. ej. «xp» dentro de «explicame»).
            if term in tokens:
                return intent
            if re.search(rf"\b{re.escape(term)}", norm):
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

    Sin `seed` usa aleatoriedad real: cada llamada puede devolver una
    variante distinta (no hay fórmula fija por mensaje).
    Con `seed` la elección es determinista (hash de mensaje+seed) para tests.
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
        idx = _RNG.randrange(len(variantes))
        _CONTADORES[intent] = _CONTADORES.get(intent, 0) + 1
    return variantes[idx]


def reiniciar_contadores() -> None:
    """Útil en tests: limpia contadores de rotación."""
    _CONTADORES.clear()
