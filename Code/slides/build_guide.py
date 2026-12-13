"""The Hebrew presenter guide (build plan Step 20): Slides/Interim/Presenter-Guide-HE.docx, one part per slide.

Usage (from the repository root):  python Code/slides/build_guide.py
The text is in Slides/Interim/story_HE.json, kept local (for each slide: "he", the sentences to say, and "qa", likely questions with
short answers). Numbers are filled in from the result files, as in the deck. The file is written with the standard
library only: right-to-left paragraphs, and Latin words kept left-to-right inside them.
"""
import re
import sys
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_deck  # noqa: E402

OUT = build_deck.OUT / "Presenter-Guide-HE.docx"
# words, numbers and names in Latin letters, with the signs between them; brackets stay with the Hebrew around them
LATIN = re.compile(r"([A-Za-z0-9]+(?:[ _.,:+\-/'%]*[A-Za-z0-9]+)*%?)")
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
RELS = "http://schemas.openxmlformats.org/package/2006/relationships"
OFFICE = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"

STYLES = [("Title", "Title", 36, True, "1F3864", 240, None), ("Heading1", "heading 1", 28, True, "1F3864", 120, 0),
          ("Heading2", "heading 2", 24, True, "2E74B5", 60, 1)]


def runs(text, bold=False):
    out = []
    for k, part in enumerate(LATIN.split(text)):
        if not part:
            continue
        hebrew = k % 2 == 0
        props = ("<w:b/><w:bCs/>" if bold else "") + ("<w:rtl/>" if hebrew else "")
        out.append(f'<w:r>{f"<w:rPr>{props}</w:rPr>" if props else ""}<w:t xml:space="preserve">{escape(part)}</w:t></w:r>')
    return "".join(out)


def paragraph(text, style=None, bold=False, indent=False):
    props = f'<w:pStyle w:val="{style}"/>' if style else ""
    props += "<w:bidi/>" + ('<w:ind w:start="284"/>' if indent else "")
    return f"<w:p><w:pPr>{props}</w:pPr>{runs(text, bold)}</w:p>"


def styles_xml():
    fonts = '<w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:cs="Arial"/>'
    parts = [f'<w:styles xmlns:w="{W}"><w:docDefaults><w:rPrDefault><w:rPr>{fonts}<w:sz w:val="22"/><w:szCs w:val="22"/>'
             '<w:lang w:val="en-US" w:bidi="he-IL"/></w:rPr></w:rPrDefault><w:pPrDefault><w:pPr>'
             '<w:spacing w:after="80" w:line="264" w:lineRule="auto"/></w:pPr></w:pPrDefault></w:docDefaults>'
             '<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/></w:style>']
    for key, name, size, bold, colour, before, level in STYLES:
        outline = f'<w:outlineLvl w:val="{level}"/>' if level is not None else ""
        parts.append(f'<w:style w:type="paragraph" w:styleId="{key}"><w:name w:val="{name}"/><w:basedOn w:val="Normal"/>'
                     f'<w:next w:val="Normal"/><w:pPr><w:keepNext/><w:spacing w:before="{before}" w:after="80"/>{outline}'
                     f'</w:pPr><w:rPr>{"<w:b/><w:bCs/>" if bold else ""}<w:color w:val="{colour}"/>'
                     f'<w:sz w:val="{size}"/><w:szCs w:val="{size}"/></w:rPr></w:style>')
    return "".join(parts) + "</w:styles>"


def body(slides, story):
    ui = story["ui"]
    out = [paragraph(ui["title"], "Title")]
    out += [paragraph(line) for line in story.get("intro_he", [])]
    for number, slide in enumerate(slides, 1):
        part = story.get("slides", {}).get(str(number), {})
        out.append(paragraph(f"{ui['slide']} {number}: {slide.title}", "Heading1"))
        out.append(paragraph(ui["say"], "Heading2"))
        out += [paragraph(f"• {line}", indent=True) for line in part.get("he") or [ui["todo"]]]
        if part.get("qa"):
            out.append(paragraph(ui["questions"], "Heading2"))
            for question, answer in part["qa"]:
                out += [paragraph(f"{ui['q']}: {question}", bold=True), paragraph(f"{ui['a']}: {answer}", indent=True)]
    section = ('<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1134" w:right="1134" w:bottom="1134" '
               'w:left="1134" w:header="567" w:footer="567" w:gutter="0"/><w:bidi/></w:sectPr>')
    return f'<w:document xmlns:w="{W}"><w:body>{"".join(out)}{section}</w:body></w:document>'


def package(document):
    kind = "application/vnd.openxmlformats-officedocument.wordprocessingml"
    return {
        "[Content_Types].xml":
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Default Extension="xml" ContentType="application/xml"/>'
            f'<Override PartName="/word/document.xml" ContentType="{kind}.document.main+xml"/>'
            f'<Override PartName="/word/styles.xml" ContentType="{kind}.styles+xml"/></Types>',
        "_rels/.rels": f'<Relationships xmlns="{RELS}"><Relationship Id="rId1" Type="{OFFICE}/officeDocument" '
                       'Target="word/document.xml"/></Relationships>',
        "word/_rels/document.xml.rels": f'<Relationships xmlns="{RELS}"><Relationship Id="rId1" Type="{OFFICE}/styles" '
                                        'Target="styles.xml"/></Relationships>',
        "word/styles.xml": styles_xml(),
        "word/document.xml": document,
    }


def main():
    n = build_deck.Numbers()
    slides = build_deck.build_slides(n, build_deck.load_story(n))
    local = build_deck.OUT / "story_HE.json"
    if not local.exists():
        sys.exit(f"{local.name} is not here: it is kept local, ask a team member for it")
    slides = slides[:len(build_deck.SIMPLE)]
    values = build_deck.Values(n.values())
    story = build_deck.fill(build_deck.read(local), values)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(OUT, "w") as z:
        for name, text in package(body(slides, story)).items():
            info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))  # the same bytes on every rebuild
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n' + text)
    print(f"{len(slides)} slides -> {build_deck.common.rel(OUT)}")


if __name__ == "__main__":
    main()
