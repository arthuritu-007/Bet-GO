"""Generación determinista de datasets del módulo de IA de BetGO.

Uso: python -m ml.dataset
"""

from __future__ import annotations

import math
import random
import sqlite3
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from config import (  # noqa: E402
    AI_DB_PATH,
    DATASET_CUOTAS,
    DATASET_EJERCICIOS,
    DATASET_PARTIDOS,
    DATASET_SEED,
    DATA_DIR,
    DICCIONARIO_PATH,
    FEATURE_RANGES,
    LIGAS,
    RESULTADOS,
)

N_PARTIDOS = 6000
TEAMS_PER_LEAGUE = {
    "LaLiga": [
        "Real Madrid",
        "Barcelona",
        "Atlético",
        "Sevilla",
        "Valencia",
        "Villarreal",
        "Real Sociedad",
        "Athletic",
        "Betis",
        "Girona",
    ],
    "Premier League": [
        "Manchester City",
        "Arsenal",
        "Liverpool",
        "Chelsea",
        "Manchester United",
        "Tottenham",
        "Newcastle",
        "Aston Villa",
        "Brighton",
        "West Ham",
    ],
    "Serie A": [
        "Inter",
        "Milan",
        "Juventus",
        "Napoli",
        "Roma",
        "Lazio",
        "Atalanta",
        "Fiorentina",
        "Bologna",
        "Torino",
    ],
    "Bundesliga": [
        "Bayern",
        "Dortmund",
        "Leverkusen",
        "Leipzig",
        "Frankfurt",
        "Wolfsburg",
        "Freiburg",
        "Union Berlin",
        "Mainz",
        "Hoffenheim",
    ],
    "NFL": [
        "Chiefs",
        "Bills",
        "Eagles",
        "49ers",
        "Cowboys",
        "Ravens",
        "Bengals",
        "Lions",
        "Dolphins",
        "Jets",
    ],
    "NBA": [
        "Celtics",
        "Nuggets",
        "Bucks",
        "Lakers",
        "Warriors",
        "Heat",
        "Suns",
        "76ers",
        "Knicks",
        "Mavericks",
    ],
    "NHL": [
        "Oilers",
        "Panthers",
        "Avalanche",
        "Stars",
        "Rangers",
        "Bruins",
        "Hurricanes",
        "Golden Knights",
        "Maple Leafs",
        "Kings",
    ],
}


def _seed_all(seed: int = DATASET_SEED) -> np.random.Generator:
    random.seed(seed)
    np.random.seed(seed)
    return np.random.default_rng(seed)


def _elo_update(elo_a: float, elo_b: float, score_a: float, k: float = 24.0) -> tuple[float, float]:
    expected_a = 1.0 / (1.0 + 10 ** ((elo_b - elo_a) / 400.0))
    expected_b = 1.0 - expected_a
    new_a = elo_a + k * (score_a - expected_a)
    new_b = elo_b + k * ((1.0 - score_a) - expected_b)
    return new_a, new_b


def _sample_features(
    rng: np.random.Generator,
    elo: float,
    is_home: bool,
    liga: str,
) -> dict[str, float]:
    """Genera features pre-partido plausibles a partir del rating Elo del equipo."""
    strength = (elo - 1500.0) / 500.0  # ≈ -1.4 .. 1.4
    # Deportes de alto marcador vs bajos
    if liga in ("NFL",):
        goals_scale, shots_scale = 0.35, 1.2
    elif liga in ("NBA",):
        goals_scale, shots_scale = 4.5, 2.8
    elif liga in ("NHL",):
        goals_scale, shots_scale = 0.55, 1.6
    else:
        goals_scale, shots_scale = 1.0, 1.5

    forma = float(np.clip(rng.normal(6.0 + strength * 2.2, 1.8), 0.0, 12.0))
    prom_gf = float(np.clip(rng.normal((1.35 + strength * 0.7) * goals_scale, 0.55 * goals_scale), 0.0, 15.0))
    prom_gc = float(np.clip(rng.normal((1.25 - strength * 0.55) * goals_scale, 0.5 * goals_scale), 0.0, 15.0))
    tiros = float(np.clip(rng.normal((12.0 + strength * 4.0) * shots_scale, 2.8 * shots_scale), 0.0, 40.0))
    posesion = float(np.clip(rng.normal(50.0 + strength * 7.5 + (3.0 if is_home else 0.0), 6.5), 0.0, 100.0))
    dias = float(np.clip(rng.normal(5.2, 2.4), 0.0, 30.0))
    racha = float(np.clip(rng.poisson(max(0.2, 1.8 - strength * 1.1)), 0.0, 20.0))
    return {
        "es_local_bin": 1.0 if is_home else 0.0,
        "forma_puntos_5": round(forma, 2),
        "prom_goles_favor": round(prom_gf, 2),
        "prom_goles_contra": round(prom_gc, 2),
        "prom_tiros_puerta": round(tiros, 2),
        "prom_posesion_pct": round(posesion, 2),
        "dias_descanso": round(dias, 2),
        "racha_sin_ganar": round(racha, 2),
        "rating_elo": round(elo, 1),
    }


def _simulate_result(
    rng: np.random.Generator,
    home: dict[str, float],
    away: dict[str, float],
    liga: str,
) -> str:
    """Resultado vía fuerzas latentes (Elo + forma + localía)."""
    home_adv = 80.0
    elo_diff = (home["rating_elo"] + home_adv) - away["rating_elo"]
    forma_diff = (home["forma_puntos_5"] - away["forma_puntos_5"]) * 12.0
    goal_diff = (home["prom_goles_favor"] - home["prom_goles_contra"]) - (
        away["prom_goles_favor"] - away["prom_goles_contra"]
    )
    scale = 2.2 if liga not in ("NFL", "NBA", "NHL") else 1.4
    latent = (elo_diff / 100.0) * 0.55 + forma_diff / 40.0 + goal_diff * 0.35
    noise = rng.normal(0.0, scale)
    score = latent + noise
    # Empates más probables en deportes de bajo marcador (~20-25% en fútbol)
    if liga == "NBA":
        draw_band = 0.35
    elif liga in ("NFL", "NHL"):
        draw_band = 1.05
    else:
        draw_band = 0.95
    if abs(score) < draw_band:
        return "empate"
    return "local" if score > 0 else "visitante"


def _implicit_and_odds(
    rng: np.random.Generator,
    probs: tuple[float, float, float],
) -> tuple[float, float, float, float]:
    """Cuotas decimales con margen de mercado 3-12%."""
    margin = float(rng.uniform(0.03, 0.12))
    raw = np.array(probs, dtype=float) * (1.0 + margin)
    # Evitar cuotas imposibles
    raw = np.clip(raw, 0.01, 0.98)
    odds = 1.0 / raw
    odds = np.clip(odds, 1.01, 25.0)
    return float(round(odds[0], 2)), float(round(odds[1], 2)), float(round(odds[2], 2)), margin


def _latent_probs(
    rng: np.random.Generator,
    home: dict[str, float],
    away: dict[str, float],
    liga: str,
) -> tuple[float, float, float]:
    home_adv = 80.0
    elo_diff = (home["rating_elo"] + home_adv) - away["rating_elo"]
    forma_diff = home["forma_puntos_5"] - away["forma_puntos_5"]
    z = (elo_diff / 100.0) * 0.55 + forma_diff / 40.0
    p_home = 1.0 / (1.0 + math.exp(-z))
    draw_base = 0.28 if liga in ("NFL", "NHL") else (0.12 if liga == "NBA" else 0.24)
    p_draw = draw_base * (1.0 - abs(p_home - 0.5) * 1.2)
    p_draw = max(0.08, min(0.35, p_draw))
    p_away = max(0.05, 1.0 - p_home - p_draw)
    total = p_home + p_draw + p_away
    return p_home / total, p_draw / total, p_away / total


def generate_partidos(n: int = N_PARTIDOS, seed: int = DATASET_SEED) -> pd.DataFrame:
    rng = _seed_all(seed)
    rows: list[dict] = []
    # Ratings iniciales por equipo
    ratings: dict[tuple[str, str], float] = {}
    for liga, teams in TEAMS_PER_LEAGUE.items():
        base = rng.uniform(1350, 1650, size=len(teams))
        for team, r in zip(teams, base):
            ratings[(liga, team)] = float(r)

    start = pd.Timestamp("2018-08-01")
    for i in range(n):
        liga = LIGAS[i % len(LIGAS)]
        teams = TEAMS_PER_LEAGUE[liga]
        home_t, away_t = rng.choice(teams, size=2, replace=False)
        home = _sample_features(rng, ratings[(liga, home_t)], True, liga)
        away = _sample_features(rng, ratings[(liga, away_t)], False, liga)
        resultado = _simulate_result(rng, home, away, liga)

        # Elegimos la perspectiva "equipo analizado" = local para el dataset principal
        # (es_local_bin=1). Generamos también filas visitantes espejo para diversidad.
        if i % 2 == 0:
            feats = home
        else:
            feats = {
                **away,
                "es_local_bin": 0.0,
            }
            # resultado desde la perspectiva del equipo analizado (visitante)
            if resultado == "local":
                resultado = "visitante"
            elif resultado == "visitante":
                resultado = "local"

        # Actualiza Elo tras el partido
        if resultado == "local":
            score_home = 1.0
        elif resultado == "visitante":
            score_home = 0.0
        else:
            score_home = 0.5
        nh, na = _elo_update(
            ratings[(liga, home_t)],
            ratings[(liga, away_t)],
            score_home,
        )
        ratings[(liga, home_t)] = nh
        ratings[(liga, away_t)] = na

        fecha = start + pd.Timedelta(days=int(rng.integers(0, 2800)))
        rows.append(
            {
                "id_partido": f"SYN-{i:05d}",
                "fecha": fecha.strftime("%Y-%m-%d"),
                "liga": liga,
                **feats,
                "resultado": resultado,
                "fuente": "sintetico",
            }
        )

    df = pd.DataFrame(rows)
    return df


def generate_cuotas(partidos: pd.DataFrame, seed: int = DATASET_SEED) -> pd.DataFrame:
    rng = np.random.default_rng(seed + 1)
    rows = []
    for _, row in partidos.iterrows():
        # Probabilidades latentes alineadas con features + ruido
        z = (
            (row["rating_elo"] - 1500.0) / 400.0
            + (row["forma_puntos_5"] - 6.0) / 18.0
            + (1.0 if row["es_local_bin"] == 1 else -0.15) * 0.35
        )
        p_home = 1.0 / (1.0 + math.exp(-z))
        p_draw = 0.22 * (1.0 - abs(p_home - 0.5))
        p_draw = max(0.08, min(0.32, p_draw))
        p_away = max(0.05, 1.0 - p_home - p_draw)
        total = p_home + p_draw + p_away
        p_home, p_draw, p_away = p_home / total, p_draw / total, p_away / total
        c_local, c_emp, c_visit, margin = _implicit_and_odds(
            rng, (p_home, p_draw, p_away)
        )
        imp_l = 1.0 / c_local
        imp_e = 1.0 / c_emp
        imp_v = 1.0 / c_visit
        rows.append(
            {
                "id_partido": row["id_partido"],
                "cuota_local": c_local,
                "cuota_empate": c_emp,
                "cuota_visitante": c_visit,
                "prob_implicita_local": round(imp_l, 4),
                "prob_implicita_empate": round(imp_e, 4),
                "prob_implicita_visitante": round(imp_v, 4),
                "margen_mercado_pct": round((imp_l + imp_e + imp_v - 1.0) * 100.0, 3),
                "prob_modelo_local": None,
                "prob_modelo_empate": None,
                "prob_modelo_visitante": None,
                "valor_esperado_bg": None,
            }
        )
    return pd.DataFrame(rows)


def generate_ejercicios(db_path: Path | None = None) -> pd.DataFrame:
    """Deriva ejercicios de la BD real (preguntas + respuestas_usuario)."""
    db = Path(db_path) if db_path else AI_DB_PATH
    rows: list[dict] = []
    if db.is_file():
        conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
        try:
            q = """
            SELECT p.id AS id_pregunta,
                   p.leccion_id AS id_leccion,
                   l.curso_id AS id_curso,
                   l.titulo AS tema,
                   l.resumen AS resumen,
                   COUNT(ru.id) AS intentos,
                   SUM(CASE WHEN ru.acertada = 1 THEN 1 ELSE 0 END) AS aciertos
            FROM preguntas p
            JOIN lecciones l ON l.id = p.leccion_id
            LEFT JOIN respuestas_usuario ru ON ru.pregunta_id = p.id
            GROUP BY p.id, p.leccion_id, l.curso_id, l.titulo, l.resumen
            ORDER BY p.id
            """
            for r in conn.execute(q):
                id_pregunta, id_leccion, id_curso, tema, _resumen, intentos, aciertos = r
                tasa = None
                if intentos and intentos > 0:
                    tasa = round(aciertos / intentos, 4)
                if tasa is not None:
                    dificultad = 1 if tasa >= 0.75 else (2 if tasa >= 0.5 else 3)
                else:
                    dificultad = 2
                rows.append(
                    {
                        "id_pregunta": int(id_pregunta),
                        "id_leccion": int(id_leccion),
                        "id_curso": int(id_curso),
                        "tema": tema,
                        "dificultad": dificultad,
                        "tasa_acierto": tasa,
                    }
                )
        finally:
            conn.close()

    if not rows:
        # Catálogo mínimo si la BD no está disponible
        for i in range(1, 9):
            rows.append(
                {
                    "id_pregunta": i,
                    "id_leccion": min(i, 11),
                    "id_curso": min(((i - 1) // 2) + 1, 5),
                    "tema": "catalogo",
                    "dificultad": 2,
                    "tasa_acierto": None,
                }
            )
    return pd.DataFrame(rows)


def _validate_partidos(df: pd.DataFrame) -> None:
    required = [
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
    ]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"dataset_partidos: faltan columnas {missing}")
    if df["id_partido"].duplicated().any():
        raise ValueError("dataset_partidos: id_partido duplicado")
    if not df["resultado"].isin(RESULTADOS).all():
        raise ValueError("dataset_partidos: resultado fuera de dominio")
    if not df["liga"].isin(LIGAS).all():
        raise ValueError("dataset_partidos: liga fuera de dominio")
    if not df["es_local_bin"].isin([0, 1, 0.0, 1.0]).all():
        raise ValueError("dataset_partidos: es_local_bin fuera de dominio")
    for col, (lo, hi) in FEATURE_RANGES.items():
        s = df[col]
        if s.isna().any():
            raise ValueError(f"dataset_partidos: NaN en {col}")
        if (s < lo).any() or (s > hi).any():
            raise ValueError(f"dataset_partidos: {col} fuera de rango [{lo},{hi}]")
    if len(df) < 100:
        raise ValueError("dataset_partidos: demasiados pocos registros")


def _validate_cuotas(df: pd.DataFrame) -> None:
    for c in ("cuota_local", "cuota_empate", "cuota_visitante"):
        if (df[c] < 1.01).any():
            raise ValueError(f"dataset_cuotas: {c} < 1.01")
    for c in (
        "prob_implicita_local",
        "prob_implicita_empate",
        "prob_implicita_visitante",
    ):
        s = df[c]
        if (s < 0).any() or (s > 1).any():
            raise ValueError(f"dataset_cuotas: {c} fuera de [0,1]")
    if df["id_partido"].duplicated().any():
        raise ValueError("dataset_cuotas: id_partido duplicado")


def _validate_ejercicios(df: pd.DataFrame) -> None:
    if df["id_pregunta"].duplicated().any():
        raise ValueError("dataset_ejercicios: id_pregunta duplicado")
    if "tasa_acierto" in df.columns:
        s = df["tasa_acierto"].dropna()
        if ((s < 0) | (s > 1)).any():
            raise ValueError("dataset_ejercicios: tasa_acierto fuera de [0,1]")


def write_diccionario() -> str:
    text = """# Diccionario de datos — Módulo de IA BetGO

> Datasets educativos. Los registros con `fuente = sintetico` NO representan
> estadísticas históricas reales. Uso exclusivamente didáctico (18+, sin dinero real).

## 1. `dataset_partidos.csv` — escenarios deportivos

| Variable | Tipo | Descripción | Dominio |
| --- | --- | --- | --- |
| id_partido | texto | Identificador técnico (no entra al modelo) | único |
| fecha | fecha | Fecha del partido (soporta split temporal) | ISO 8601 (YYYY-MM-DD) |
| liga | categórica nominal | Competición (one-hot en el modelo) | LaLiga, Premier League, Serie A, Bundesliga, NFL, NBA, NHL |
| es_local_bin | binaria | 1 si el equipo analizado juega como local | 0 / 1 |
| forma_puntos_5 | numérica | Puntos promedio obtenidos en los últimos 5 partidos | 0 – 12 |
| prom_goles_favor | numérica | Promedio de goles a favor por partido | 0 – 15 |
| prom_goles_contra | numérica | Promedio de goles en contra por partido | 0 – 15 |
| prom_tiros_puerta | numérica | Promedio de tiros a puerta por partido | 0 – 40 |
| prom_posesion_pct | numérica | Promedio de posesión (%) | 0 – 100 |
| dias_descanso | numérica | Días desde el partido anterior del equipo | 0 – 30 |
| racha_sin_ganar | ordinal | Partidos consecutivos sin ganar (codificación ordinal) | 0 – 20 |
| rating_elo | numérica | Rating de fuerza relativa del equipo | 800 – 2200 |
| resultado | objetivo (3 clases) | Resultado observado del partido | local / empate / visitante |
| fuente | etiqueta de procedencia | Origen del registro (transparencia) | sintetico / espn_cache |

## 2. `dataset_cuotas.csv` — mercado y probabilidades

| Variable | Tipo | Descripción | Dominio |
| --- | --- | --- | --- |
| id_partido | texto | Enlace con el dataset de partidos | único |
| cuota_local | numérica | Cuota decimal del resultado local | ≥ 1,01 |
| cuota_empate | numérica | Cuota decimal del empate | ≥ 1,01 |
| cuota_visitante | numérica | Cuota decimal del resultado visitante | ≥ 1,01 |
| prob_implicita_local | numérica | Probabilidad implícita = 1 / cuota_local | 0 – 1 |
| prob_implicita_empate | numérica | Probabilidad implícita = 1 / cuota_empate | 0 – 1 |
| prob_implicita_visitante | numérica | Probabilidad implícita = 1 / cuota_visitante | 0 – 1 |
| margen_mercado_pct | numérica | Exceso sobre el 100% de la suma de implícitas | 0 – 30 |
| prob_modelo_local | numérica | Probabilidad estimada por el modelo (se rellena tras entrenar) | 0 – 1 |
| prob_modelo_empate | numérica | Probabilidad estimada por el modelo | 0 – 1 |
| prob_modelo_visitante | numérica | Probabilidad estimada por el modelo | 0 – 1 |
| valor_esperado_bg | numérica | EV educativo con stake de referencia | numérica |

## 3. `dataset_ejercicios.csv` — ejercicios y errores

| Variable | Tipo | Descripción | Dominio |
| --- | --- | --- | --- |
| id_pregunta | entero | Enlace con la tabla preguntas de la base de datos | entero |
| id_leccion | entero | Lección asociada | entero |
| id_curso | entero | Curso / ruta de la lección | entero |
| tema | categórica | Tema (título de la lección) | texto |
| dificultad | ordinal | Fácil / media / difícil (según estadísticas de acierto) | 1 – 3 |
| tasa_acierto | numérica | Proporción de aciertos históricos en la plataforma (null si sin datos) | 0 – 1 |

## Notas

- Los identificadores (`id_partido`, `id_pregunta`) no se usan como predictores.
- Las reglas de validación deportivas se aplican en `ml/prepare.py`.
- La generación es determinista con semilla 42 (`ml/dataset.py`).
"""
    return text


def generate_all(out_dir: Path | None = None, n: int = N_PARTIDOS, seed: int = DATASET_SEED) -> dict[str, Path]:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    out = Path(out_dir) if out_dir else DATA_DIR
    out.mkdir(parents=True, exist_ok=True)
    partidos = generate_partidos(n=n, seed=seed)
    _validate_partidos(partidos)
    cuotas = generate_cuotas(partidos, seed=seed)
    _validate_cuotas(cuotas)
    ejercicios = generate_ejercicios()
    _validate_ejercicios(ejercicios)

    p_path = out / "dataset_partidos.csv"
    c_path = out / "dataset_cuotas.csv"
    e_path = out / "dataset_ejercicios.csv"
    d_path = out / "diccionario_datos.md"

    partidos.to_csv(p_path, index=False)
    cuotas.to_csv(c_path, index=False)
    ejercicios.to_csv(e_path, index=False)
    d_path.write_text(write_diccionario(), encoding="utf-8")

    # Relectura de control
    for path, n_rows in ((p_path, len(partidos)), (c_path, len(cuotas)), (e_path, len(ejercicios))):
        back = pd.read_csv(path)
        if len(back) != n_rows:
            raise RuntimeError(f"relectura fallida en {path.name}: {len(back)} != {n_rows}")

    return {
        "partidos": p_path,
        "cuotas": c_path,
        "ejercicios": e_path,
        "diccionario": d_path,
    }


def main() -> None:
    paths = generate_all()
    print("Datasets generados:")
    for k, v in paths.items():
        print(f"  {k}: {v}")
    partidos = pd.read_csv(paths["partidos"])
    print(f"  partidos: {len(partidos)} filas")
    print(f"  distribución resultado:\n{partidos['resultado'].value_counts().to_string()}")
    print(f"  por liga:\n{partidos['liga'].value_counts().to_string()}")


if __name__ == "__main__":
    main()
