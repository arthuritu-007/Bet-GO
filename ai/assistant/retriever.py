"""Retriever educativo sobre el contenido REAL de BetGO (BD SQLite en solo lectura).

Scoring BM25-lite / overlap de términos sobre lecciones, cursos y preguntas.
"""

from __future__ import annotations

import math
import re
import sqlite3
from collections import Counter
from pathlib import Path

import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from config import AI_DB_PATH, KNOWLEDGE_PATH  # noqa: E402

_TOKEN_RE = re.compile(r"[a-záéíóúüñ0-9]+", re.IGNORECASE)
STOPWORDS = {
    "de",
    "la",
    "el",
    "los",
    "las",
    "un",
    "una",
    "unos",
    "unas",
    "y",
    "o",
    "u",
    "que",
    "qué",
    "como",
    "cómo",
    "en",
    "con",
    "para",
    "por",
    "del",
    "al",
    "se",
    "su",
    "sus",
    "es",
    "son",
    "ser",
    "lo",
    "le",
    "les",
    "mi",
    "tu",
    "yo",
    "me",
    "te",
    "no",
    "si",
    "sí",
    "más",
    "mas",
    "muy",
    "hay",
    "este",
    "esta",
    "esto",
    "aquel",
    "cuando",
    "cuando",
    "donde",
    "dónde",
    "porque",
    "pero",
    "sin",
    "sobre",
    "entre",
    "desde",
    "hasta",
    "todo",
    "todos",
    "cual",
    "cuál",
    "cuales",
    "cuáles",
    "the",
    "and",
    "for",
}


def tokenize(text: str) -> list[str]:
    if not text:
        return []
    return [t.lower() for t in _TOKEN_RE.findall(text) if t.lower() not in STOPWORDS and len(t) > 1]


class Retriever:
    def __init__(self, db_path: Path | None = None):
        self.db_path = Path(db_path) if db_path else Path(AI_DB_PATH)
        self._docs: list[dict] = []
        self._df: list[float] = []
        self._avgdl: float = 1.0
        self._loaded = False

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(f"file:{self.db_path}?mode=ro", uri=True)

    def load(self) -> None:
        docs: list[dict] = []
        if self.db_path.is_file():
            conn = self._connect()
            try:
                conn.row_factory = sqlite3.Row
                rows = conn.execute(
                    """
                    SELECT l.id AS id,
                           l.titulo AS titulo,
                           l.resumen AS resumen,
                           l.contenido AS contenido,
                           c.titulo AS curso_titulo,
                           c.id AS curso_id,
                           c.descripcion AS curso_desc
                    FROM lecciones l
                    JOIN cursos c ON c.id = l.curso_id
                    """
                ).fetchall()
                for r in rows:
                    docs.append(
                        {
                            "tipo": "leccion",
                            "id": int(r["id"]),
                            "titulo": r["titulo"] or "",
                            "texto": " ".join(
                                x
                                for x in (
                                    r["titulo"],
                                    r["resumen"] or "",
                                    r["contenido"] or "",
                                    r["curso_titulo"] or "",
                                    r["curso_desc"] or "",
                                )
                                if x
                            ),
                        }
                    )
                rows_c = conn.execute(
                    "SELECT id, titulo, descripcion FROM cursos ORDER BY orden"
                ).fetchall()
                for r in rows_c:
                    docs.append(
                        {
                            "tipo": "curso",
                            "id": int(r["id"]),
                            "titulo": r["titulo"] or "",
                            "texto": f"{r['titulo'] or ''} {r['descripcion'] or ''}",
                        }
                    )
                # Preguntas frecuentes / enunciados como apoyo
                rows_p = conn.execute(
                    """
                    SELECT p.id AS id, p.enunciado AS enunciado,
                           l.titulo AS leccion_titulo, l.id AS leccion_id
                    FROM preguntas p
                    JOIN lecciones l ON l.id = p.leccion_id
                    """
                ).fetchall()
                for r in rows_p:
                    docs.append(
                        {
                            "tipo": "pregunta",
                            "id": int(r["id"]),
                            "titulo": r["leccion_titulo"] or "",
                            "texto": f"{r['enunciado'] or ''} (lección: {r['leccion_titulo'] or ''})",
                            "leccion_id": int(r["leccion_id"]),
                        }
                    )
            finally:
                conn.close()

        # knowledge.md como apoyo al retriever
        if KNOWLEDGE_PATH.is_file():
            text = KNOWLEDGE_PATH.read_text(encoding="utf-8")
            # Divide por secciones ##
            sections = re.split(r"\n##\s+", text)
            for i, sec in enumerate(sections):
                if not sec.strip():
                    continue
                title = sec.strip().splitlines()[0].strip("# ").strip()
                docs.append(
                    {
                        "tipo": "knowledge",
                        "id": i,
                        "titulo": title or "Apuntes de apoyo",
                        "texto": sec.strip(),
                    }
                )

        self._docs = docs
        # Estadísticas BM25-lite
        tokenized = [tokenize(d["texto"]) for d in docs]
        self._df = []
        counter_docs: Counter[str] = Counter()
        for toks in tokenized:
            for t in set(toks):
                counter_docs[t] += 1
        self._df = [counter_docs.get(t, 0) for t in range(1)]  # placeholder
        self._doc_tokens = tokenized
        self._avgdl = (
            sum(len(t) for t in tokenized) / max(1, len(tokenized)) if tokenized else 1.0
        )
        self._term_df = counter_docs
        self._loaded = True

    def ensure_loaded(self) -> None:
        if not self._loaded:
            self.load()

    def score(self, query: str, top_k: int = 5) -> list[dict]:
        self.ensure_loaded()
        q_tokens = tokenize(query)
        if not q_tokens or not self._docs:
            return []
        n = len(self._docs)
        k1, b = 1.5, 0.75
        scores = []
        for i, toks in enumerate(self._doc_tokens):
            tf = Counter(toks)
            s = 0.0
            for term in q_tokens:
                if term not in tf:
                    continue
                df = self._term_df.get(term, 0) or 1
                idf = math.log(1 + (n - df + 0.5) / (df + 0.5))
                denom = tf[term] + k1 * (1 - b + b * (len(toks) / self._avgdl or 1))
                s += idf * (tf[term] * (k1 + 1)) / denom
            # bonus por solapamiento literal de bigramas del título
            title_tokens = set(tokenize(self._docs[i]["titulo"]))
            overlap = len(set(q_tokens) & title_tokens)
            s += 0.35 * overlap
            if s > 0:
                scores.append((s, i))
        scores.sort(key=lambda x: -x[0])
        out = []
        seen = set()
        for s, i in scores:
            d = self._docs[i]
            key = (d["tipo"], d["id"])
            if key in seen:
                continue
            seen.add(key)
            out.append(
                {
                    "tipo": d["tipo"],
                    "id": d["id"],
                    "titulo": d["titulo"],
                    "texto": d["texto"],
                    "score": round(float(s), 4),
                }
            )
            if len(out) >= top_k:
                break
        return out

    def get_lesson_by_id(self, lesson_id: int) -> dict | None:
        self.ensure_loaded()
        for d in self._docs:
            if d["tipo"] == "leccion" and d["id"] == lesson_id:
                return d
        return None


def search_content(query: str, top_k: int = 5, db_path: Path | None = None) -> list[dict]:
    r = Retriever(db_path=db_path)
    return r.score(query, top_k=top_k)


def fragments_as_context(fragments: list[dict]) -> str:
    if not fragments:
        return ""
    parts = []
    for f in fragments:
        parts.append(f"[{f.get('tipo','?')}] {f.get('titulo','')} (id={f.get('id')})\n{(f.get('texto') or '')[:800]}")
    return "\n\n".join(parts)


def sources_from_fragments(fragments: list[dict]) -> list[dict]:
    """Fuentes solo de tipo leccion|curso (como contrato de API)."""
    out = []
    seen = set()
    for f in fragments:
        tipo = f.get("tipo")
        if tipo not in ("leccion", "curso"):
            continue
        key = (tipo, f.get("id"))
        if key in seen:
            continue
        seen.add(key)
        out.append({"tipo": tipo, "id": int(f["id"]), "titulo": f.get("titulo") or ""})
    return out
