# -*- coding: utf-8 -*-
"""Helpers for the Word version of the FPC sheets, and wording of the 40 FPC records."""
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

BLUE = "1C2B4A"
AUTHORS = "Richard Hernán Vergara Olaya, Anjeli Ariana Herquinio Yaranga, Rodolfo Antonio Chávez Castillo"


def shade(c, color):
    tcPr = c._tc.get_or_add_tcPr()
    s = OxmlElement("w:shd"); s.set(qn("w:val"), "clear"); s.set(qn("w:color"), "auto"); s.set(qn("w:fill"), color)
    tcPr.append(s)


def borders(table, color="8A8A8A", sz="4"):
    tblPr = table._tbl.tblPr
    b = OxmlElement("w:tblBorders")
    for k in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{k}"); e.set(qn("w:val"), "single"); e.set(qn("w:sz"), sz); e.set(qn("w:space"), "0"); e.set(qn("w:color"), color)
        b.append(e)
    tblPr.append(b)


def cell(c, txt, bold=False, size=8.5, align=None, color=None, font=None):
    c.text = ""
    p = c.paragraphs[0]
    p.paragraph_format.space_after = Pt(0); p.paragraph_format.space_before = Pt(0)
    if align:
        p.alignment = align
    r = p.add_run(str(txt)); r.bold = bold; r.font.size = Pt(size)
    if color:
        r.font.color.rgb = RGBColor.from_string(color)
    if font:
        r.font.name = font; r._element.rPr.rFonts.set(qn("w:eastAsia"), font)


def widths(table, cm):
    table.autofit = False
    tblPr = table._tbl.tblPr
    lay = OxmlElement("w:tblLayout"); lay.set(qn("w:type"), "fixed"); tblPr.append(lay)
    for g, w in zip(table._tbl.tblGrid.findall(qn("w:gridCol")), cm):
        g.set(qn("w:w"), str(int(w * 567)))
    for row in table.rows:
        for tc in row._tr.findall(qn("w:tc")):
            tcPr = tc.get_or_add_tcPr()
            span = tcPr.find(qn("w:gridSpan"))
            k = sum(len(x.findall(qn("w:gridSpan"))) and int(x.find(qn("w:gridSpan")).get(qn("w:val"))) or 1
                    for x in [y.get_or_add_tcPr() for y in row._tr.findall(qn("w:tc"))[:list(row._tr.findall(qn("w:tc"))).index(tc)]])
            n = int(span.get(qn("w:val"))) if span is not None else 1
            w = sum(cm[k:k + n])
            tcW = tcPr.find(qn("w:tcW"))
            if tcW is None:
                tcW = OxmlElement("w:tcW"); tcPr.insert(0, tcW)
            tcW.set(qn("w:w"), str(int(w * 567))); tcW.set(qn("w:type"), "dxa")


def repeat_header(row):
    trPr = row._tr.get_or_add_trPr(); e = OxmlElement("w:tblHeader"); e.set(qn("w:val"), "true"); trPr.append(e)


def new_document(horizontal=False):
    d = Document()
    st = d.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(10)
    s = d.sections[0]
    s.page_width, s.page_height = (Cm(29.7), Cm(21.0)) if horizontal else (Cm(21.0), Cm(29.7))
    if horizontal:
        s.orientation = WD_ORIENT.LANDSCAPE
    s.left_margin = s.right_margin = Cm(1.8); s.top_margin = Cm(1.6); s.bottom_margin = Cm(1.5)
    s.footer_distance = Cm(0.8)
    page_footer(s)
    return d


def _field(run, instr):
    for kind, txt in (("begin", None), (None, instr), ("separate", None), (None, "1"), ("end", None)):
        if kind:
            e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), kind)
        elif txt == instr:
            e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = f" {instr} "
        else:
            e = OxmlElement("w:t"); e.text = txt
        run._r.append(e)


def page_footer(section):
    """Page footer: identification of the study and page number."""
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for txt, instr in (("BIOCRETO S.A.C. case study · School of Industrial Engineering, Universidad Continental · Page ", None),
                       (None, "PAGE"), (" of ", None), (None, "NUMPAGES")):
        r = p.add_run(txt or "")
        r.font.size = Pt(7.5); r.font.color.rgb = RGBColor(0x6B, 0x6B, 0x6B)
        if instr:
            _field(r, instr)


def header_block(d, title, rows, total_width):
    t = d.add_table(rows=1, cols=4); borders(t, BLUE, "6"); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    c = t.rows[0].cells[0].merge(t.rows[0].cells[3])
    cell(c, title, bold=True, size=13, align=WD_ALIGN_PARAGRAPH.CENTER, color="FFFFFF"); shade(c, BLUE)
    for a, b in rows:
        r = t.add_row().cells
        if b is None:
            m = r[0].merge(r[3]); cell(m, a, size=8.5)
            continue
        (k1, v1), (k2, v2) = a, b
        cell(r[0], k1, bold=True, size=8.5); shade(r[0], "E9EDF4"); cell(r[1], v1, size=8.5)
        cell(r[2], k2, bold=True, size=8.5); shade(r[2], "E9EDF4"); cell(r[3], v2, size=8.5)
    w = total_width
    widths(t, [0.15 * w, 0.37 * w, 0.15 * w, 0.33 * w])
    d.add_paragraph().paragraph_format.space_after = Pt(2)


def note(d, txt, size=8):
    p = d.add_paragraph(); p.paragraph_format.space_after = Pt(2)
    r = p.add_run(txt); r.font.size = Pt(size); r.font.color.rgb = RGBColor(0x40, 0x40, 0x40)


# ------------------------------------------------------------------ FPC
# Descriptions and remarks of the 40 FPC records
FPC_TEXT = {
    1: ('Receipt of raw materials', ''),
    2: ('Inspection of raw materials', ''),
    3: ('Unloading of raw materials', ''),
    4: ('Storage of materials', ''),
    5: ('Instruction to the mixer operator to load', 'two-way radio'),
    6: ('Parking of the mixer in the loading area', ''),
    7: ('Instruction to the front-end loader operator to start', 'two-way radio'),
    8: ('Loading of aggregates with the loader bucket', ''),
    9: ('Travel of the loader to the loading area', ''),
    10: ('Emptying of the bucket into the hopper', ''),
    11: ('Start of the mixer drum rotation', ''),
    12: ('Discharge of water and admixture into the mixer drum', 'water and admixture at 80% (annotation)'),
    13: ('Transfer of aggregates to the mixer drum', 'belt conveyor'),
    14: ('Weight check of the raw materials', 'weighing scale in the booth'),
    15: ('Opening of the silo gate', ''),
    16: ('Discharge of the cement', 'by gravity'),
    17: ('Closing of the silo gate', ''),
    18: ('Adjustment of the mix with water', 'remaining 20% of the water (annotation)'),
    19: ('Walk of the plant assistant to the office', ''),
    20: ('Handover of the delivery note', ''),
    21: ('Return to production', ''),
    22: ('Handover of the delivery note to the mixer operator', ''),
    23: ('Walk of the quality staff with their tools', ''),
    24: ('Pouring of concrete into a wheelbarrow', ''),
    25: ('Consistency check, slump test', 'company control'),
    26: ('Return of the quality staff to the laboratory', ''),
    27: ('Placement of the security seal on the mixer', ''),
    28: ('Signals to the operator to start the trip', ''),
    29: ('Trip to the construction site', ''),
    30: ('Parking at the pouring location', ''),
    31: ('Receipt of the load by the site supervisor', ''),
    32: ('Removal of the security seal', ''),
    33: ('Pouring of concrete into a wheelbarrow', ''),
    34: ('Consistency check, slump test', 'control for the construction site'),
    35: ('Discharge order', ''),
    36: ('Discharge of the product', ''),
    37: ('Cleaning of the chute at the site', 'product residue'),
    38: ('Return to the plant', ''),
    39: ('Parking of the mixer in the wash bay', ''),
    40: ('Washing of the drum', ''),
}
