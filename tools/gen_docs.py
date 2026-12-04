# -*- coding: utf-8 -*-
"""Generador reproducible de la documentacion formal del proyecto BetGO.

Uso (PowerShell):
    & $env:MIMO_PYTHON tools/gen_docs.py
o:
    python tools/gen_docs.py

Genera los 17 PDFs dentro de BETGO_DOCUMENTACION/ con la estructura de
carpetas definida en el plan de documentacion del proyecto.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from doc_engine import render_document  # noqa: E402
import content_01  # noqa: E402
import content_02  # noqa: E402
import content_03  # noqa: E402
import content_04  # noqa: E402
import content_05  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "BETGO_DOCUMENTACION")

# (carpeta, nombre de archivo, spec)
PLAN = [
    ("01_Analisis_y_Planeacion", "01_Requisitos.pdf", content_01.DOCS[0]),
    ("01_Analisis_y_Planeacion", "02_Analisis_del_Sistema.pdf", content_01.DOCS[1]),
    ("01_Analisis_y_Planeacion", "03_Historias_de_Usuario.pdf", content_01.DOCS[2]),
    ("02_Arquitectura_y_Diseno", "04_Arquitectura_del_Software.pdf", content_02.DOCS[0]),
    ("02_Arquitectura_y_Diseno", "05_Base_de_Datos.pdf", content_02.DOCS[1]),
    ("02_Arquitectura_y_Diseno", "06_Diseno_UI_UX.pdf", content_02.DOCS[2]),
    ("02_Arquitectura_y_Diseno", "07_Diagramas_UML.pdf", content_02.DOCS[3]),
    ("03_Desarrollo_e_Implementacion", "08_Implementacion_Tecnica.pdf", content_03.DOCS[0]),
    ("03_Desarrollo_e_Implementacion", "09_Seguridad.pdf", content_03.DOCS[1]),
    ("03_Desarrollo_e_Implementacion", "10_Plan_de_Pruebas.pdf", content_03.DOCS[2]),
    ("04_Manuales", "11_Manual_Tecnico.pdf", content_04.DOCS[0]),
    ("04_Manuales", "12_Manual_de_Usuario.pdf", content_04.DOCS[1]),
    ("05_Documentacion_Educativa", "13_Rutas_de_Aprendizaje.pdf", content_05.DOCS[0]),
    ("05_Documentacion_Educativa", "14_Gamificacion_y_Niveles.pdf", content_05.DOCS[1]),
    ("05_Documentacion_Educativa", "15_Simulacion_y_Probabilidades.pdf", content_05.DOCS[2]),
    ("05_Documentacion_Educativa", "16_Evaluacion_del_Aprendizaje.pdf", content_05.DOCS[3]),
    ("05_Documentacion_Educativa", "17_Fuentes_y_Referencias.pdf", content_05.DOCS[4]),
]


def main():
    generados = []
    for carpeta, nombre, spec in PLAN:
        destino_dir = os.path.join(OUT, carpeta)
        os.makedirs(destino_dir, exist_ok=True)
        ruta = os.path.join(destino_dir, nombre)
        render_document(spec, ruta)
        generados.append(ruta)
        print(f"[ok] {os.path.relpath(ruta, ROOT)}")

    # verificacion rapida con pypdf
    try:
        from pypdf import PdfReader
        print("\n--- Verificacion (pypdf) ---")
        min_pages = 5
        fallos = 0
        for ruta in generados:
            reader = PdfReader(ruta)
            n = len(reader.pages)
            nombre = os.path.basename(ruta)
            # 07 y 17 pueden ser 5+; el resto 6+
            limite = 5 if nombre.startswith(("07_", "17_")) else 6
            estado = "OK" if n >= limite and n >= 1 else "REVISAR"
            if estado != "OK":
                fallos += 1
            print(f"{estado:7s} {n:2d} pag  {os.path.relpath(ruta, ROOT)}")
        print(f"\nTotal: {len(generados)} PDFs generados. Fallos de paginas minimas: {fallos}")
    except ImportError:
        print("(pypdf no disponible; verificacion de paginas omitida)")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
