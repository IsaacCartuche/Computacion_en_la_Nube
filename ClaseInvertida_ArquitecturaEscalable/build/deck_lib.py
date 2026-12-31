"""
deck_lib.py — helpers de composición para la presentación
"Arquitecturas Escalables en la Nube: ALB y Auto Scaling".

Todo se dibuja con formas nativas de python-pptx (editables en PowerPoint/
LibreOffice): no hay imágenes rasterizadas. Sistema de diseño 16:9 con
paleta inspired en AWS + jerarquía tipográfica consistente.
"""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.oxml.ns import qn

# --------------------------------------------------------------------------
# Paleta y tipografía
# --------------------------------------------------------------------------
INK      = RGBColor(0x0B, 0x1B, 0x33)   # títulos / fondo de secciones
BODY     = RGBColor(0x33, 0x41, 0x55)   # texto corrido
MUTED    = RGBColor(0x64, 0x74, 0x8B)   # texto secundario
ACCENT   = RGBColor(0xF9, 0x73, 0x16)   # naranja (acento principal)
ACCENT_D = RGBColor(0xC2, 0x4A, 0x08)   # naranja oscuro
BLUE     = RGBColor(0x25, 0x63, 0xEB)   # azul (elastic load balancing)
BLUE_D   = RGBColor(0x1E, 0x3A, 0x8A)
TEAL     = RGBColor(0x0D, 0x94, 0x88)   # verde azulado (auto scaling)
TEAL_D   = RGBColor(0x0A, 0x5F, 0x58)
VIOLET   = RGBColor(0x7C, 0x3A, 0xED)
RED      = RGBColor(0xDC, 0x26, 0x26)
GOLD     = RGBColor(0xD9, 0x77, 0x06)
WHITE    = RGBColor(0xFF, 0xFF, 0xFF)
PANEL    = RGBColor(0xF1, 0xF5, 0xF9)   # panel gris azulado
PANEL2   = RGBColor(0xE8, 0xEE, 0xF6)
LINE     = RGBColor(0xCB, 0xD5, 0xE1)
CODE_BG  = RGBColor(0x0F, 0x1B, 0x2D)
CODE_TX  = RGBColor(0xE2, 0xE8, 0xF0)

FONT   = "Arial"
MONO   = "Courier New"

SW = 13.333   # ancho slide (in)
SH = 7.5      # alto slide (in)
ML = 0.72     # margen izquierdo
MR = 0.72     # margen derecho
CW = SW - ML - MR   # ancho útil


# --------------------------------------------------------------------------
# Utilidades XML internas
# --------------------------------------------------------------------------
_PPR_ORDER = [
    "a:lnSpc", "a:spcBef", "a:spcAft", "a:buClrTx", "a:buClr", "a:buSzTx",
    "a:buSzPct", "a:buSzPts", "a:buFontTx", "a:buFont", "a:buNone",
    "a:buChar", "a:buAutoNum", "a:tabLst", "a:defRPr", "a:extLst",
]


def _pPr_insert(pPr, element, tag):
    """Inserta un hijo en pPr respetando el orden del esquema OOXML."""
    idx = _PPR_ORDER.index(tag)
    for child in list(pPr):
        ctag = child.tag.split("}")[-1]
        if ("a:" + ctag) in _PPR_ORDER and _PPR_ORDER.index("a:" + ctag) > idx:
            child.addprevious(element)
            return
    pPr.append(element)


def _set_bullet(p, char="•", indent_in=0.24, font=FONT, color=None):
    """Viñeta real con sangría francesa sobre un párrafo ya existente."""
    pPr = p._p.get_or_add_pPr()
    marL = str(int(indent_in * 914400))
    pPr.set("marL", marL)
    pPr.set("indent", "-" + marL)
    for tag in ("a:buNone", "a:buChar", "a:buAutoNum", "a:buFont", "a:buClr"):
        for e in pPr.findall(qn(tag)):
            pPr.remove(e)
    if color is not None:
        buClr = pPr.makeelement(qn("a:buClr"), {})
        srgb = pPr.makeelement(qn("a:srgbClr"), {"val": str(color)})
        buClr.append(srgb)
        _pPr_insert(pPr, buClr, "a:buClr")
    buFont = pPr.makeelement(qn("a:buFont"), {"typeface": font})
    _pPr_insert(pPr, buFont, "a:buFont")
    buChar = pPr.makeelement(qn("a:buChar"), {"char": char})
    _pPr_insert(pPr, buChar, "a:buChar")


def _no_bullet(p):
    pPr = p._p.get_or_add_pPr()
    for tag in ("a:buNone", "a:buChar", "a:buAutoNum"):
        for e in pPr.findall(qn(tag)):
            pPr.remove(e)
    bu = pPr.makeelement(qn("a:buNone"), {})
    _pPr_insert(pPr, bu, "a:buNone")


def _arrow_end(conn, head=False, size="med"):
    ln = conn.line._get_or_add_ln()
    tag = "a:headEnd" if head else "a:tailEnd"
    el = ln.makeelement(qn(tag), {"type": "triangle", "w": size, "len": size})
    ln.append(el)


# --------------------------------------------------------------------------
# Deck
# --------------------------------------------------------------------------
class Deck:
    def __init__(self):
        self.prs = Presentation()
        self.prs.slide_width = Inches(SW)
        self.prs.slide_height = Inches(SH)
        self.blank = self.prs.slide_layouts[6]
        self.n = 0
        self.section = ""

    # -- lifecycle ---------------------------------------------------------
    def new_slide(self, bg=WHITE, numbered=True):
        s = self.prs.slides.add_slide(self.blank)
        bgfill = s.background.fill
        bgfill.solid()
        bgfill.fore_color.rgb = bg
        if numbered:
            self.n += 1
        return s

    def notes(self, slide, text):
        slide.notes_slide.notes_text_frame.text = text

    def save(self, path):
        self.prs.save(path)

    # -- primitivas --------------------------------------------------------
    def rect(self, slide, x, y, w, h, fill=None, line=None, lw=1.0,
             shape=MSO_SHAPE.RECTANGLE, adj=None, dash=None):
        sh = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
        sh.shadow.inherit = False
        if fill is None:
            sh.fill.background()
        else:
            sh.fill.solid()
            sh.fill.fore_color.rgb = fill
        if line is None:
            sh.line.fill.background()
        else:
            sh.line.color.rgb = line
            sh.line.width = Pt(lw)
            if dash:
                sh.line.dash_style = dash
        if adj is not None:
            try:
                sh.adjustments[0] = adj
            except (IndexError, ValueError):
                pass
        tf = sh.text_frame
        tf.word_wrap = True
        tf.margin_left = Inches(0.12)
        tf.margin_right = Inches(0.12)
        tf.margin_top = Inches(0.06)
        tf.margin_bottom = Inches(0.06)
        return sh

    def text(self, slide, x, y, w, h, content, size=16, color=BODY, bold=False,
             align=PP_ALIGN.LEFT, font=FONT, anchor=MSO_ANCHOR.TOP,
             line_spacing=1.15, space_after=4, italic=False, caps=False):
        """content: str | list[str] | list[list[(txt, dict)]] (párrafos con runs)."""
        tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = 0
        tf.margin_right = 0
        tf.margin_top = 0
        tf.margin_bottom = 0
        tf.vertical_anchor = anchor
        if isinstance(content, str):
            content = [content]
        for i, para in enumerate(content):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.alignment = align
            p.line_spacing = line_spacing
            p.space_after = Pt(space_after)
            _no_bullet(p)
            runs = [(para, {})] if isinstance(para, str) else para
            for txt, st in runs:
                r = p.add_run()
                r.text = txt.upper() if st.get("caps", caps) else txt
                f = r.font
                f.name = st.get("font", font)
                f.size = Pt(st.get("size", size))
                f.bold = st.get("bold", bold)
                f.italic = st.get("italic", italic)
                f.color.rgb = st.get("color", color)
        return tb

    def bullets(self, slide, x, y, w, h, items, size=15, color=BODY,
                bullet_color=None, space_after=7, line_spacing=1.12,
                bullet="•", font=FONT):
        """items: list[str | (str, level) | (str, level, dict)]"""
        tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = 0
        tf.margin_right = 0
        tf.margin_top = 0
        tf.margin_bottom = 0
        for i, item in enumerate(items):
            if isinstance(item, str):
                txt, lvl, st = item, 0, {}
            elif len(item) == 2:
                (txt, lvl), st = item, {}
            else:
                txt, lvl, st = item
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.line_spacing = st.get("line_spacing", line_spacing)
            p.space_after = Pt(st.get("space_after", space_after))
            p.level = 0
            _no_bullet(p)
            if not st.get("no_bullet"):
                indent = 0.24 + 0.28 * lvl
                _set_bullet(p, st.get("bullet", bullet if lvl == 0 else "–"),
                            indent_in=indent, font=font,
                            color=st.get("bullet_color", bullet_color))
            if lvl:
                pPr = p._p.get_or_add_pPr()
                pPr.set("marL", str(int((0.24 + 0.28 * lvl) * 914400)))
            r = p.add_run()
            r.text = txt
            f = r.font
            f.name = st.get("font", font)
            f.size = Pt(st.get("size", size))
            f.bold = st.get("bold", False)
            f.italic = st.get("italic", False)
            f.color.rgb = st.get("color", color)
        return tb

    # -- componentes de página --------------------------------------------
    def title_slide(self, eyebrow, title, subtitle, meta_lines):
        s = self.new_slide(bg=INK, numbered=False)
        # bandas decorativas
        self.rect(s, 0, 0, 0.22, SH, fill=ACCENT)
        self.rect(s, 0.22, 0, 0.06, SH, fill=BLUE)
        self.text(s, 1.15, 1.55, 11.0, 0.4, eyebrow, size=13, color=ACCENT,
                  bold=True, caps=True, space_after=0)
        self.text(s, 1.15, 2.05, 11.2, 1.6, title, size=44, color=WHITE,
                  bold=True, line_spacing=1.0, space_after=0)
        self.rect(s, 1.15, 3.62, 2.4, 0.06, fill=ACCENT)
        self.text(s, 1.15, 3.95, 10.8, 0.9, subtitle, size=20, color=PANEL2,
                  line_spacing=1.2, space_after=0)
        self.text(s, 1.15, 5.55, 11.0, 1.3, meta_lines, size=13.5,
                  color=MUTED, line_spacing=1.35, space_after=3)
        return s

    def section_slide(self, number, title, subtitle, bullets_txt):
        s = self.new_slide(bg=INK, numbered=False)
        self.rect(s, 0, 0, SW, 0.16, fill=ACCENT)
        self.text(s, 1.0, 2.05, 2.0, 1.2, number, size=86, color=ACCENT,
                  bold=True, space_after=0)
        self.text(s, 3.0, 2.25, 9.3, 0.9, title, size=34, color=WHITE,
                  bold=True, space_after=0)
        self.rect(s, 3.0, 3.28, 1.8, 0.05, fill=BLUE)
        self.text(s, 3.0, 3.55, 9.0, 0.7, subtitle, size=17, color=PANEL2,
                  line_spacing=1.25, space_after=0)
        self.bullets(s, 3.0, 4.55, 9.0, 1.8, bullets_txt, size=14.5,
                     color=MUTED, bullet_color=ACCENT)
        return s

    def content_slide(self, title, kicker=None, subtitle=None):
        s = self.new_slide(bg=WHITE)
        if kicker:
            self.text(s, ML, 0.42, CW, 0.3, kicker, size=12, color=ACCENT,
                      bold=True, caps=True, space_after=0)
        self.text(s, ML, 0.76, CW, 0.62, title, size=27, color=INK, bold=True,
                  line_spacing=1.02, space_after=0)
        y = 1.42
        if subtitle:
            self.text(s, ML, 1.42, CW, 0.4, subtitle, size=14, color=MUTED,
                      line_spacing=1.15, space_after=0)
            y = 1.82
        self.rect(s, ML, y - 0.16, 1.5, 0.045, fill=ACCENT)
        self.footer(s)
        return s, y

    def footer(self, slide, note=None):
        self.rect(slide, ML, SH - 0.52, CW, 0.012, fill=LINE)
        left = note or "Arquitecturas Escalables en la Nube · Elastic Load Balancing y Auto Scaling"
        self.text(slide, ML, SH - 0.42, 9.6, 0.3, left, size=9.5, color=MUTED,
                  space_after=0)
        self.text(slide, SW - MR - 1.2, SH - 0.42, 1.2, 0.3, str(self.n),
                  size=9.5, color=MUTED, align=PP_ALIGN.RIGHT, space_after=0)

    # -- componentes de contenido ------------------------------------------
    def card(self, slide, x, y, w, h, title, body, accent=BLUE, fill=PANEL,
             title_size=15, body_size=12.5, icon=None, body_color=BODY):
        self.rect(slide, x, y, w, h, fill=fill, line=LINE, lw=0.75)
        self.rect(slide, x, y, 0.07, h, fill=accent)
        ty = y + 0.16
        if icon:
            self.rect(slide, x + 0.22, y + 0.16, 0.42, 0.42, fill=accent,
                      shape=MSO_SHAPE.OVAL)
            self.text(slide, x + 0.22, y + 0.235, 0.42, 0.3, icon, size=14,
                      color=WHITE, bold=True, align=PP_ALIGN.CENTER,
                      space_after=0)
            tx = x + 0.76
            tw = w - 0.95
        else:
            tx = x + 0.24
            tw = w - 0.45
        self.text(slide, tx, ty, tw, 0.4, title, size=title_size, color=INK,
                  bold=True, line_spacing=1.05, space_after=0)
        if body:
            self.text(slide, x + 0.24, ty + 0.36, w - 0.45, h - (ty - y) - 0.5,
                      body, size=body_size, color=body_color, line_spacing=1.18,
                      space_after=3)
        return slide

    def box(self, slide, x, y, w, h, label, sub=None, fill=WHITE, line=BLUE,
            color=INK, size=13, sub_size=10.5, lw=1.25, shape=MSO_SHAPE.ROUNDED_RECTANGLE,
            adj=0.12, sub_color=MUTED, align=PP_ALIGN.CENTER):
        sh = self.rect(slide, x, y, w, h, fill=fill, line=line, lw=lw, shape=shape,
                       adj=adj)
        tf = sh.text_frame
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = align
        p.line_spacing = 1.05
        _no_bullet(p)
        r = p.add_run()
        r.text = label
        r.font.name = FONT
        r.font.size = Pt(size)
        r.font.bold = True
        r.font.color.rgb = color
        if sub:
            p2 = tf.add_paragraph()
            p2.alignment = align
            p2.line_spacing = 1.05
            p2.space_before = Pt(2)
            _no_bullet(p2)
            r2 = p2.add_run()
            r2.text = sub
            r2.font.name = FONT
            r2.font.size = Pt(sub_size)
            r2.font.color.rgb = sub_color
        return sh

    def arrow(self, slide, x1, y1, x2, y2, color=MUTED, lw=1.75, dash=None,
              head=False, both=False):
        c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1),
                                       Inches(y1), Inches(x2), Inches(y2))
        c.line.color.rgb = color
        c.line.width = Pt(lw)
        if dash:
            c.line.dash_style = dash
        if both:
            _arrow_end(c, head=True)
        _arrow_end(c, head=False)
        return c

    def code_block(self, slide, x, y, w, h, lines, title=None, size=11.5,
                   line_spacing=1.12, colors=None):
        """lines: list[str] o list[(txt, color)]"""
        self.rect(slide, x, y, w, h, fill=CODE_BG, line=None)
        ty = y + 0.12
        if title:
            self.rect(slide, x, y, w, 0.34, fill=RGBColor(0x1B, 0x2C, 0x45))
            self.text(slide, x + 0.16, y + 0.07, w - 0.3, 0.25, title, size=11,
                      color=RGBColor(0x9C, 0xB6, 0xD4), bold=True, space_after=0)
            ty = y + 0.46
        tb = slide.shapes.add_textbox(Inches(x + 0.16), Inches(ty),
                                      Inches(w - 0.3), Inches(h - (ty - y) - 0.1))
        tf = tb.text_frame
        tf.word_wrap = False
        tf.margin_left = 0
        tf.margin_right = 0
        tf.margin_top = 0
        tf.margin_bottom = 0
        for i, ln in enumerate(lines):
            txt, col = (ln, CODE_TX) if isinstance(ln, str) else ln
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.line_spacing = line_spacing
            p.space_after = Pt(0)
            _no_bullet(p)
            r = p.add_run()
            r.text = txt if txt else " "
            r.font.name = MONO
            r.font.size = Pt(size)
            r.font.color.rgb = col
        return tb

    def table(self, slide, x, y, w, rows, col_widths=None, header=True,
              size=11.5, header_fill=INK, header_color=WHITE, row_h=0.34,
              header_h=0.38, zebra=PANEL, align=None, col_colors=None,
              bold_col=None):
        nrows, ncols = len(rows), len(rows[0])
        total_h = header_h + row_h * (nrows - 1) if header else row_h * nrows
        gf = slide.shapes.add_table(nrows, ncols, Inches(x), Inches(y),
                                    Inches(w), Inches(total_h))
        tbl = gf.table
        tbl.first_row = bool(header)
        tbl.horz_banding = False
        if col_widths:
            total = sum(col_widths)
            for i, cwd in enumerate(col_widths):
                tbl.columns[i].width = Emu(int(Inches(w) * cwd / total))
        for ri, row in enumerate(rows):
            tbl.rows[ri].height = Inches(header_h if (header and ri == 0) else row_h)
            for ci, val in enumerate(row):
                cell = tbl.cell(ri, ci)
                cell.margin_left = Inches(0.09)
                cell.margin_right = Inches(0.07)
                cell.margin_top = Inches(0.03)
                cell.margin_bottom = Inches(0.03)
                cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                cell.fill.solid()
                if header and ri == 0:
                    cell.fill.fore_color.rgb = header_fill
                elif zebra is not None and ri % 2 == 0:
                    cell.fill.fore_color.rgb = zebra
                else:
                    cell.fill.fore_color.rgb = WHITE
                tf = cell.text_frame
                tf.word_wrap = True
                p = tf.paragraphs[0]
                p.line_spacing = 1.05
                _no_bullet(p)
                if align and ci < len(align):
                    p.alignment = align[ci]
                r = p.add_run()
                r.text = str(val)
                r.font.name = FONT
                r.font.size = Pt(size)
                if header and ri == 0:
                    r.font.bold = True
                    r.font.color.rgb = header_color
                else:
                    r.font.bold = bool(bold_col is not None and ci == bold_col)
                    if col_colors and ci in col_colors:
                        r.font.color.rgb = col_colors[ci]
                    else:
                        r.font.color.rgb = BODY
        return tbl

    def callout(self, slide, x, y, w, h, text, label=None, accent=GOLD,
                fill=RGBColor(0xFF, 0xF7, 0xE8), size=12.5, label_color=None):
        self.rect(slide, x, y, w, h, fill=fill, line=accent, lw=1.0)
        self.rect(slide, x, y, 0.07, h, fill=accent)
        ty = y + 0.14
        if label:
            self.text(slide, x + 0.22, ty, w - 0.4, 0.28, label, size=11.5,
                      color=label_color or ACCENT_D, bold=True, caps=True,
                      space_after=0)
            ty += 0.3
        self.text(slide, x + 0.22, ty, w - 0.4, h - (ty - y) - 0.12, text,
                  size=size, color=BODY, line_spacing=1.18, space_after=2)
        return slide

    def stat(self, slide, x, y, w, h, value, label, color=ACCENT, sub=None):
        self.rect(slide, x, y, w, h, fill=WHITE, line=LINE, lw=0.9)
        self.rect(slide, x, y, w, 0.07, fill=color)
        self.text(slide, x + 0.18, y + 0.26, w - 0.36, 0.62, value, size=30,
                  color=color, bold=True, align=PP_ALIGN.CENTER, space_after=0)
        self.text(slide, x + 0.18, y + 0.92, w - 0.36, 0.5, label, size=12,
                  color=INK, bold=True, align=PP_ALIGN.CENTER,
                  line_spacing=1.1, space_after=0)
        if sub:
            self.text(slide, x + 0.18, y + h - 0.48, w - 0.36, 0.4, sub,
                      size=10, color=MUTED, align=PP_ALIGN.CENTER,
                      line_spacing=1.05, space_after=0)

    def chip(self, slide, x, y, w, h, text, fill=PANEL2, color=INK, size=11,
             bold=True, line=None):
        return self.box(slide, x, y, w, h, text, fill=fill, line=line,
                        color=color, size=size, adj=0.5, lw=0.9)
