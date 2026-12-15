# -*- coding: utf-8 -*-
"""Generador de la documentación del módulo de IA de BetGO.

Uso (PowerShell):
    & $env:MIMO_PYTHON tools/gen_ia_docs.py
o:
    python tools/gen_ia_docs.py

Genera el PDF de propuesta de implementación en
BETGO_DOCUMENTACION/06_Modulo_IA/.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from doc_engine import render_document  # noqa: E402
import content_ia  # noqa: E402
import content_ia_impl  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "BETGO_DOCUMENTACION", "06_Modulo_IA")

PLAN = [
    ("18_Propuesta_Implementacion_Modulo_IA.pdf", content_ia.DOC),
    ("19_Implementacion_Modulo_IA.pdf", content_ia_impl.DOC),
]


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, spec in PLAN:
        path = os.path.join(OUT, name)
        render_document(spec, path)
        print("[ok]", os.path.relpath(path, ROOT))


if __name__ == '__main__':
    main()
