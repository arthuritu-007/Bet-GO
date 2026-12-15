"""Tests de la capa de conversación local y del endpoint /ai/status."""

from __future__ import annotations

import pytest

from assistant import conversacion


# ---------------------------------------------------------------------------
# Unidad: detectar / responder
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    "mensaje,espereado",
    [
        ("hola", "saludo"),
        ("buenas", "saludo"),
        ("qué tal", "saludo"),
        ("holaaa", "saludo"),
        ("hey", "saludo"),
        ("buenos días", "saludo"),
        ("hola que tal", "saludo"),
        ("gracias", "agradecimiento"),
        ("muchas gracias", "agradecimiento"),
        ("thx", "agradecimiento"),
        ("adiós", "despedida"),
        ("nos vemos", "despedida"),
        ("hasta luego", "despedida"),
        ("qué puedes hacer", "capacidades"),
        ("para qué sirves", "capacidades"),
        ("quién eres", "identidad"),
        ("cómo te llamas", "identidad"),
        ("cómo estás", "estado_animo"),
        ("qué tal estás", "estado_animo"),
        ("cuéntame un chiste", "broma"),
        ("dime el clima", "fuera_de_tema"),
    ],
)
def test_detectar_intents(mensaje, espereado):
    assert conversacion.detectar(mensaje) == espereado


def test_detectar_pregunta_de_contenido_no_es_conversacional():
    assert conversacion.detectar("¿Qué es la probabilidad implícita de una cuota?") is None
    assert conversacion.detectar("Explícame el valor esperado") is None


def test_gracias_gana_sobre_ambiguedades():
    # «gracias» debe ganar aunque el mensaje sea largo o ambiguo
    assert conversacion.detectar("gracias por la ayuda con las cuotas") == "agradecimiento"


def test_responder_devuelve_variante_del_dataset():
    variantes = conversacion.variantes_de("saludo")
    assert len(variantes) >= 15
    resp = conversacion.responder("hola")
    assert resp in variantes
    assert resp.strip()


def test_rotacion_hola_varia_entre_llamadas():
    """20 llamadas a «hola» deben observar más de 1 variante distinta."""
    conversacion.reiniciar_contadores()
    respuestas = [conversacion.responder("hola") for _ in range(20)]
    assert all(r for r in respuestas)
    distintas = set(respuestas)
    assert len(distintas) > 1, f"se repitió siempre la misma variante: {respuestas[0]!r}"


def test_saludo_tiene_al_menos_15_variantes():
    assert len(conversacion.variantes_de("saludo")) >= 15


def test_responder_rota_entre_variantes():
    conversacion.reiniciar_contadores()
    r1 = conversacion.responder("hola")
    r2 = conversacion.responder("buenas")
    variantes = conversacion.variantes_de("saludo")
    assert r1 in variantes
    assert r2 in variantes
    # Con aleatoriedad real, una tanda amplia casi seguro da variantes distintas
    vistas = {r1, r2}
    for _ in range(12):
        vistas.add(conversacion.responder("hola"))
    assert len(vistas) > 1 or len(variantes) == 1


def test_responder_con_seed_es_determinista():
    a = conversacion.responder("hola", seed=7)
    b = conversacion.responder("hola", seed=7)
    assert a == b
    assert a in conversacion.variantes_de("saludo")


def test_estadisticas_dataset():
    stats = conversacion.estadisticas()
    assert stats["intents"] >= 10
    assert stats["ejemplos"] >= 40
    assert stats["variantes"] >= 50
    assert stats["total_filas"] >= 90
    assert isinstance(stats["archivos"], list) and stats["archivos"]


def test_intents_nuevos_detectan():
    assert conversacion.detectar("dónde están las lecciones") == "navegacion"
    assert conversacion.detectar("cómo uso la app") == "navegacion"
    assert conversacion.detectar("dónde está el simulador") == "navegacion"
    assert conversacion.detectar("cómo cambio el tema") == "navegacion"
    assert conversacion.detectar("cómo gano XP") == "xp_niveles"
    assert conversacion.detectar("para qué sirve la racha") == "xp_niveles"
    assert conversacion.detectar("cómo subo de nivel") == "xp_niveles"


# ---------------------------------------------------------------------------
# Integración: POST /assistant con intents conversacionales
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("mensaje", ["hola", "buenas", "qué tal", "holaaa"])
def test_saludo_via_assistant(client, auth_headers, mensaje):
    r = client.post("/assistant", json={"mensaje": mensaje}, headers=auth_headers)
    assert r.status_code == 200
    data = r.json()
    assert data["proveedor"] == "conversacion_local"
    assert data["fuentes"] == []
    assert data["respuesta"].strip()
    # No debe inventar ni citar lecciones en un saludo
    low = data["respuesta"].lower()
    assert "ganancia neta" not in low
    assert "fuentes citadas" not in low
    assert "«cuotas decimales»" not in low


def test_dos_saludos_variantes(client, auth_headers):
    r1 = client.post("/assistant", json={"mensaje": "hola"}, headers=auth_headers)
    r2 = client.post("/assistant", json={"mensaje": "buenas"}, headers=auth_headers)
    assert r1.status_code == 200 and r2.status_code == 200
    d1, d2 = r1.json(), r2.json()
    variantes = conversacion.variantes_de("saludo")
    assert d1["respuesta"] in variantes
    assert d2["respuesta"] in variantes
    assert d1["proveedor"] == "conversacion_local"
    assert d2["proveedor"] == "conversacion_local"


def test_agradecimiento(client, auth_headers):
    r = client.post("/assistant", json={"mensaje": "gracias"}, headers=auth_headers)
    assert r.status_code == 200
    data = r.json()
    assert data["proveedor"] == "conversacion_local"
    assert data["respuesta"].strip()
    assert conversacion.detectar("gracias") == "agradecimiento"


def test_despedida(client, auth_headers):
    for msg in ("adiós", "nos vemos"):
        r = client.post("/assistant", json={"mensaje": msg}, headers=auth_headers)
        assert r.status_code == 200
        data = r.json()
        assert data["proveedor"] == "conversacion_local"
        assert data["respuesta"].strip()
        assert conversacion.detectar(msg) == "despedida"


def test_capacidades_menciona_betgo_o_lecciones(client, auth_headers):
    r = client.post(
        "/assistant", json={"mensaje": "qué puedes hacer"}, headers=auth_headers
    )
    assert r.status_code == 200
    data = r.json()
    assert data["proveedor"] == "conversacion_local"
    low = data["respuesta"].lower()
    assert "betgo" in low or "leccion" in low
    assert conversacion.detectar("qué puedes hacer") == "capacidades"


def test_fuera_de_tema_no_inventa_leccion(client, auth_headers):
    r = client.post("/assistant", json={"mensaje": "dime el clima"}, headers=auth_headers)
    assert r.status_code == 200
    data = r.json()
    # Aceptamos redirección conversacional o conducta honesta «sin material»
    assert data["proveedor"] in ("conversacion_local", "recuperacion_local")
    assert data["respuesta"].strip()
    low = data["respuesta"].lower()
    # NO debe inventar una lección ni citar fuentes falsas
    assert data["fuentes"] == [] or all(
        f.get("tipo") in ("leccion", "curso") for f in data["fuentes"]
    )
    assert "ganancia neta" not in low
    assert "según el material" not in low or "no" in low
    # O redirige al curso o admite que no está en el material
    assert (
        "betgo" in low
        or "curso" in low
        or "leccion" in low
        or "material" in low
        or "no" in low
    )


def test_navegacion_via_assistant(client, auth_headers):
    r = client.post(
        "/assistant", json={"mensaje": "dónde está el simulador"}, headers=auth_headers
    )
    assert r.status_code == 200
    data = r.json()
    assert data["proveedor"] == "conversacion_local"
    assert data["fuentes"] == []
    low = data["respuesta"].lower()
    secciones = ("simulación", "simulacion", "aprendizaje", "scores", "perfil", "ajustes", "inicio", "ranking", "misiones", "fantasy")
    assert any(s in low for s in secciones), f"la variante debe orientar sobre una sección de la app: {low}"
    assert conversacion.detectar("dónde está el simulador") == "navegacion"


def test_xp_niveles_via_assistant(client, auth_headers):
    r = client.post("/assistant", json={"mensaje": "cómo gano XP"}, headers=auth_headers)
    assert r.status_code == 200
    data = r.json()
    assert data["proveedor"] == "conversacion_local"
    low = data["respuesta"].lower()
    assert "xp" in low
    assert conversacion.detectar("cómo gano XP") == "xp_niveles"


# ---------------------------------------------------------------------------
# GET /ai/status
# ---------------------------------------------------------------------------
def test_ai_status_ok(client, auth_headers):
    r = client.get("/ai/status", headers=auth_headers)
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "ok"
    assert data["model_loaded"] is True
    assert data["model_version"]
    assert data["dataset_version"]
    assert data["llm_provider"] in ("llm", "recuperacion_local")
    assert data["advertencia"]

    # Métricas numéricas coherentes (sin inventar)
    m = data["metricas"]
    for key in (
        "accuracy",
        "f1_macro",
        "roc_auc_ovr_macro",
        "log_loss",
        "precision_macro",
        "recall_macro",
    ):
        assert isinstance(m.get(key), (int, float)), f"metricas.{key} debe ser numérica"
    assert 0.0 <= m["f1_macro"] <= 1.0
    assert 0.0 <= m["accuracy"] <= 1.0
    assert 0.0 <= m["roc_auc_ovr_macro"] <= 1.0

    # Coherencia con metadatos.json (misma fuente que sirve el endpoint)
    import json
    from pathlib import Path
    import config as cfg

    meta_path = Path(cfg.METADATA_PATH)
    if meta_path.is_file():
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        test = meta.get("metricas_seleccionado", {}).get("test", {})
        if test.get("f1_macro") is not None:
            assert abs(m["f1_macro"] - float(test["f1_macro"])) < 1e-6

    # Comparativa de modelos
    assert isinstance(data["comparativa_modelos"], list)
    assert len(data["comparativa_modelos"]) >= 1
    nombres = [c["modelo"] for c in data["comparativa_modelos"]]
    if data.get("ganador"):
        assert data["ganador"] in nombres

    # Datasets con filas > 0
    assert isinstance(data["datasets"], list)
    assert len(data["datasets"]) >= 1
    for ds in data["datasets"]:
        assert ds["archivo"].endswith(".csv")
        assert isinstance(ds["filas"], int) and ds["filas"] > 0
        assert isinstance(ds["columnas"], int) and ds["columnas"] > 0

    # Conversación
    conv = data["conversacion"]
    assert conv["intents"] >= 8
    assert conv["ejemplos"] > 0
    assert conv["variantes"] > 0

    # Entrenamiento
    ent = data["entrenamiento"]
    assert "fecha" in ent
    assert "features" in ent
    assert "clases" in ent


def test_ai_status_sin_token_401(client):
    r = client.get("/ai/status", headers={"X-AI-Service-Token": ""})
    assert r.status_code == 401
    r2 = client.get("/ai/status", headers={"X-AI-Service-Token": "malo"})
    assert r2.status_code == 401
