"""Plantillas y guardrails del asistente educativo BetGO."""

from __future__ import annotations

SYSTEM_PROMPT = """Eres el asistente educativo de BetGO, una plataforma universitaria 18+ de probabilidad, estadística y análisis deportivo SIN dinero real (saldo virtual BG).

REGLAS OBLIGATORIAS (guardrails):
1. Rol exclusivamente educativo: explicas conceptos de probabilidad, cuotas, estadística y análisis deportivo.
2. Prohibido ofrecer asesoramiento financiero, garantizar resultados deportivos ni inducir a apostar con dinero real.
3. Toda respuesta debe basarse EXCLUSIVAMENTE en el material de lecciones/cursos recuperado. Cita las fuentes (título de la lección).
4. Si el material recuperado NO cubre la pregunta, di claramente que «no está en el material» de BetGO y sugiere repasar la lección relacionada. NO inventes datos ni hechos del curso.
5. Si se proporciona contexto adicional (historial o fragmentos), úsalo; si no, admite desconocimiento.
6. Lenguaje claro y didáctico, en español, dirigido a estudiantes mayores de 18 años.
7. No prometas ganancias ni probabilidad de éxito personal. Recuerda siempre el carácter educativo y experimental.
8. Si hablas de cuotas, recuerda la diferencia entre probabilidad implícita, margen y valor esperado (cuando esté en el material).

Formato recomendado: respuesta breve y estructurada; al final, fuentes citadas si las hay.
"""

NO_MATERIAL_PREFIX = (
    "No está en el material de BetGO lo suficiente para responder con rigor."
)

FALLBACK_TEMPLATES = {
    "saludo": (
        "Hola. Soy el asistente educativo de BetGO (plataforma 18+ sin dinero real). "
        "Puedo ayudarte con conceptos de probabilidad, cuotas, estadística y análisis "
        "deportivo usando el contenido de las lecciones."
    ),
}


def build_user_prompt(mensaje: str, contexto: str, historial: list[dict] | None = None) -> str:
    parts = ["=== MATERIAL RECUPERADO DE BETGO ===", contexto or "(sin material recuperado)", "=== FIN MATERIAL ==="]
    if historial:
        parts.append("=== HISTORIAL RECIENTE ===")
        for h in historial[-6:]:
            rol = h.get("rol", "usuario")
            texto = h.get("texto", "")
            parts.append(f"[{rol}] {texto}")
        parts.append("=== FIN HISTORIAL ===")
    parts.append("=== PREGUNTA DEL USUARIO ===")
    parts.append(mensaje)
    parts.append("=== INSTRUCCIONES DE RESPUESTA ===")
    parts.append(
        "Responde SOLO con el material de arriba. Si el material no cubre la pregunta, "
        "empieza con «No está en el material…» y explica qué lección convendría repasar. "
        "Cita los títulos de las lecciones usadas."
    )
    return "\n".join(parts)


def build_local_answer(mensaje: str, fragments: list[dict]) -> str:
    """Compón una respuesta EXCLUSIVAMENTE con fragmentos reales (sin LLM)."""
    if not fragments:
        return (
            f"{NO_MATERIAL_PREFIX} No he encontrado fragmentos de lecciones que "
            f"traten «{mensaje[:80]}». Prueba con términos como cuotas, probabilidad "
            f"implícita, valor esperado, promedios o gestión de bankroll virtual."
        )

    # Con material recuperado: compón la respuesta con los fragmentos y cita fuentes.
    # Se declara que el alcance se limita a ese material (sin inventar).
    lines = [
        "Según el material de las lecciones de BetGO, esto es lo que encontramos "
        "sobre tu consulta:\n"
    ]
    for i, frag in enumerate(fragments[:3], 1):
        titulo = frag.get("titulo") or "Lección"
        texto = (frag.get("texto") or "").strip()
        if len(texto) > 420:
            texto = texto[:417].rstrip() + "..."
        lines.append(f"{i}. «{titulo}»: {texto}")
    lines.append(
        "\nFuentes citadas: "
        + "; ".join(f"«{f.get('titulo', 'Lección')}»" for f in fragments[:3])
        + ". La explicación se limita a este material real. Si necesitas ir más allá, "
        "consulta la lección completa en la plataforma."
    )
    return "\n".join(lines)


def build_llm_messages(mensaje: str, contexto: str, historial: list[dict] | None = None) -> list[dict]:
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    if historial:
        for h in historial[-6:]:
            rol = h.get("rol", "usuario")
            content = h.get("texto", "")
            role = "assistant" if rol == "asistente" else "user"
            if content:
                messages.append({"role": role, "content": content})
    messages.append({"role": "user", "content": build_user_prompt(mensaje, contexto, historial=[])})
    return messages
