# ==============================================================================
# ÍNDICE DE CONTENIDO — scripts/render_manuals_to_pdf.py
# Descripción: Conversión de manuales Markdown a documentos PDF institucionales con ReportLab.
# ------------------------------------------------------------------------------
# 1. Docstring descriptivo del módulo [L25-L29]
# 2. Importaciones y dependencias del módulo [L31-L52]
# 3. Constantes y configuración (ROOT_DIR .. COLOR_BORDER, 12 definiciones) [L54-L66]
# 4. Clase NumberedCanvas [L69-L105]
#    4.1. Método __init__ [L72-L74]
#    4.2. Método showPage [L76-L78]
#    4.3. Método save [L80-L86]
#    4.4. Método _draw_chrome [L88-L105]
# 5. Clase ManualTecnicoCanvas [L108-L109]
# 6. Clase ManualUsuarioCanvas [L112-L113]
# 7. Función build_styles [L116-L176]
# 8. Función format_inline [L179-L193]
# 9. Función make_cover [L196-L238]
# 10. Función parse_table [L241-L274]
# 11. Función md_to_flowables [L277-L408]
# 12. Función build_pdf [L411-L435]
# 13. Función main [L438-L454]
# 14. Bloque de ejecución principal (__main__) [L457-L458]
# ==============================================================================

"""
Renderiza docs/MANUAL_TECNICO_SISTEMA.md y docs/MANUAL_USUARIO_SISTEMA.md
a dos PDFs independientes y profesionales usando ReportLab, sin sobrescribir
los archivos Markdown fuente.
"""

import html
import re
from pathlib import Path
from typing import Any

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    HRFlowable,
    Image,
    KeepTogether,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT_DIR = Path(__file__).resolve().parent.parent
DOCS_DIR = ROOT_DIR / "docs"
LOGO_UNIPAMPLONA = ROOT_DIR / "static" / "img" / "unipamplona_logo.png"
LOGO_TELECOM = ROOT_DIR / "static" / "img" / "telecomunicaciones_logo.png"

COLOR_RED = colors.HexColor("#ad3333")
COLOR_NAVY = colors.HexColor("#003366")
COLOR_DARK = colors.HexColor("#0f172a")
COLOR_TEXT = colors.HexColor("#1e293b")
COLOR_MUTED = colors.HexColor("#64748b")
COLOR_LIGHT_BG = colors.HexColor("#f8fafc")
COLOR_CODE_BG = colors.HexColor("#f1f5f9")
COLOR_BORDER = colors.HexColor("#cbd5e1")


class NumberedCanvas(canvas.Canvas):
    doc_title = "NetDiagBench-L7"

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self._saved_page_states: list[dict[str, Any]] = []

    def showPage(self) -> None:
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self) -> None:
        total_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self._draw_chrome(total_pages)
            super().showPage()
        super().save()

    def _draw_chrome(self, total_pages: int) -> None:
        self.saveState()
        self.setFillColor(COLOR_MUTED)
        if self._pageNumber > 1:
            self.setFont("Helvetica-Bold", 8)
            self.drawString(42, 11 * inch - 34, self.doc_title.upper())
            self.drawRightString(8.5 * inch - 42, 11 * inch - 34, "UNIVERSIDAD DE PAMPLONA • E.E.S.T.")
            self.setStrokeColor(COLOR_BORDER)
            self.setLineWidth(0.6)
            self.line(42, 11 * inch - 40, 8.5 * inch - 42, 11 * inch - 40)

        self.setFont("Helvetica", 8)
        self.drawString(42, 28, "NetDiagBench-L7 • Diagnóstico Reproducible de Red L7 con SLMs Locales")
        self.drawRightString(8.5 * inch - 42, 28, f"Página {self._pageNumber} de {total_pages}")
        self.setStrokeColor(COLOR_BORDER)
        self.setLineWidth(0.6)
        self.line(42, 38, 8.5 * inch - 42, 38)
        self.restoreState()


class ManualTecnicoCanvas(NumberedCanvas):
    doc_title = "NetDiagBench-L7 • Manual Técnico del Sistema"


class ManualUsuarioCanvas(NumberedCanvas):
    doc_title = "NetDiagBench-L7 • Manual de Usuario y Guía Operativa"


def build_styles() -> dict[str, ParagraphStyle]:
    base = getSampleStyleSheet()
    return {
        "cover_tag": ParagraphStyle(
            "CoverTag", parent=base["Normal"], fontName="Helvetica-Bold",
            fontSize=10, textColor=COLOR_RED, spaceAfter=8,
        ),
        "cover_title": ParagraphStyle(
            "CoverTitle", parent=base["Title"], fontName="Helvetica-Bold",
            fontSize=24, leading=29, textColor=COLOR_NAVY, spaceAfter=12,
        ),
        "cover_sub": ParagraphStyle(
            "CoverSub", parent=base["Normal"], fontName="Helvetica",
            fontSize=12, leading=17, textColor=COLOR_TEXT, spaceAfter=18,
        ),
        "h1": ParagraphStyle(
            "H1", parent=base["Heading1"], fontName="Helvetica-Bold",
            fontSize=16, leading=20, textColor=COLOR_NAVY,
            spaceBefore=14, spaceAfter=6, keepWithNext=True,
        ),
        "h2": ParagraphStyle(
            "H2", parent=base["Heading2"], fontName="Helvetica-Bold",
            fontSize=13, leading=17, textColor=COLOR_RED,
            spaceBefore=12, spaceAfter=5, keepWithNext=True,
        ),
        "h3": ParagraphStyle(
            "H3", parent=base["Heading3"], fontName="Helvetica-Bold",
            fontSize=11, leading=15, textColor=COLOR_DARK,
            spaceBefore=9, spaceAfter=4, keepWithNext=True,
        ),
        "body": ParagraphStyle(
            "Body", parent=base["Normal"], fontName="Helvetica",
            fontSize=9.5, leading=13.5, textColor=COLOR_TEXT, spaceAfter=5,
        ),
        "bullet": ParagraphStyle(
            "Bullet", parent=base["Normal"], fontName="Helvetica",
            fontSize=9.5, leading=13.5, textColor=COLOR_TEXT,
            leftIndent=14, firstLineIndent=-8, spaceAfter=3,
        ),
        "quote": ParagraphStyle(
            "Quote", parent=base["Normal"], fontName="Helvetica-Oblique",
            fontSize=9, leading=13, textColor=COLOR_DARK,
            leftIndent=10, rightIndent=10, spaceAfter=6,
        ),
        "code": ParagraphStyle(
            "Code", parent=base["Code"], fontName="Courier",
            fontSize=8, leading=10.5, textColor=COLOR_DARK,
        ),
        "caption": ParagraphStyle(
            "Caption", parent=base["Normal"], fontName="Helvetica-Oblique",
            fontSize=8.5, leading=11, textColor=COLOR_MUTED, alignment=1, spaceAfter=10,
        ),
        "th": ParagraphStyle(
            "TH", parent=base["Normal"], fontName="Helvetica-Bold",
            fontSize=8, leading=10.5, textColor=colors.white,
        ),
        "td": ParagraphStyle(
            "TD", parent=base["Normal"], fontName="Helvetica",
            fontSize=8, leading=10.5, textColor=COLOR_TEXT,
        ),
    }


def format_inline(text: str) -> str:
    escaped = html.escape(text, quote=False)
    # Links [label](url) -> label
    escaped = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", escaped)
    # Inline code `...`
    escaped = re.sub(
        r"`([^`]+)`",
        r'<font name="Courier" size="8.5" color="#0f172a">\1</font>',
        escaped,
    )
    # Bold **...**
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", escaped)
    # Italic *...* (avoid breaking already-inserted tags)
    escaped = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<i>\1</i>", escaped)
    return escaped


def make_cover(title: str, subtitle: str, badge: str, styles: dict[str, ParagraphStyle]) -> list[Any]:
    elems: list[Any] = []
    logos: list[Any] = []
    if LOGO_UNIPAMPLONA.exists():
        logos.append(Image(str(LOGO_UNIPAMPLONA), width=1.15 * inch, height=1.15 * inch, kind="proportional"))
    else:
        logos.append(Paragraph("<b>Universidad de Pamplona</b>", styles["body"]))
    if LOGO_TELECOM.exists():
        logos.append(Image(str(LOGO_TELECOM), width=1.15 * inch, height=1.15 * inch, kind="proportional"))
    else:
        logos.append(Paragraph("<b>Ingeniería en Telecomunicaciones</b>", styles["body"]))

    logo_tbl = Table([logos], colWidths=[3.35 * inch, 3.35 * inch])
    logo_tbl.setStyle(TableStyle([
        ("ALIGN", (0, 0), (0, 0), "LEFT"),
        ("ALIGN", (1, 0), (1, 0), "RIGHT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    elems.append(logo_tbl)
    elems.append(Spacer(1, 0.55 * inch))
    elems.append(Paragraph(badge, styles["cover_tag"]))
    elems.append(Paragraph(html.escape(title), styles["cover_title"]))
    elems.append(Paragraph(html.escape(subtitle), styles["cover_sub"]))
    elems.append(HRFlowable(width="100%", thickness=2, color=COLOR_NAVY, spaceAfter=18))

    meta_rows = [
        [Paragraph("<b>Proyecto</b>", styles["td"]), Paragraph("Evaluación Comparativa de Modelos de Lenguaje Pequeños (SLMs) para el Diagnóstico de Fallas en Redes de Capa 7", styles["td"])],
        [Paragraph("<b>Plataforma</b>", styles["td"]), Paragraph("NetDiagBench-L7 (Arquitectura de 8 Capas, FastAPI, Ollama, LangGraph, SciPy)", styles["td"])],
        [Paragraph("<b>Autor</b>", styles["td"]), Paragraph("Juan León • Programa de Ingeniería en Telecomunicaciones", styles["td"])],
        [Paragraph("<b>Institución</b>", styles["td"]), Paragraph("Universidad de Pamplona • Facultad de Ingenierías y Arquitectura", styles["td"])],
        [Paragraph("<b>Versión</b>", styles["td"]), Paragraph("Documento Oficial Actualizado (v9 / Campaña 162 ejecuciones + Sesión Oficial 54 ítems)", styles["td"])],
    ]
    meta_tbl = Table(meta_rows, colWidths=[1.4 * inch, 5.3 * inch])
    meta_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), COLOR_LIGHT_BG),
        ("BOX", (0, 0), (-1, -1), 0.75, COLOR_BORDER),
        ("INNERGRID", (0, 0), (-1, -1), 0.4, COLOR_BORDER),
        ("PADDING", (0, 0), (-1, -1), 7),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    elems.append(meta_tbl)
    elems.append(PageBreak())
    return elems


def parse_table(lines: list[str], styles: dict[str, ParagraphStyle]) -> Table:
    rows_raw: list[list[str]] = []
    for idx, ln in enumerate(lines):
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        if idx == 1 and all(re.fullmatch(r":?-{2,}:?", c) for c in cells):
            continue
        rows_raw.append(cells)

    if not rows_raw:
        return Table([[""]])

    n_cols = max(len(r) for r in rows_raw)
    total_w = 6.7 * inch
    col_w = [total_w / n_cols] * n_cols

    table_data: list[list[Paragraph]] = []
    for r_idx, row in enumerate(rows_raw):
        padded = row + [""] * (n_cols - len(row))
        st = styles["th"] if r_idx == 0 else styles["td"]
        table_data.append([Paragraph(format_inline(cell), st) for cell in padded])

    tbl = Table(table_data, colWidths=col_w, repeatRows=1)
    style_cmds: list[Any] = [
        ("BACKGROUND", (0, 0), (-1, 0), COLOR_NAVY),
        ("BOX", (0, 0), (-1, -1), 0.6, COLOR_BORDER),
        ("INNERGRID", (0, 0), (-1, -1), 0.4, COLOR_BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 5),
    ]
    for r_idx in range(1, len(table_data)):
        if r_idx % 2 == 0:
            style_cmds.append(("BACKGROUND", (0, r_idx), (-1, r_idx), COLOR_LIGHT_BG))
    tbl.setStyle(TableStyle(style_cmds))
    return tbl


def md_to_flowables(md_text: str, base_dir: Path, styles: dict[str, ParagraphStyle]) -> list[Any]:
    elems: list[Any] = []
    lines = md_text.splitlines()
    i = 0
    first_h1_skipped = False

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # Code block ```
        if stripped.startswith("```"):
            code_lines: list[str] = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1
            code_str = "\n".join(code_lines)
            box = Table([[Preformatted(code_str, styles["code"])]], colWidths=[6.7 * inch])
            box.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), COLOR_CODE_BG),
                ("BOX", (0, 0), (-1, -1), 0.6, COLOR_BORDER),
                ("PADDING", (0, 0), (-1, -1), 7),
            ]))
            elems.append(Spacer(1, 4))
            elems.append(box)
            elems.append(Spacer(1, 6))
            continue

        # Horizontal rule
        if re.fullmatch(r"-{3,}|\*{3,}", stripped):
            elems.append(HRFlowable(width="100%", thickness=0.75, color=COLOR_BORDER, spaceBefore=6, spaceAfter=6))
            i += 1
            continue

        # Image ![alt](path)
        img_m = re.fullmatch(r"!\[([^\]]*)\]\(([^)]+)\)", stripped)
        if img_m:
            alt, rel_path = img_m.group(1), img_m.group(2)
            img_path = (base_dir / rel_path).resolve()
            if img_path.exists():
                img = Image(str(img_path), width=6.6 * inch, height=4.1 * inch, kind="proportional")
                cap = Paragraph(html.escape(alt), styles["caption"])
                elems.append(Spacer(1, 4))
                elems.append(KeepTogether([img, Spacer(1, 3), cap]))
            else:
                elems.append(Paragraph(f"<i>[Imagen no encontrada: {html.escape(rel_path)}]</i>", styles["caption"]))
            i += 1
            continue

        # Headings
        if stripped.startswith("# "):
            if not first_h1_skipped:
                first_h1_skipped = True
                i += 1
                continue
            elems.append(Paragraph(format_inline(stripped[2:].strip()), styles["h1"]))
            i += 1
            continue
        if stripped.startswith("## "):
            elems.append(Paragraph(format_inline(stripped[3:].strip()), styles["h2"]))
            i += 1
            continue
        if stripped.startswith("### ") or stripped.startswith("#### "):
            txt = stripped.lstrip("#").strip()
            elems.append(Paragraph(format_inline(txt), styles["h3"]))
            i += 1
            continue

        # Table | ... |
        if stripped.startswith("|") and i + 1 < len(lines) and "|" in lines[i + 1]:
            tbl_lines: list[str] = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                tbl_lines.append(lines[i])
                i += 1
            elems.append(Spacer(1, 3))
            elems.append(parse_table(tbl_lines, styles))
            elems.append(Spacer(1, 6))
            continue

        # Blockquote >
        if stripped.startswith("> "):
            q_lines: list[str] = []
            while i < len(lines) and lines[i].strip().startswith("> "):
                q_lines.append(lines[i].strip()[2:])
                i += 1
            q_para = Paragraph(format_inline(" ".join(q_lines)), styles["quote"])
            q_box = Table([[q_para]], colWidths=[6.7 * inch])
            q_box.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), COLOR_LIGHT_BG),
                ("LINEBEFORE", (0, 0), (0, -1), 3, COLOR_NAVY),
                ("PADDING", (0, 0), (-1, -1), 7),
            ]))
            elems.append(Spacer(1, 4))
            elems.append(q_box)
            elems.append(Spacer(1, 6))
            continue

        # Bullet or numbered list
        bul_m = re.match(r"^([-*]|\d+\.)\s+(.*)$", stripped)
        if bul_m:
            marker = "•" if bul_m.group(1) in ("-", "*") else bul_m.group(1)
            elems.append(Paragraph(f"<b>{html.escape(marker)}</b> {format_inline(bul_m.group(2))}", styles["bullet"]))
            i += 1
            continue

        # Regular paragraph (collect contiguous non-special lines)
        para_lines: list[str] = [stripped]
        i += 1
        while i < len(lines):
            nxt = lines[i].strip()
            if (
                not nxt
                or nxt.startswith("#")
                or nxt.startswith("```")
                or nxt.startswith("|")
                or nxt.startswith("> ")
                or re.fullmatch(r"-{3,}|\*{3,}", nxt)
                or re.fullmatch(r"!\[([^\]]*)\]\(([^)]+)\)", nxt)
                or re.match(r"^([-*]|\d+\.)\s+", nxt)
            ):
                break
            para_lines.append(nxt)
            i += 1
        elems.append(Paragraph(format_inline(" ".join(para_lines)), styles["body"]))

    return elems


def build_pdf(
    md_path: Path,
    pdf_path: Path,
    cover_title: str,
    cover_subtitle: str,
    badge: str,
    canvas_cls: type[NumberedCanvas],
) -> None:
    styles = build_styles()
    md_text = md_path.read_text(encoding="utf-8")
    story = make_cover(cover_title, cover_subtitle, badge, styles)
    story.extend(md_to_flowables(md_text, md_path.parent, styles))

    doc = SimpleDocTemplate(
        str(pdf_path),
        pagesize=letter,
        leftMargin=0.9 * inch,
        rightMargin=0.9 * inch,
        topMargin=0.8 * inch,
        bottomMargin=0.75 * inch,
        title=cover_title,
        author="Juan León",
    )
    doc.build(story, canvasmaker=canvas_cls)
    print(f"Generado: {pdf_path} ({pdf_path.stat().st_size:,} bytes)")


def main() -> None:
    build_pdf(
        md_path=DOCS_DIR / "MANUAL_TECNICO_SISTEMA.md",
        pdf_path=DOCS_DIR / "MANUAL_TECNICO_SISTEMA.pdf",
        cover_title="Manual Técnico del Sistema NetDiagBench-L7",
        cover_subtitle="Arquitectura de 8 Capas, Contratos de Datos, Protocolo de Evaluación Humana (Capa 8), Reproducibilidad y Resultados Consolidados",
        badge="ANEXO D-1 • DOCUMENTACIÓN TÉCNICA",
        canvas_cls=ManualTecnicoCanvas,
    )
    build_pdf(
        md_path=DOCS_DIR / "MANUAL_USUARIO_SISTEMA.md",
        pdf_path=DOCS_DIR / "MANUAL_USUARIO_SISTEMA.pdf",
        cover_title="Manual de Usuario y Guía Operativa NetDiagBench-L7",
        cover_subtitle="Operación de la Interfaz Web, Vistas Analíticas, Exportación de Reportes y Resultados Oficiales de la Campaña",
        badge="ANEXO D-2 • GUÍA OPERATIVA DE USUARIO",
        canvas_cls=ManualUsuarioCanvas,
    )


if __name__ == "__main__":
    main()
