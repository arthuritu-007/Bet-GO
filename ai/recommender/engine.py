"""Motor de recomendaciones personalizadas BetGO (datos REALES del usuario)."""

from __future__ import annotations

import re
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from config import AI_DB_PATH  # noqa: E402

UMBRAL_DEBIL = 0.7
MIN_INTENTOS = 2
_MAX_RAZON_LEN = 280

_PALABRAS_TEMA = {
    "cuota": "cuotas",
    "cuotas": "cuotas",
    "probabilidad": "probabilidad",
    "probabilidades": "probabilidad",
    "valor esperado": "valor esperado",
    "ev": "valor esperado",
    "margen": "margen",
    "estadistica": "estadística",
    "estadística": "estadística",
    "promedio": "estadística",
    "tendencia": "estadística",
    "bankroll": "gestión de bankroll",
    "banca": "gestión de bankroll",
    "riesgo": "riesgo",
    "h2h": "enfrentamientos directos",
    "analisis": "análisis",
    "análisis": "análisis",
    "escenario": "escenarios",
}


def _connect(db_path: Path | None = None) -> sqlite3.Connection:
    path = Path(db_path) if db_path else Path(AI_DB_PATH)
    if not path.is_file():
        raise FileNotFoundError(f"No se encontró la BD en {path}")
    conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def _normalize_tema(titulo: str) -> str:
    if not titulo:
        return "general"
    low = titulo.lower()
    for key, tema in _PALABRAS_TEMA.items():
        if key in low:
            return tema
    # usa el título de la lección como tema
    return titulo.strip().lower()[:60]


def analyze_user(usuario_id: int, db_path: Path | None = None) -> dict:
    """Analiza el progreso REAL del usuario y produce recomendaciones explicadas."""
    usuario_id = int(usuario_id)
    conn = _connect(db_path)
    try:
        # respuestas por tema (lección/curso)
        rows = conn.execute(
            """
            SELECT p.id AS pregunta_id,
                   p.leccion_id AS leccion_id,
                   l.titulo AS leccion_titulo,
                   l.curso_id AS curso_id,
                   c.titulo AS curso_titulo,
                   ru.acertada AS acertada
            FROM respuestas_usuario ru
            JOIN preguntas p ON p.id = ru.pregunta_id
            JOIN lecciones l ON l.id = p.leccion_id
            JOIN cursos c ON c.id = l.curso_id
            WHERE ru.usuario_id = ?
            """,
            (usuario_id,),
        ).fetchall()

        progreso = conn.execute(
            """
            SELECT pl.leccion_id AS leccion_id,
                   pl.completada AS completada,
                   l.titulo AS leccion_titulo,
                   l.curso_id AS curso_id,
                   c.titulo AS curso_titulo
            FROM progreso_lecciones pl
            JOIN lecciones l ON l.id = pl.leccion_id
            JOIN cursos c ON c.id = l.curso_id
            WHERE pl.usuario_id = ?
            """,
            (usuario_id,),
        ).fetchall()

        lecciones_all = conn.execute(
            """
            SELECT l.id AS id, l.titulo AS titulo, l.curso_id AS curso_id,
                   c.titulo AS curso_titulo
            FROM lecciones l
            JOIN cursos c ON c.id = l.curso_id
            ORDER BY c.orden, l.orden
            """
        ).fetchall()

        preguntas_all = conn.execute(
            """
            SELECT p.id AS id, p.enunciado AS enunciado,
                   p.leccion_id AS leccion_id, l.titulo AS leccion_titulo
            FROM preguntas p
            JOIN lecciones l ON l.id = p.leccion_id
            """
        ).fetchall()

        # quizResults / intentos
        n_intentos = conn.execute(
            "SELECT COUNT(*) FROM respuestas_usuario WHERE usuario_id = ?",
            (usuario_id,),
        ).fetchone()[0]

        # simulaciones (para explicación global)
        sims = conn.execute(
            """
            SELECT resultado, COUNT(*) as n FROM simulaciones
            WHERE usuario_id = ? GROUP BY resultado
            """,
            (usuario_id,),
        ).fetchall()
    finally:
        conn.close()

    if n_intentos < 1 and not progreso:
        return {
            "temas_debiles": [],
            "recomendaciones": [],
            "explicacion": (
                "Aún no hay suficientes datos de tu progreso en la plataforma para "
                "elaborar recomendaciones personalizadas. Completa alguna lección o "
                "cuestionario y vuelve a consultar."
            ),
        }

    # Agrega aciertos por tema (título de lección normalizado)
    stats: dict[str, dict] = {}
    failures_by_lesson: dict[str, dict] = {}
    for r in rows:
        tema = _normalize_tema(r["leccion_titulo"])
        s = stats.setdefault(tema, {"aciertos": 0, "intentos": 0, "leccion_id": r["leccion_id"], "leccion_titulo": r["leccion_titulo"], "curso_id": r["curso_id"]})
        s["intentos"] += 1
        if int(r["acertada"]) == 1:
            s["aciertos"] += 1
        else:
            fl = failures_by_lesson.setdefault(
                str(r["leccion_id"]),
                {"count": 0, "titulo": r["leccion_titulo"], "pregunta_ids": []},
            )
            fl["count"] += 1
            fl["pregunta_ids"].append(int(r["pregunta_id"]))

    temas_debiles = []
    for tema, s in stats.items():
        tasa = s["aciertos"] / s["intentos"] if s["intentos"] else 0.0
        if s["intentos"] >= MIN_INTENTOS and tasa < UMBRAL_DEBIL:
            temas_debiles.append(
                {
                    "tema": tema,
                    "tasa_acierto": round(float(tasa), 4),
                    "intentos": int(s["intentos"]),
                }
            )
    temas_debiles.sort(key=lambda x: x["tasa_acierto"])

    completadas = {
        int(r["leccion_id"]) for r in progreso if int(r["completada"] or 0) == 1
    }
    recomendaciones: list[dict] = []

    # 1) Lecciones NO completadas de temas débiles (o del curso con fallos)
    cursos_debiles = {
        s["curso_id"] for s in stats.values() if s["intentos"] >= MIN_INTENTOS and (s["aciertos"] / s["intentos"]) < UMBRAL_DEBIL
    }
    for lec in lecciones_all:
        lid = int(lec["id"])
        if lid in completadas:
            continue
        tema_lec = _normalize_tema(lec["titulo"])
        es_debil = tema_lec in {t["tema"] for t in temas_debiles} or int(lec["curso_id"]) in cursos_debiles
        if not es_debil:
            continue
        razon = None
        for t in temas_debiles:
            if t["tema"] == tema_lec:
                razon = (
                    f"Tienes un {t['tasa_acierto']:.0%} de acierto en «{t['tema']}» "
                    f"({t['intentos']} intentos); esta lección refuerza ese tema."
                )
                break
        if razon is None:
            # buscamos fallos en la misma lección o curso
            for fl in failures_by_lesson.values():
                if fl["titulo"] == lec["titulo"] or tema_lec == _normalize_tema(fl["titulo"]):
                    razon = (
                        f"Fallaste {fl['count']} de tus respuestas en «{fl['titulo']}»; "
                        f"conviene repasar «{lec['titulo']}»."
                    )
                    break
        if razon is None:
            s = next((s for s in stats.values() if s["curso_id"] == lec["curso_id"] and s["intentos"] >= MIN_INTENTOS and (s["aciertos"] / s["intentos"]) < UMBRAL_DEBIL), None)
            if s:
                razon = (
                    f"En el curso «{lec['curso_titulo']}» llevas {s['aciertos']}/{s['intentos']} aciertos; "
                    f"«{lec['titulo']}» sigue sin completar."
                )
            else:
                razon = f"Lección pendiente del curso «{lec['curso_titulo']}» relacionada con tu progreso."
        recomendaciones.append(
            {
                "tipo": "leccion",
                "id": lid,
                "titulo": lec["titulo"],
                "razon": razon[:_MAX_RAZON_LEN],
            }
        )

    # 2) Ejercicios: preguntas falladas para reintentar
    for leccion_id, fl in list(failures_by_lesson.items())[:5]:
        # buscamos preguntas de esa lección
        preguntas_lec = [p for p in preguntas_all if int(p["leccion_id"]) == int(leccion_id)]
        for p in preguntas_lec[:2]:
            recomendaciones.append(
                {
                    "tipo": "ejercicio",
                    "id": int(p["id"]),
                    "titulo": p["enunciado"],
                    "razon": (
                        f"Fallaste {fl['count']} de tus intentos en la lección "
                        f"«{fl['titulo']}»; reintenta este ejercicio."
                    )[:_MAX_RAZON_LEN],
                }
            )

    # Explicación global honesta
    if not rows and progreso:
        explicacion = (
            f"Has completado {len(completadas)} lección(es), pero todavía no hay "
            f"respuestas de cuestionario suficientes para detectar temas débiles. "
            f"Te recomendamos practicar los ejercicios de las lecciones que has estudiado."
        )
    elif not temas_debiles and rows:
        n_ok = sum(1 for r in rows if int(r["acertada"]) == 1)
        explicacion = (
            f"Tu tasa global de acierto es {n_ok}/{len(rows)}. No detectamos temas "
            f"por debajo del {UMBRAL_DEBIL:.0%} con al menos {MIN_INTENTOS} intentos. "
            f"¡Sigue así! Si quieres, repasa las lecciones pendientes sugeridas."
        )
    else:
        partes = []
        for t in temas_debiles:
            partes.append(f"«{t['tema']}» ({t['tasa_acierto']:.0%} en {t['intentos']} intentos)")
        explicacion = (
            f"Detectamos {len(temas_debiles)} tema(s) que conviene reforzar: "
            + ", ".join(partes)
            + ". Las recomendaciones siguientes apuntan a esos huecos concretos."
        )
        if n_intentos:
            explicacion += f" (Total de respuestas registradas: {n_intentos}.)"

    return {
        "temas_debiles": temas_debiles,
        "recomendaciones": recomendaciones[:12],
        "explicacion": explicacion,
    }
