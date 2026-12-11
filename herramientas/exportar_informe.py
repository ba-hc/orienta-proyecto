#!/usr/bin/env python3
"""Exporta el informe final E4 (Markdown) a DOCX y PDF con portada, índice, figuras y tablas.

Requiere pandoc (≥ 3.1), python-docx y LibreOffice con su módulo `uno` (para el PDF y para
actualizar el índice). El Markdown se mantiene legible en GitHub: las marcas de maquetación son
comentarios HTML que este script reemplaza.

    <!-- portada --> … <!-- /portada -->   bloque de portada
    <!-- salto -->                         salto de página
    <!-- indice -->                        índice de contenidos (campo TOC)

Uso: python3 herramientas/exportar_informe.py docs/E4/Informe_Final.md [--sin-pdf]
"""

import argparse
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

NAVY = RGBColor(0x22, 0x3C, 0x6A)
GREY = RGBColor(0x55, 0x60, 0x6B)
FONT = "Calibri"
PAGE_BREAK = '```{=openxml}\n<w:p><w:r><w:br w:type="page"/></w:r></w:p>\n```'
TOC = """```{=openxml}
<w:p><w:pPr><w:pStyle w:val="TOCHeading"/></w:pPr><w:r><w:t>Índice</w:t></w:r></w:p>
<w:p><w:r><w:fldChar w:fldCharType="begin" w:dirty="true"/></w:r><w:r><w:instrText xml:space="preserve"> TOC \\o "1-2" \\h \\z \\u </w:instrText></w:r><w:r><w:fldChar w:fldCharType="separate"/></w:r><w:r><w:t>Actualice el índice (clic derecho → Actualizar campo).</w:t></w:r><w:r><w:fldChar w:fldCharType="end"/></w:r></w:p>
```"""


def preprocess(text: str) -> str:
    def cover(match):
        block = match.group(1).strip().splitlines()
        out = []
        for line in block:
            if line.startswith("# "):
                out.append('::: {custom-style="Portada Titulo"}\n' + line[2:] + "\n:::\n")
            elif line.startswith("**") and line.endswith("**"):
                out.append('::: {custom-style="Portada Subtitulo"}\n' + line.strip("*") + "\n:::\n")
            else:
                out.append(line)
        return "\n".join(out)

    text = re.sub(r"<!-- portada -->(.*?)<!-- /portada -->", cover, text, flags=re.S)
    text = text.replace("<!-- salto -->", PAGE_BREAK).replace("<!-- indice -->", TOC)
    return text


def set_style_font(style, size=None, bold=None, color=None, italic=None, name=FONT):
    style.font.name = name
    rpr = style.element.get_or_add_rPr()
    fonts = rpr.find(qn("w:rFonts"))
    if fonts is None:
        fonts = OxmlElement("w:rFonts")
        rpr.append(fonts)
    for attr in ("ascii", "hAnsi", "eastAsia", "cs"):
        fonts.set(qn(f"w:{attr}"), name)
    for attr in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme"):
        fonts.attrib.pop(qn(f"w:{attr}"), None)
    if size:
        style.font.size = Pt(size)
    if bold is not None:
        style.font.bold = bold
    if italic is not None:
        style.font.italic = italic
    if color is not None:
        style.font.color.rgb = color


def style(styles, name, create=False):
    """Busca un estilo por nombre visible o interno (pandoc usa «Heading 1», Word «heading 1»)."""
    for st in styles:
        if st.name.lower() == name.lower() or st.style_id.lower() == name.replace(" ", "").lower():
            return st
    if create:
        return styles.add_style(name, 1)
    raise KeyError(name)


def add_field(paragraph, instr):
    run = paragraph.add_run()
    for kind, text in (
        ("begin", None),
        (None, instr),
        ("separate", None),
        (None, "1"),
        ("end", None),
    ):
        if kind:
            el = OxmlElement("w:fldChar")
            el.set(qn("w:fldCharType"), kind)
            run._r.append(el)
        elif text == instr:
            el = OxmlElement("w:instrText")
            el.set(qn("xml:space"), "preserve")
            el.text = f" {instr} "
            run._r.append(el)
        else:
            el = OxmlElement("w:t")
            el.text = text
            run._r.append(el)


def build_reference(path: Path):
    data = subprocess.run(
        ["pandoc", "--print-default-data-file", "reference.docx"],
        capture_output=True,
        check=True,
    ).stdout
    path.write_bytes(data)
    doc = Document(str(path))
    styles = doc.styles
    for name in ("Normal", "Body Text", "First Paragraph", "Compact", "Block Text"):
        set_style_font(style(styles, name), 11)
    for name in ("Body Text", "First Paragraph"):
        pf = style(styles, name).paragraph_format
        pf.space_before, pf.space_after, pf.line_spacing = Pt(0), Pt(6), 1.12
        pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
    compact = style(styles, "Compact").paragraph_format
    compact.space_before, compact.space_after = Pt(0), Pt(2)
    heads = {"Heading 1": (17, True), "Heading 2": (13.5, True), "Heading 3": (11.5, True)}
    for name, (size, bold) in heads.items():
        set_style_font(style(styles, name), size, bold, NAVY)
        pf = style(styles, name).paragraph_format
        pf.space_before, pf.space_after, pf.keep_with_next = (
            Pt(14 if name != "Heading 1" else 0),
            Pt(6),
            True,
        )
    style(styles, "Heading 1").paragraph_format.page_break_before = True
    for name in ("Table Caption", "Image Caption"):
        set_style_font(style(styles, name), 9.5, False, GREY, italic=False)
        style(styles, name).paragraph_format.space_after = Pt(10)
    table_caption = style(styles, "Table Caption").paragraph_format
    table_caption.keep_with_next = True
    table_caption.space_before, table_caption.space_after = Pt(8), Pt(3)
    for name, size in (("Title", 24), ("Subtitle", 14)):
        set_style_font(style(styles, name), size, True, NAVY)
    for name, (size, color, bold) in {
        "Portada Titulo": (26, NAVY, True),
        "Portada Subtitulo": (14, GREY, False),
    }.items():
        cover = styles.add_style(name, 1)
        cover.base_style = style(styles, "Normal")
        set_style_font(cover, size, bold, color)
        cover.paragraph_format.space_before = Pt(60 if "Titulo" in name else 6)
        cover.paragraph_format.space_after = Pt(18)
    toc_head = style(styles, "TOC Heading", create=True)
    set_style_font(toc_head, 17, True, NAVY)
    toc_head.paragraph_format.space_after = Pt(12)
    for level in (1, 2):
        entry = style(styles, f"TOC {level}", create=True)
        entry.base_style = style(styles, "Normal")
        set_style_font(entry, 11 if level == 1 else 10.5, level == 1)
        entry.paragraph_format.left_indent = Cm(0 if level == 1 else 0.6)
        entry.paragraph_format.space_before = Pt(4 if level == 1 else 0)
        entry.paragraph_format.space_after = Pt(1)
    section = doc.sections[0]
    section.page_width, section.page_height = Cm(21.0), Cm(29.7)
    section.left_margin = section.right_margin = Cm(2.3)
    section.top_margin, section.bottom_margin = Cm(2.2), Cm(2.0)
    section.header_distance, section.footer_distance = Cm(1.0), Cm(1.0)
    section.gutter = Cm(0)
    header = section.header.paragraphs[0]
    header.text = "Orienta · Informe final del proyecto (E4) · Grupo 9 · DIICC UdeC"
    header.runs[0].font.size, header.runs[0].font.color.rgb = Pt(8.5), GREY
    header.runs[0].font.name = FONT
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_field(footer, "PAGE")
    for run in footer.runs:
        run.font.size, run.font.name = Pt(9), FONT
    doc.save(str(path))


def shade(cell, color):
    tcpr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), color)
    tcpr.append(shd)


def borders(table):
    tblpr = table._tbl.tblPr
    el = OxmlElement("w:tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        b = OxmlElement(f"w:{side}")
        b.set(qn("w:val"), "single")
        b.set(qn("w:sz"), "4")
        b.set(qn("w:space"), "0")
        b.set(qn("w:color"), "B9C2CC")
        el.append(b)
    tblpr.append(el)
    mar = OxmlElement("w:tblCellMar")
    for side, w in (("top", 30), ("left", 70), ("bottom", 30), ("right", 70)):
        m = OxmlElement(f"w:{side}")
        m.set(qn("w:w"), str(w))
        m.set(qn("w:type"), "dxa")
        mar.append(m)
    tblpr.append(mar)


TEXT_WIDTH_TWIPS = int((21.0 - 2 * 2.3) / 2.54 * 1440)


def fit_columns(table):
    """Asigna anchos de columna según el contenido: palabra más larga como mínimo y el resto
    del ancho en proporción al largo típico de cada columna."""
    rows = [[c.text for c in row.cells] for row in table.rows]
    ncols = max(len(r) for r in rows)
    weights, minimum = [], []
    for c in range(ncols):
        texts = [r[c] for r in rows if c < len(r)]
        lengths = sorted(len(t) for t in texts) or [1]
        mean = sum(lengths) / len(lengths)
        p90 = lengths[int(0.9 * (len(lengths) - 1))]
        weights.append(0.5 * mean + 0.5 * min(p90, 90) + 2)
        longest = max((len(w) for t in texts for w in t.split()), default=4)
        minimum.append(min(longest, 22) * 118 + 170)
    total = TEXT_WIDTH_TWIPS
    if sum(minimum) > total:
        widths = [m * total / sum(minimum) for m in minimum]
    else:
        spare = total - sum(minimum)
        widths = [m + spare * w / sum(weights) for m, w in zip(minimum, weights)]
    widths = [int(w) for w in widths]
    tbl = table._tbl
    tblpr = tbl.tblPr
    for el in tblpr.findall(qn("w:tblW")):
        tblpr.remove(el)
    tblw = OxmlElement("w:tblW")
    tblw.set(qn("w:w"), str(sum(widths)))
    tblw.set(qn("w:type"), "dxa")
    tblpr.append(tblw)
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tblpr.append(layout)
    grid = tbl.tblGrid
    for col, width in zip(grid.findall(qn("w:gridCol")), widths):
        col.set(qn("w:w"), str(width))
    for row in table.rows:
        for cell, width in zip(row.cells, widths):
            tcpr = cell._tc.get_or_add_tcPr()
            for el in tcpr.findall(qn("w:tcW")):
                tcpr.remove(el)
            tcw = OxmlElement("w:tcW")
            tcw.set(qn("w:w"), str(width))
            tcw.set(qn("w:type"), "dxa")
            tcpr.insert(0, tcw)


# Orden de los hijos según el esquema WordprocessingML (ECMA-376). Pandoc 3.1 y el posproceso
# dejan algunos elementos fuera de orden; Word puede rechazar el archivo, así que se normalizan.
_W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
SCHEMA_ORDER = {
    "settings": "writeProtection view zoom removePersonalInformation removeDateAndTime "
    "doNotDisplayPageBoundaries displayBackgroundShape printPostScriptOverText "
    "printFractionalCharacterWidth printFormsData embedTrueTypeFonts embedSystemFonts "
    "saveSubsetFonts saveFormsData mirrorMargins alignBordersAndEdges bordersDoNotSurroundHeader "
    "bordersDoNotSurroundFooter gutterAtTop hideSpellingErrors hideGrammaticalErrors "
    "activeWritingStyle proofState formsDesign attachedTemplate linkStyles stylePaneFormatFilter "
    "stylePaneSortMethod documentType mailMerge revisionView trackRevisions doNotTrackMoves "
    "doNotTrackFormatting documentProtection autoFormatOverride styleLockTheme styleLockQFSet "
    "defaultTabStop autoHyphenation consecutiveHyphenLimit hyphenationZone doNotHyphenateCaps "
    "showEnvelope summaryLength clickAndTypeStyle defaultTableStyle evenAndOddHeaders "
    "bookFoldRevPrinting bookFoldPrinting bookFoldPrintingSheets drawingGridHorizontalSpacing "
    "drawingGridVerticalSpacing displayHorizontalDrawingGridEvery displayVerticalDrawingGridEvery "
    "doNotUseMarginsForDrawingGridOrigin drawingGridHorizontalOrigin drawingGridVerticalOrigin "
    "doNotShadeFormData noPunctuationKerning characterSpacingControl printTwoOnOne "
    "strictFirstAndLastChars noLineBreaksAfter noLineBreaksBefore savePreviewPicture "
    "doNotValidateAgainstSchema saveInvalidXml ignoreMixedContent alwaysShowPlaceholderText "
    "doNotDemarcateInvalidXml saveXmlDataOnly useXSLTWhenSaving saveThroughXslt showXMLTags "
    "alwaysMergeEmptyNamespace updateFields hdrShapeDefaults footnotePr endnotePr compat docVars "
    "rsids mathPr attachedSchema themeFontLang clrSchemeMapping doNotIncludeSubdocsInStats "
    "doNotAutoCompressPictures forceUpgrade captions readModeInkLockDown smartTagType "
    "schemaLibrary shapeDefaults doNotEmbedSmartTags decimalSymbol listSeparator",
    "style": "name aliases basedOn next link autoRedefine hidden uiPriority semiHidden "
    "unhideWhenUsed qFormat locked personal personalCompose personalReply rsid pPr rPr tblPr "
    "trPr tcPr tblStylePr",
    "pPr": "pStyle keepNext keepLines pageBreakBefore framePr widowControl numPr "
    "suppressLineNumbers pBdr shd tabs suppressAutoHyphens kinsoku wordWrap overflowPunct "
    "topLinePunct autoSpaceDE autoSpaceDN bidi adjustRightInd snapToGrid spacing ind "
    "contextualSpacing mirrorIndents suppressOverlap jc textDirection textAlignment "
    "textboxTightWrap outlineLvl divId cnfStyle rPr sectPr pPrChange",
    "rPr": "ins del moveFrom moveTo rStyle rFonts b bCs i iCs caps smallCaps strike dstrike "
    "outline shadow emboss imprint noProof snapToGrid vanish webHidden color spacing w kern "
    "position sz szCs highlight u effect bdr shd fitText vertAlign rtl cs em lang "
    "eastAsianLayout specVanish oMath rPrChange",
    "tblPr": "tblStyle tblpPr tblOverlap bidiVisual tblStyleRowBandSize tblStyleColBandSize "
    "tblW jc tblCellSpacing tblInd tblBorders shd tblLayout tblCellMar tblLook tblCaption "
    "tblDescription tblPrChange",
    "tcPr": "cnfStyle tcW gridSpan hMerge vMerge tcBorders shd noWrap tcMar textDirection "
    "tcFitText vAlign hideMark headers cellIns cellDel cellMerge tcPrChange",
    "tblBorders": "top left start bottom right end insideH insideV",
    "tcBorders": "top left start bottom right end insideH insideV tl2br tr2bl",
    "tblCellMar": "top left start bottom right end",
    "tcMar": "top left start bottom right end",
    "sectPr": "headerReference footerReference footnotePr endnotePr type pgSz pgMar paperSrc "
    "pgBorders lnNumType pgNumType cols formProt vAlign noEndnote titlePg textDirection bidi "
    "rtlGutter docGrid printerSettings sectPrChange",
}
SCHEMA_RANK = {k: {n: i for i, n in enumerate(v.split())} for k, v in SCHEMA_ORDER.items()}
SANITIZED_PARTS = re.compile(r"word/(document|styles|settings|numbering|header\d*|footer\d*)\.xml")


def sanitize_xml(data: bytes) -> bytes:
    from lxml import etree

    root = etree.fromstring(data)
    for el in root.iter():
        if not isinstance(el.tag, str) or not el.tag.startswith(_W):
            continue
        local = el.tag[len(_W) :]
        if local == "nsid" and el.get(_W + "val"):
            el.set(_W + "val", el.get(_W + "val").rjust(8, "0")[-8:])
        rank = SCHEMA_RANK.get(local)
        if rank is None:
            continue
        el.text = None if el.text and not el.text.strip() else el.text
        children = [c for c in el if isinstance(c.tag, str)]
        for c in children:
            if c.tail and c.tail.strip():
                c.tail = None  # texto suelto dentro de un contenedor de solo elementos
        ordered = sorted(
            children,
            key=lambda c: rank.get(c.tag.split("}")[-1], len(rank)),
        )
        if ordered != children:
            for c in children:
                el.remove(c)
            el.extend(ordered)
    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)


def sanitize_docx(path: Path) -> None:
    import zipfile

    tmp = path.with_suffix(".tmp")
    with zipfile.ZipFile(path) as src, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as dst:
        for info in src.infolist():
            if info.filename.endswith("/"):
                continue  # Word rechaza a veces entradas de carpeta al coeditar
            data = src.read(info.filename)
            if SANITIZED_PARTS.fullmatch(info.filename):
                data = sanitize_xml(data)
            dst.writestr(info, data)
    tmp.replace(path)


TBLPR_ORDER = [
    "tblStyle",
    "tblpPr",
    "tblOverlap",
    "bidiVisual",
    "tblStyleRowBandSize",
    "tblStyleColBandSize",
    "tblW",
    "jc",
    "tblCellSpacing",
    "tblInd",
    "tblBorders",
    "shd",
    "tblLayout",
    "tblCellMar",
    "tblLook",
    "tblCaption",
    "tblDescription",
]
TCPR_ORDER = [
    "cnfStyle",
    "tcW",
    "gridSpan",
    "hMerge",
    "vMerge",
    "tcBorders",
    "shd",
    "noWrap",
    "tcMar",
    "textDirection",
    "tcFitText",
    "vAlign",
    "hideMark",
]
SETTINGS_AFTER_UPDATE = {
    "hdrShapeDefaults",
    "footnotePr",
    "endnotePr",
    "compat",
    "docVars",
    "rsids",
    "mathPr",
    "attachedSchema",
    "themeFontLang",
    "clrSchemeMapping",
    "doNotIncludeSubdocsInStats",
    "doNotAutoCompressPictures",
    "forceUpgrade",
    "captions",
    "readModeInkLockDown",
    "smartTagType",
    "schemaLibrary",
    "shapeDefaults",
    "doNotEmbedSmartTags",
    "decimalSymbol",
    "listSeparator",
}


def reorder(parent, order):
    """Ordena los hijos según el esquema OOXML; Word rechaza algunos fuera de orden."""
    rank = {name: i for i, name in enumerate(order)}
    children = list(parent)
    children.sort(key=lambda el: rank.get(el.tag.split("}")[1], len(order)))
    seen = set()
    for el in children:
        parent.remove(el)
    for el in children:
        name = el.tag.split("}")[1]
        if name in seen and name in ("tblW", "tblLayout", "tblBorders", "tblCellMar", "shd", "tcW"):
            continue  # un duplicado agregado por el posproceso
        seen.add(name)
        parent.append(el)


def postprocess(path: Path):
    doc = Document(str(path))
    first = True
    for table in doc.tables:
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        borders(table)
        fit_columns(table)
        cover = first and len(table.columns) == 2
        first = False
        for r, row in enumerate(table.rows):
            if r == 0 and not cover:
                trpr = row._tr.get_or_add_trPr()
                h = OxmlElement("w:tblHeader")
                h.set(qn("w:val"), "true")
                trpr.append(h)
                cant = OxmlElement("w:cantSplit")
                trpr.append(cant)
            for cell in row.cells:
                if r == 0 and not cover:
                    shade(cell, "223C6A")
                elif r % 2 == 0:
                    shade(cell, "F3F6F9")
                for p in cell.paragraphs:
                    p.paragraph_format.space_after = Pt(1)
                    p.paragraph_format.space_before = Pt(1)
                    p.paragraph_format.line_spacing = 1.0
                    for run in p.runs:
                        run.font.size = Pt(9 if not cover else 10.5)
                        if r == 0 and not cover:
                            run.font.bold = True
                            run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    # Figuras: centradas y sin cortar entre páginas.
    for p in doc.paragraphs:
        if p._p.xpath(".//w:drawing"):
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.keep_with_next = True
            p.paragraph_format.space_before = Pt(6)
        if p.style.name == "Image Caption":
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    for table in doc.tables:
        reorder(table._tbl.tblPr, TBLPR_ORDER)
        for row in table.rows:
            for cell in row.cells:
                reorder(cell._tc.get_or_add_tcPr(), TCPR_ORDER)
    settings = doc.settings.element
    upd = OxmlElement("w:updateFields")
    upd.set(qn("w:val"), "true")
    anchor = next((el for el in settings if el.tag.split("}")[1] in SETTINGS_AFTER_UPDATE), None)
    if anchor is not None:
        anchor.addprevious(upd)
    else:
        settings.append(upd)
    doc.save(str(path))
    sanitize_docx(path)


def to_pdf(docx: Path) -> Path:
    """Abre el DOCX en LibreOffice, actualiza el índice y exporta PDF (y un DOCX con índice)."""
    port = 2002 + int(time.time()) % 1000
    profile = Path(tempfile.mkdtemp(prefix="lo-informe-"))
    office = subprocess.Popen(
        [
            "soffice",
            "--headless",
            "--invisible",
            "--nologo",
            "--norestore",
            f"-env:UserInstallation=file://{profile}",
            f"--accept=socket,host=127.0.0.1,port={port};urp;",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    script = f"""
import time, uno
from com.sun.star.beans import PropertyValue
def prop(n, v):
    p = PropertyValue(); p.Name = n; p.Value = v; return p
ctx = uno.getComponentContext()
resolver = ctx.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", ctx)
for _ in range(60):
    try:
        remote = resolver.resolve("uno:socket,host=127.0.0.1,port={port};urp;StarOffice.ComponentContext"); break
    except Exception:
        time.sleep(0.5)
desktop = remote.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", remote)
doc = desktop.loadComponentFromURL(uno.systemPathToFileUrl({str(docx.resolve())!r}), "_blank", 0, (prop("Hidden", True),))
idx = doc.getDocumentIndexes()
for i in range(idx.getCount()):
    idx.getByIndex(i).update()
doc.refresh()
idx = doc.getDocumentIndexes()
for i in range(idx.getCount()):
    idx.getByIndex(i).update()
doc.storeToURL(uno.systemPathToFileUrl({str(docx.with_suffix(".pdf").resolve())!r}), (prop("FilterName", "writer_pdf_Export"),))
doc.close(True)
try:
    desktop.terminate()
except Exception:
    pass
"""
    pdf = docx.with_suffix(".pdf")
    try:
        result = subprocess.run(["python3", "-c", script], timeout=300)
        # LibreOffice a veces cae al cerrarse; el PDF sirve si se escribió después del DOCX.
        fresh = pdf.exists() and pdf.stat().st_mtime >= docx.stat().st_mtime
        if result.returncode != 0 and not fresh:
            raise RuntimeError(
                f"LibreOffice terminó con código {result.returncode} sin escribir el PDF"
            )
    finally:
        time.sleep(1)
        office.terminate()
        try:
            office.wait(timeout=20)
        except subprocess.TimeoutExpired:
            office.kill()
    return pdf


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("markdown", type=Path)
    parser.add_argument("--sin-pdf", action="store_true")
    args = parser.parse_args()
    src = args.markdown.resolve()
    out = src.with_suffix(".docx")
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        ref = tmp / "referencia.docx"
        build_reference(ref)
        pre = tmp / "informe.md"
        pre.write_text(preprocess(src.read_text(encoding="utf-8")), encoding="utf-8")
        subprocess.run(
            [
                "pandoc",
                str(pre),
                "-f",
                "markdown+pipe_tables+implicit_figures+fenced_divs+raw_attribute-auto_identifiers",
                "-t",
                "docx",
                "--reference-doc",
                str(ref),
                "--resource-path",
                str(src.parent),
                "-o",
                str(out),
            ],
            check=True,
        )
    postprocess(out)
    print(out)
    if not args.sin_pdf:
        print(to_pdf(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
