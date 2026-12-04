# -*- coding: utf-8 -*-
"""Motor de generacion de PDFs para la documentacion del proyecto BetGO.

Estilos, portada, encabezado/pie y renderizado de contenido estructurado
con reportlab platypus. El contenido declarativo vive en content_*.py.
"""
from datetime import date

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    KeepTogether,
    NextPageTemplate,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

# ---------------------------------------------------------------------------
# Identidad visual del proyecto (para acentos de documentacion)
# ---------------------------------------------------------------------------
BRAND_DARK = colors.HexColor("#0B120E")
BRAND_PANEL = colors.HexColor("#121A15")
BRAND_LIME = colors.HexColor("#7A9E2E")   # version legible sobre blanco
BRAND_MINT = colors.HexColor("#1F7A5C")
BRAND_HEAD = colors.HexColor("#14432F")
BRAND_LINE = colors.HexColor("#C9D8CE")
BRAND_LIGHT = colors.HexColor("#F2F7F2")
TEXT = colors.HexColor("#1F2A22")
MUTED = colors.HexColor("#5A6B5E")

HEADER_TEXT = "BetGO · Documentación del Proyecto"
PAGE_W, PAGE_H = A4
MARGIN_L = 2.4 * cm
MARGIN_R = 2.4 * cm
MARGIN_T = 2.6 * cm
MARGIN_B = 2.2 * cm


def build_styles():
    ss = getSampleStyleSheet()
    st = {}
    st["cover_kicker"] = ParagraphStyle(
        "cover_kicker", parent=ss["Normal"], fontName="Helvetica",
        fontSize=11, textColor=BRAND_MINT, alignment=TA_CENTER,
        spaceAfter=10, leading=14,
    )
    st["cover_title"] = ParagraphStyle(
        "cover_title", parent=ss["Normal"], fontName="Helvetica-Bold",
        fontSize=26, textColor=BRAND_HEAD, alignment=TA_CENTER,
        leading=32, spaceAfter=8,
    )
    st["cover_sub"] = ParagraphStyle(
        "cover_sub", parent=ss["Normal"], fontName="Helvetica",
        fontSize=13, textColor=BRAND_DARK, alignment=TA_CENTER,
        leading=18, spaceAfter=6,
    )
    st["cover_meta"] = ParagraphStyle(
        "cover_meta", parent=ss["Normal"], fontName="Helvetica",
        fontSize=10.5, textColor=MUTED, alignment=TA_CENTER,
        leading=15,
    )
    st["h1"] = ParagraphStyle(
        "h1", parent=ss["Heading1"], fontName="Helvetica-Bold",
        fontSize=15, textColor=BRAND_HEAD, leading=19,
        spaceBefore=16, spaceAfter=8,
    )
    st["h2"] = ParagraphStyle(
        "h2", parent=ss["Heading2"], fontName="Helvetica-Bold",
        fontSize=11.5, textColor=BRAND_MINT, leading=15,
        spaceBefore=11, spaceAfter=5,
    )
    st["h3"] = ParagraphStyle(
        "h3", parent=ss["Heading3"], fontName="Helvetica-BoldOblique",
        fontSize=10.5, textColor=BRAND_DARK, leading=14,
        spaceBefore=8, spaceAfter=4,
    )
    st["body"] = ParagraphStyle(
        "body", parent=ss["Normal"], fontName="Helvetica",
        fontSize=9.8, textColor=TEXT, leading=13.6,
        alignment=TA_JUSTIFY, spaceAfter=6,
    )
    st["bullet"] = ParagraphStyle(
        "bullet", parent=st["body"], leftIndent=14, bulletIndent=4,
        spaceAfter=3, alignment=TA_LEFT,
    )
    st["num"] = ParagraphStyle(
        "num", parent=st["body"], leftIndent=18, bulletIndent=4,
        spaceAfter=3, alignment=TA_LEFT,
    )
    st["table"] = ParagraphStyle(
        "table", parent=ss["Normal"], fontName="Helvetica",
        fontSize=8.2, textColor=TEXT, leading=10.6, alignment=TA_LEFT,
    )
    st["table_head"] = ParagraphStyle(
        "table_head", parent=st["table"], fontName="Helvetica-Bold",
        textColor=colors.white,
    )
    st["caption"] = ParagraphStyle(
        "caption", parent=ss["Normal"], fontName="Helvetica-Oblique",
        fontSize=8.5, textColor=MUTED, leading=11, spaceAfter=8,
    )
    st["mono"] = ParagraphStyle(
        "mono", parent=ss["Normal"], fontName="Courier",
        fontSize=8.4, textColor=colors.HexColor("#173A2A"),
        leading=11.2, leftIndent=8, spaceAfter=6,
    )
    st["toc"] = ParagraphStyle(
        "toc", parent=ss["Normal"], fontName="Helvetica",
        fontSize=10, textColor=TEXT, leading=15, spaceAfter=2,
    )
    st["note"] = ParagraphStyle(
        "note", parent=st["body"], fontName="Helvetica-Oblique",
        fontSize=9.2, textColor=BRAND_MINT, leftIndent=8, rightIndent=8,
        spaceBefore=4, spaceAfter=8,
    )
    return st


STYLES = build_styles()


# ---------------------------------------------------------------------------
# Encabezado y pie de pagina
# ---------------------------------------------------------------------------
def _header_footer(canvas, doc):
    canvas.saveState()
    # encabezado
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(MUTED)
    canvas.drawString(MARGIN_L, PAGE_H - 1.5 * cm, HEADER_TEXT)
    canvas.setStrokeColor(BRAND_LINE)
    canvas.setLineWidth(0.6)
    canvas.line(MARGIN_L, PAGE_H - 1.7 * cm, PAGE_W - MARGIN_R, PAGE_H - 1.7 * cm)
    # pie
    canvas.line(MARGIN_L, 1.5 * cm, PAGE_W - MARGIN_R, 1.5 * cm)
    canvas.setFont("Helvetica", 8)
    canvas.drawString(MARGIN_L, 1.05 * cm, "BetGO — Plataforma educativa gamificada")
    canvas.drawRightString(PAGE_W - MARGIN_R, 1.05 * cm, f"Página {doc.page}")
    canvas.restoreState()


def _cover_page(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(BRAND_HEAD)
    canvas.rect(0, PAGE_H - 1.2 * cm, PAGE_W, 1.2 * cm, stroke=0, fill=1)
    canvas.setFillColor(BRAND_LIME)
    canvas.rect(0, 0, PAGE_W, 0.9 * cm, stroke=0, fill=1)
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(MUTED)
    canvas.drawCentredString(PAGE_W / 2, 0.32 * cm, "Documento generado de forma reproducible · Proyecto universitario BetGO")
    canvas.restoreState()


class BetgoDocTemplate(BaseDocTemplate):
    def __init__(self, filename, **kw):
        BaseDocTemplate.__init__(self, filename, pagesize=A4,
                                 leftMargin=MARGIN_L, rightMargin=MARGIN_R,
                                 topMargin=MARGIN_T, bottomMargin=MARGIN_B,
                                 title=kw.pop("title", "BetGO"),
                                 author="Equipo BetGO", **kw)
        frame_cover = Frame(MARGIN_L, MARGIN_B, PAGE_W - MARGIN_L - MARGIN_R,
                            PAGE_H - MARGIN_T - MARGIN_B, id="cover")
        frame_body = Frame(MARGIN_L, MARGIN_B, PAGE_W - MARGIN_L - MARGIN_R,
                           PAGE_H - MARGIN_T - MARGIN_B - 0.4 * cm, id="body")
        self.addPageTemplates([
            PageTemplate(id="Cover", frames=[frame_cover], onPage=_cover_page),
            PageTemplate(id="Body", frames=[frame_body], onPage=_header_footer),
        ])


# ---------------------------------------------------------------------------
# Constructores de contenido
# ---------------------------------------------------------------------------
def P(text):
    return Paragraph(text, STYLES["body"])


def H1(text):
    return Paragraph(text, STYLES["h1"])


def H2(text):
    return Paragraph(text, STYLES["h2"])


def H3(text):
    return Paragraph(text, STYLES["h3"])


def BUL(items):
    return [Paragraph(t, STYLES["bullet"], bulletText="•") for t in items]


def NUM(items):
    return [Paragraph(t, STYLES["num"], bulletText=f"{i + 1}.") for i, t in enumerate(items)]


def PRE(text):
    lines = text.strip("\n").split("\n")
    return [Paragraph(l.replace(" ", "&nbsp;") if l.strip() else "&nbsp;", STYLES["mono"]) for l in lines]


def CAP(text):
    return Paragraph(text, STYLES["caption"])


def NOTE(text):
    return Paragraph(text, STYLES["note"])


def TBL(headers, rows, caption=None):
    """Tabla con cabecera de marca y filas alternas."""
    data = [[Paragraph(str(h), STYLES["table_head"]) for h in headers]]
    for r in rows:
        data.append([Paragraph(str(c), STYLES["table"]) for c in r])
    col_w = (PAGE_W - MARGIN_L - MARGIN_R) / max(len(headers), 1)
    widths = [col_w] * len(headers)
    # si pocas columnas, repartir proporcional al contenido textual
    if len(headers) == 2:
        widths = [0.34 * (PAGE_W - MARGIN_L - MARGIN_R), 0.66 * (PAGE_W - MARGIN_L - MARGIN_R)]
    elif len(headers) == 3:
        base = PAGE_W - MARGIN_L - MARGIN_R
        widths = [0.22 * base, 0.36 * base, 0.42 * base]
    elif len(headers) == 4:
        base = PAGE_W - MARGIN_L - MARGIN_R
        widths = [0.16 * base, 0.28 * base, 0.28 * base, 0.28 * base]
    elif len(headers) == 5:
        base = PAGE_W - MARGIN_L - MARGIN_R
        widths = [0.14 * base, 0.215 * base, 0.215 * base, 0.215 * base, 0.215 * base]
    t = Table(data, colWidths=widths, repeatRows=1, hAlign="LEFT")
    style_cmds = [
        ("BACKGROUND", (0, 0), (-1, 0), BRAND_HEAD),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8.2),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.4, BRAND_LINE),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]
    for i in range(1, len(data)):
        if i % 2 == 0:
            style_cmds.append(("BACKGROUND", (0, i), (-1, i), BRAND_LIGHT))
    t.setStyle(TableStyle(style_cmds))
    out = [t]
    if caption:
        out.append(CAP(caption))
    else:
        out.append(Spacer(1, 6))
    return out


def BOX(lines):
    """Caja simple con texto preformateado (diagramas ASCII)."""
    data = [[Paragraph(l.replace(" ", "&nbsp;") if l.strip() else "&nbsp;", STYLES["mono"])] for l in lines]
    t = Table(data, colWidths=[PAGE_W - MARGIN_L - MARGIN_R], hAlign="LEFT")
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), BRAND_LIGHT),
        ("BOX", (0, 0), (-1, -1), 0.8, BRAND_MINT),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
    ]))
    return [t, Spacer(1, 8)]


# ---------------------------------------------------------------------------
# Ensamblado del documento
# ---------------------------------------------------------------------------
def _flatten(flow):
    out = []
    for f in flow:
        if isinstance(f, list):
            out.extend(f)
        else:
            out.append(f)
    return out


def render_document(spec, out_path):
    """spec: dict con keys: title, section, subtitle, toc (lista de str),
    chapters: lista de (titulo, [flowables]).
    """
    today = date.today().strftime("%d de %B de %Y")
    doc = BetgoDocTemplate(out_path, title=spec["title"])
    story = []

    # ---- portada ----
    story.append(Spacer(1, 3.2 * cm))
    story.append(Paragraph("BETGO", STYLES["cover_kicker"]))
    story.append(Paragraph(spec["title"], STYLES["cover_title"]))
    story.append(Spacer(1, 0.3 * cm))
    story.append(Paragraph("BetGO — Documentación del Proyecto", STYLES["cover_sub"]))
    story.append(Paragraph(spec.get("subtitle", ""), STYLES["cover_sub"]))
    story.append(Spacer(1, 0.8 * cm))
    story.append(Paragraph(f"Sección: {spec['section']}", STYLES["cover_meta"]))
    story.append(Paragraph(f"Fecha de emisión: {today}", STYLES["cover_meta"]))
    story.append(Paragraph("Plataforma educativa gamificada de probabilidad, estadística y análisis deportivo", STYLES["cover_meta"]))
    story.append(Paragraph("Proyecto universitario · Uso educativo · Sin dinero real · Audiencia 18+", STYLES["cover_meta"]))
    story.append(NextPageTemplate("Body"))
    story.append(PageBreak())

    # ---- indice ----
    story.append(H1("Índice"))
    for entry in spec["toc"]:
        story.append(Paragraph(entry, STYLES["toc"]))
    story.append(PageBreak())

    # ---- capitulos ----
    for title, flow in spec["chapters"]:
        story.append(H1(title))
        story.extend(_flatten(flow))

    doc.build(story)
    return out_path
