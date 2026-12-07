"""A very small slide description with two writers: PowerPoint (on the proposal deck's theme) and HTML (for the PDF).

There is no PowerPoint or LibreOffice on the build computer, so the PDF is printed from the HTML by a headless browser.
Both writers use the same positions (inches), sizes (points) and font, so the two files show the same slides.
"""
import base64
import html
import re
import subprocess
from pathlib import Path

from PIL import Image

W, H = 13.333, 7.5
FONT = "Calibri"
WHITE, INK, MUTED = "FFFFFF", "1E293B", "475569"
BLUE, SKY, AMBER, GREY = "0284C7", "E0F2FE", "FEF3C7", "E2E8F0"
PAD_X, PAD_Y, SPACE = 0.08, 0.05, 0.35  # text insets (inches) and space after a paragraph (share of the size)


def segments(line):
    """'plain **bold** plain' -> [(text, is_bold)]"""
    return [(s[2:-2], True) if s.startswith("**") else (s, False) for s in re.split(r"(\*\*.+?\*\*)", line) if s]


class Slide:
    def __init__(self, title=None, notes="", kind="content"):
        self.title, self.notes, self.kind, self.items = title, notes, kind, []

    def text(self, x, y, w, h, lines, size=18, color=WHITE, bold=False, align="left", anchor="top"):
        self.items.append(("text", dict(x=x, y=y, w=w, h=h, lines=[lines] if isinstance(lines, str) else lines,
                                        size=size, color=color, bold=bold, align=align, anchor=anchor)))

    def card(self, x, y, w, h, lines, size=16, color=INK, fill=WHITE, align="left", anchor="top", bold=False):
        self.items.append(("rect", dict(x=x, y=y, w=w, h=h, fill=fill)))
        self.text(x + 0.08, y + 0.06, w - 0.16, h - 0.12, lines, size, color, bold, align, anchor)

    def image(self, x, y, w, h, path, frame=True):
        """The picture, as large as fits inside the box, centred; on a white card."""
        path = Path(path)
        if not path.exists():
            self.card(x, y, w, h, f"(not made yet: {path.name})", 14, MUTED, align="center", anchor="middle")
            return
        iw, ih = Image.open(path).size
        pad = 0.08 if frame else 0.0
        scale = min((w - 2 * pad) / iw, (h - 2 * pad) / ih)
        pw, ph = iw * scale, ih * scale
        px, py = x + (w - pw) / 2, y + (h - ph) / 2
        if frame:
            self.items.append(("rect", dict(x=px - pad, y=py - pad, w=pw + 2 * pad, h=ph + 2 * pad, fill=WHITE)))
        self.items.append(("image", dict(x=px, y=py, w=pw, h=ph, path=path)))

    def table(self, x, y, w, rows, widths, size=13, highlight=(), row_h=0.32):
        """rows[0] is the head; widths are shares of w; highlight holds row numbers painted amber."""
        total = sum(widths)
        self.items.append(("table", dict(x=x, y=y, w=w, rows=[[str(c) for c in r] for r in rows],
                                         widths=[w * v / total for v in widths], size=size,
                                         highlight=set(highlight), row_h=row_h)))


# ---------------------------------------------------------------- PowerPoint

def write_pptx(slides, template, out):
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
    from pptx.oxml.ns import qn
    from pptx.util import Inches, Pt

    prs = Presentation(str(template))
    ids = prs.slides._sldIdLst
    for entry in list(ids):  # keep the theme, drop the proposal's slides
        prs.part.drop_rel(entry.get(qn("r:id")))
        ids.remove(entry)
    layouts = {layout.name: layout for layout in prs.slide_layouts}
    aligns = {"left": PP_ALIGN.LEFT, "center": PP_ALIGN.CENTER, "right": PP_ALIGN.RIGHT}
    anchors = {"top": MSO_ANCHOR.TOP, "middle": MSO_ANCHOR.MIDDLE, "bottom": MSO_ANCHOR.BOTTOM}

    def fill_frame(frame, lines, size, color, bold, align, anchor):
        frame.word_wrap = True
        frame.auto_size = None
        frame.margin_left = frame.margin_right = Inches(PAD_X)
        frame.margin_top = frame.margin_bottom = Inches(PAD_Y)
        frame.vertical_anchor = anchors[anchor]
        for i, line in enumerate(lines):
            para = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
            para.alignment = aligns[align]
            para.space_after = Pt(size * SPACE)
            for part, is_bold in segments(line) or [("", False)]:
                run = para.add_run()
                run.text = part
                font = run.font
                font.name, font.size, font.bold = FONT, Pt(size), bold or is_bold
                font.color.rgb = RGBColor.from_string(color)

    for slide in slides:
        page = prs.slides.add_slide(layouts["Title Only"])
        title = page.shapes.title
        if slide.title:
            x, y, w, h, size = (0.9, 0.42, 11.6, 0.9, 34) if slide.kind != "cover" else (0.9, 0.28, 11.6, 0.8, 34)
            title.left, title.top, title.width, title.height = Inches(x), Inches(y), Inches(w), Inches(h)
            title.text_frame.clear()
            fill_frame(title.text_frame, [slide.title], size, WHITE, False, "left", "middle")
        else:
            title._element.getparent().remove(title._element)
        for kind, it in slide.items:
            if kind == "text":
                box = page.shapes.add_textbox(Inches(it["x"]), Inches(it["y"]), Inches(it["w"]), Inches(it["h"]))
                fill_frame(box.text_frame, it["lines"], it["size"], it["color"], it["bold"], it["align"], it["anchor"])
            elif kind == "rect":
                shape = page.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(it["x"]), Inches(it["y"]),
                                              Inches(it["w"]), Inches(it["h"]))
                shape.adjustments[0] = min(0.5, 0.09 / max(0.1, min(it["w"], it["h"])))
                shape.fill.solid()
                shape.fill.fore_color.rgb = RGBColor.from_string(it["fill"])
                shape.line.fill.background()
                shape.shadow.inherit = False
            elif kind == "image":
                page.shapes.add_picture(str(it["path"]), Inches(it["x"]), Inches(it["y"]), Inches(it["w"]),
                                        Inches(it["h"]))
            else:
                rows = it["rows"]
                shape = page.shapes.add_table(len(rows), len(rows[0]), Inches(it["x"]), Inches(it["y"]),
                                              Inches(it["w"]), Inches(it["row_h"] * len(rows)))
                table = shape.table
                table.first_row, table.horz_banding = True, False
                for k, width in enumerate(it["widths"]):
                    table.columns[k].width = Inches(width)
                for r, row in enumerate(rows):
                    table.rows[r].height = Inches(it["row_h"])
                    for c, value in enumerate(row):
                        cell = table.cell(r, c)
                        cell.fill.solid()
                        cell.fill.fore_color.rgb = RGBColor.from_string(
                            BLUE if r == 0 else AMBER if r in it["highlight"] else WHITE)
                        cell.margin_left = cell.margin_right = Inches(PAD_X)
                        cell.margin_top = cell.margin_bottom = Inches(0.03)
                        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                        cell.text_frame.word_wrap = True
                        cell.text_frame.clear()
                        para = cell.text_frame.paragraphs[0]
                        for part, is_bold in segments(value) or [("", False)]:
                            run = para.add_run()
                            run.text = part
                            run.font.name, run.font.size, run.font.bold = FONT, Pt(it["size"]), r == 0 or is_bold
                            run.font.color.rgb = RGBColor.from_string(WHITE if r == 0 else INK)
        if slide.notes:
            page.notes_slide.notes_text_frame.text = slide.notes
    props = prs.core_properties  # the template carries the proposal's
    props.title, props.author = slides[0].title or "", "Gilad Kogan and Ofir Buchshtab"
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out))


# ---------------------------------------------------------------- HTML and PDF

def _data_uri(path):
    kind = "jpeg" if Path(path).suffix.lower() in (".jpg", ".jpeg") else "png"
    return f"data:image/{kind};base64," + base64.b64encode(Path(path).read_bytes()).decode("ascii")


def _lines_html(lines, size):
    out = []
    for line in lines:
        body = "".join(f"<b>{html.escape(p)}</b>" if bold else html.escape(p) for p, bold in segments(line))
        out.append(f'<p style="margin:0 0 {size * SPACE}pt 0">{body or "&nbsp;"}</p>')
    return "".join(out)


def to_html(slides, background):
    """background: (top colour, bottom colour, overlay picture, overlay opacity) of the proposal's theme."""
    top, bottom, overlay, opacity = background
    justify = {"top": "flex-start", "middle": "center", "bottom": "flex-end"}

    def box(it, extra=""):
        return f"left:{it['x']}in;top:{it['y']}in;width:{it['w']}in;{extra}"

    def text_box(it, extra_class=""):
        return (f'<div class="el text {extra_class}" style="{box(it)}height:{it["h"]}in;font-size:{it["size"]}pt;'
                f'color:#{it["color"]};font-weight:{700 if it["bold"] else 400};text-align:{it["align"]};'
                f'justify-content:{justify[it["anchor"]]}">{_lines_html(it["lines"], it["size"])}</div>')

    pages = []
    for number, slide in enumerate(slides, 1):
        parts = [f'<section class="slide" data-n="{number}">',
                 f'<img class="overlay" src="{_data_uri(overlay)}" style="opacity:{opacity}">']
        if slide.title:
            y, h = (0.42, 0.9) if slide.kind != "cover" else (0.28, 0.8)
            parts.append(text_box(dict(x=0.9, y=y, w=11.6, h=h, lines=[slide.title], size=34, color=WHITE, bold=False,
                                       align="left", anchor="middle"), "title"))
        for kind, it in slide.items:
            if kind == "text":
                parts.append(text_box(it))
            elif kind == "rect":
                parts.append(f'<div class="el rect" style="{box(it)}height:{it["h"]}in;background:#{it["fill"]}"></div>')
            elif kind == "image":
                parts.append(f'<img class="el" style="{box(it)}height:{it["h"]}in" src="{_data_uri(it["path"])}">')
            else:
                cols = "".join(f'<col style="width:{w}in">' for w in it["widths"])
                body = []
                for r, row in enumerate(it["rows"]):
                    colour = BLUE if r == 0 else AMBER if r in it["highlight"] else WHITE
                    cells = "".join(f'<td style="height:{it["row_h"]}in;background:#{colour}">'
                                    f'{_lines_html([v], 0)}</td>' for v in row)
                    body.append(f'<tr class="{"head" if r == 0 else ""}">{cells}</tr>')
                parts.append(f'<table class="el tab" style="{box(it)}font-size:{it["size"]}pt"><colgroup>{cols}'
                             f'</colgroup>{"".join(body)}</table>')
        pages.append("".join(parts) + "</section>")

    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{html.escape(slides[0].title or "")}</title><style>
@page {{ size: {W}in {H}in; margin: 0 }}
* {{ box-sizing: border-box; -webkit-print-color-adjust: exact; print-color-adjust: exact }}
body {{ margin: 0; font-family: {FONT}, 'Segoe UI', sans-serif; line-height: 1.2 }}
.slide {{ position: relative; width: {W}in; height: {H}in; overflow: hidden; page-break-after: always;
          background: linear-gradient(174deg, #{top}, #{bottom}) }}
.overlay {{ position: absolute; left: 0; top: 0; width: 100%; height: 100% }}
.el {{ position: absolute }}
.rect {{ border-radius: 0.09in }}
.text {{ display: flex; flex-direction: column; padding: {PAD_Y}in {PAD_X}in }}
.tab {{ border-collapse: collapse; table-layout: fixed; color: #{INK} }}
.tab td {{ border: 1pt solid #{GREY}; padding: 0.03in {PAD_X}in; vertical-align: middle; overflow-wrap: break-word }}
.tab tr.head td {{ color: #{WHITE}; font-weight: 700 }}
</style></head><body>{"".join(pages)}
<script>
// mark boxes whose text does not fit, and anything that runs off its slide
for (const el of document.querySelectorAll('.text')) {{
  const last = el.lastElementChild, box = el.getBoundingClientRect();
  if (last && last.getBoundingClientRect().bottom > box.bottom + 2) el.setAttribute('data-overflow', 'text');
}}
for (const el of document.querySelectorAll('.slide > .el')) {{
  const s = el.parentElement.getBoundingClientRect(), b = el.getBoundingClientRect();
  if (b.bottom > s.bottom + 1 || b.right > s.right + 1) el.setAttribute('data-overflow', 'slide');
}}
const bad = [...document.querySelectorAll('[data-overflow]')].map(el =>
  el.closest('.slide').dataset.n + ':' + el.dataset.overflow + ':' + el.textContent.slice(0, 60));
document.body.insertAdjacentHTML('beforeend', '<pre id="check" hidden>' + JSON.stringify(bad) + '</pre>');
</script></body></html>"""


def browser(browser_path, profile, *args):
    # the Edge flag stops it handing the work to a new process and returning at once (Chrome ignores it)
    command = [str(browser_path), "--headless=new", "--disable-gpu", f"--user-data-dir={profile}",
               "--edge-skip-compat-layer-relaunch", "--no-first-run", "--disable-extensions", "--hide-scrollbars", *args]
    return subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180)
