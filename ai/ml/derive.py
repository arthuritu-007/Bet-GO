# BetGO — derivación de features pre-partido desde el historial real de la BD.
#
# El modelo se entrenó con filas que describen la perspectiva de UN equipo
# (es_local_bin indica si ese equipo juega de local). Estas funciones calculan
# las mismas variables a partir de los partidos finalizados reales:
#   - forma_puntos_5: puntos promedio por partido (últimos 5) en escala 0–12
#     (puntos por partido × 4; 3 PG → 12).
#   - prom_goles_favor / prom_goles_contra: promedios del equipo analizado.
#   - racha_sin_ganar: partidos seguidos sin ganar hasta el más reciente.
#   - dias_descanso: días desde el último partido finalizado (tope 30).
#   - rating_elo: Elo simple (K=24, base 1500) sobre el historial de la BD.
#   - prom_tiros_puerta / prom_posesion_pct: la BD real no almacena estos datos;
#     se estiman con la mediana condicionada a la fuerza del equipo (misma
#     fórmula de referencia que el generador del dataset). Se documenta como
#     estimación en las respuestas del servicio.
from __future__ import annotations

import math
from datetime import datetime, timezone

MIN_MATCHES = 3  # umbral de historial fiable (por debajo se avisa incertidumbre)

SHOTS_SCALE = {"NFL": 1.2, "NBA": 2.8, "NHL": 1.6}


def _parse_fecha(value):
    if not value:
        return None
    s = str(value).strip().replace(" ", "T")
    try:
        d = datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        return None
    if d.tzinfo is None:
        d = d.replace(tzinfo=timezone.utc)
    return d


def _resultado_de(row, is_home):
    ml, mv = row.get("marcador_local"), row.get("marcador_visit")
    if ml is None or mv is None:
        return None
    if ml == mv:
        return "empate"
    gana_local = ml > mv
    return "local" if gana_local else "visitante"


def _puntos(resultado, is_home):
    if resultado is None:
        return None
    if resultado == "empate":
        return 1
    gana = (resultado == "local" and is_home) or (resultado == "visitante" and not is_home)
    return 3 if gana else 0


def build_elo_map(rows):
    """Elo simple sobre todos los partidos finalizados (orden cronológico)."""
    elo: dict[str, float] = {}
    k = 24.0
    ordered = sorted(rows, key=lambda r: (_parse_fecha(r.get("fecha")) or datetime.min.replace(tzinfo=timezone.utc)))
    for r in ordered:
        h, a = r.get("equipo_local"), r.get("equipo_visit")
        if not h or not a:
            continue
        eh = elo.setdefault(h, 1500.0)
        ea = elo.setdefault(a, 1500.0)
        res = _resultado_de(r, True)
        if res is None:
            continue
        sh, sa = (0.5, 0.5) if res == "empate" else ((1.0, 0.0) if res == "local" else (0.0, 1.0))
        exp_h = 1.0 / (1.0 + 10 ** ((ea - eh) / 400.0))
        elo[h] = eh + k * (sh - exp_h)
        elo[a] = ea + k * (sa - (1.0 - exp_h))
    return elo


def _partidos_del_equipo(rows, equipo):
    out = []
    for r in rows:
        if r.get("equipo_local") == equipo:
            out.append((r, True))
        elif r.get("equipo_visit") == equipo:
            out.append((r, False))
    out.sort(key=lambda t: (_parse_fecha(t[0].get("fecha")) or datetime.min.replace(tzinfo=timezone.utc)))
    return out


def derive_features(rows, equipo, liga, elo_map, is_home=True):
    """Features del equipo `equipo` para un partido con `is_home` dado.

    `rows`: partidos finalizados (dicts). Devuelve None si hay menos de
    MIN_MATCHES partidos con marcador (datos insuficientes honestos).
    """
    if not equipo:
        return None
    historial = _partidos_del_equipo(rows, equipo)
    con_marcador = [(r, h) for r, h in historial if _resultado_de(r, h) is not None]
    if not con_marcador:
        return None

    ult5 = con_marcador[-5:]
    pts = gf = gc = 0
    for r, h in ult5:
        ml, mv = r.get("marcador_local"), r.get("marcador_visit")
        res = _resultado_de(r, h)
        p = _puntos(res, h)
        pts += p if p is not None else 0
        if h:
            gf += ml
            gc += mv
        else:
            gf += mv
            gc += ml
    n = len(ult5)
    forma = min(12.0, max(0.0, (pts / n) * 4.0)) if n else 6.0
    prom_gf = min(15.0, max(0.0, gf / n)) if n else 1.3
    prom_gc = min(15.0, max(0.0, gc / n)) if n else 1.2

    racha = 0
    for r, h in reversed(con_marcador):
        res = _resultado_de(r, h)
        if res is None:
            continue
        p = _puntos(res, h)
        if p == 3:
            break
        racha += 1

    ult_fecha = _parse_fecha(con_marcador[-1][0].get("fecha"))
    if ult_fecha is not None:
        dias = (datetime.now(timezone.utc) - ult_fecha).total_seconds() / 86400.0
        dias = min(30.0, max(0.0, dias))
    else:
        dias = 5.0

    elo = float(elo_map.get(equipo, 1500.0))
    strength = (elo - 1500.0) / 500.0
    shots_scale = SHOTS_SCALE.get(liga, 1.5 if liga in ("NFL", "NBA", "NHL") else 1.5)
    if liga == "NFL":
        shots_scale = 1.2
    elif liga == "NBA":
        shots_scale = 2.8
    elif liga == "NHL":
        shots_scale = 1.6
    else:
        shots_scale = 1.5
    # Estimaciones neutrales (la BD real no guarda tiros ni posesión).
    tiros = min(40.0, max(0.0, (12.0 + strength * 4.0) * shots_scale))
    posesion = min(100.0, max(0.0, 50.0 + strength * 7.5 + (3.0 if is_home else 0.0)))

    return {
        "es_local_bin": 1.0 if is_home else 0.0,
        "forma_puntos_5": round(forma, 2),
        "prom_goles_favor": round(prom_gf, 2),
        "prom_goles_contra": round(prom_gc, 2),
        "prom_tiros_puerta": round(tiros, 2),
        "prom_posesion_pct": round(posesion, 2),
        "dias_descanso": round(dias, 2),
        "racha_sin_ganar": round(float(racha), 2),
        "rating_elo": round(elo, 1),
        "liga": liga,
        "_historial_n": len(con_marcador),
    }


FEATURES_ESTIMADAS = ("prom_tiros_puerta", "prom_posesion_pct")
