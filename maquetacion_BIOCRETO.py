# -*- coding: utf-8 -*-
"""Maquetacion a dos columnas del articulo BIOCRETO (estilo revista cientifica).

Toma el .docx que genera pandoc y aplica:
- portada (titulo, autores, resumen y palabras clave) a una columna;
- cuerpo a dos columnas, con figuras y tablas estrechas al ancho de columna;
- figuras y tablas anchas a ancho completo, en bandas de una columna separadas por saltos de
  seccion continuos (Word y LibreOffice equilibran las columnas antes de cada banda);
- estilos de texto, tablas, leyendas, encabezado y numero de pagina.

La posicion de cada banda ancha se expresa como un desplazamiento (en parrafos) respecto del
lugar donde la figura o tabla aparece en el manuscrito, que es junto a su primera cita.
"""
import copy
import re

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

# ---------------------------------------------------------------- geometria (cm)
PAG_W, PAG_H = 21.0, 29.7
MARG_LR, MARG_T, MARG_B = 1.8, 2.2, 2.0
DIST_CAB, DIST_PIE = 1.1, 1.0
SEP_COL = 0.6
ANCHO_TEXTO = PAG_W - 2 * MARG_LR            # 17.4
ANCHO_COL = (ANCHO_TEXTO - SEP_COL) / 2      # 8.4
TW = 567                                     # twips por cm
EMU = 360000                                 # EMU por cm

FUENTE = "Times New Roman"
CUERPO_PT = 10
NEGRO = RGBColor(0x00, 0x00, 0x00)
GRIS = RGBColor(0x55, 0x55, 0x55)
CABECERA = "Redistribución de planta en BIOCRETO S.A.C."

# ---------------------------------------------------------------- disposicion de figuras y tablas
# Figuras: por nombre de archivo -> ("col", ancho) o ("full", ancho en cm)
FIGURAS = {
    "figP1_diagrama_flujo_programa": ("col", 8.4),
    "figP2_codigo_corelap": ("col", 8.4),
    "fig_layout_P0_C2b_pagina": ("full", 17.4),
    "fig_indicadores_clave": ("full", 17.0),
    "fig_DAP_antes_despues": ("full", 17.4),
    "fig_DAP_actual_hoja1": ("full", 13.2),
    "fig_DAP_propuesto_hoja1": ("full", 13.6),
    "fig_layout_construccion_C2b": ("full", 17.4),
    "fig01_flujo_metodologico": ("full", 16.0),
    "fig02_geometria_relativa": ("col", 7.4),
    "fig04_DOP": ("full", 13.0),
    "fig05_distribuciones_comparadas": ("full", 15.5),
    "fig06_indicadores_base": ("full", 17.0),
    "fig07_sensibilidad_IDL": ("full", 17.0),
    "fig08_sensibilidad_global": ("full", 17.0),
    "fig09_poblacion_referencia": ("full", 17.0),
    "fig10_pareto": ("full", 12.5),
    "E1_SLP_original_plan": ("full", 15.0),
}
# Tablas que caben al ancho de columna (por palabras de su leyenda); el resto va a ancho completo.
# En los anexos (una columna) todas van al ancho del texto; la lista evita ademas la pagina apaisada.
TABLAS_COLUMNA = ("Matriz relacional de partida", "Intensidades por pedido", "Indicadores clave", "Resumen del DAP",
                  "Áreas aprobadas", "Escalas y pesos", "Restricciones geométricas", "Secuencia de selección",
                  "Comprobación de restricciones", "Índices de Sobol", "Archivos del paquete", "Probabilidad de rango",
                  "Percentil de cada configuración")

ESTILOS_TEXTO = ("BodyText", "FirstParagraph")


# ================================================================ utilidades XML
def _estilo(el):
    if el.tag != qn("w:p"):
        return None
    ps = el.find(qn("w:pPr") + "/" + qn("w:pStyle"))
    return ps.get(qn("w:val")) if ps is not None else None


def _texto(el):
    return "".join(t.text or "" for t in el.iter(qn("w:t")))


def _sectpr(cols, tipo="continuous", horizontal=False):
    s = OxmlElement("w:sectPr")
    t = OxmlElement("w:type")
    t.set(qn("w:val"), tipo)
    s.append(t)
    pg = OxmlElement("w:pgSz")
    w, h = (PAG_H, PAG_W) if horizontal else (PAG_W, PAG_H)
    pg.set(qn("w:w"), str(round(w * TW)))
    pg.set(qn("w:h"), str(round(h * TW)))
    if horizontal:
        pg.set(qn("w:orient"), "landscape")
    s.append(pg)
    m = OxmlElement("w:pgMar")
    lr = 2.0 if horizontal else MARG_LR
    for k, v in (("top", MARG_T), ("right", lr), ("bottom", MARG_B), ("left", lr),
                 ("header", DIST_CAB), ("footer", DIST_PIE), ("gutter", 0)):
        m.set(qn(f"w:{k}"), str(round(v * TW)))
    s.append(m)
    c = OxmlElement("w:cols")
    c.set(qn("w:num"), str(cols))
    c.set(qn("w:space"), str(round(SEP_COL * TW)))
    s.append(c)
    return s


def _parrafo_corte(cols, tipo="continuous", horizontal=False):
    """Parrafo vacio minimo que cierra una seccion."""
    p = OxmlElement("w:p")
    ppr = OxmlElement("w:pPr")
    sp = OxmlElement("w:spacing")
    sp.set(qn("w:before"), "0")
    sp.set(qn("w:after"), "0")
    sp.set(qn("w:line"), "20")
    sp.set(qn("w:lineRule"), "exact")
    ppr.append(sp)
    rpr = OxmlElement("w:rPr")
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), "2")
    rpr.append(sz)
    ppr.append(rpr)
    ppr.append(_sectpr(cols, tipo, horizontal))
    p.append(ppr)
    return p


def _borde(padre, lado, sz, color="000000", val="single"):
    e = OxmlElement(f"w:{lado}")
    e.set(qn("w:val"), val)
    e.set(qn("w:sz"), str(sz))
    e.set(qn("w:space"), "0")
    e.set(qn("w:color"), color)
    padre.append(e)


# ================================================================ estilos
def _estilos(d):
    st = {s.style_id: s for s in d.styles}
    for sid in ("Normal", "BodyText", "FirstParagraph", "Compact", "Author", "Date", "Abstract", "Title",
                "Heading1", "Heading2", "Heading3", "TableCaption", "ImageCaption", "CaptionedFigure"):
        if sid in st:
            f = st[sid].font
            f.name = FUENTE
            f.color.rgb = NEGRO
            rpr = st[sid].element.get_or_add_rPr()
            rf = rpr.find(qn("w:rFonts"))
            if rf is None:
                rf = OxmlElement("w:rFonts")
                rpr.insert(0, rf)
            for k in ("asciiTheme", "hAnsiTheme", "cstheme", "eastAsiaTheme"):
                if rf.get(qn(f"w:{k}")) is not None:
                    del rf.attrib[qn(f"w:{k}")]
            for k in ("ascii", "hAnsi", "cs", "eastAsia"):
                rf.set(qn(f"w:{k}"), FUENTE)
    for sid in ("Normal", "BodyText", "FirstParagraph", "Compact"):
        if sid in st:
            st[sid].font.size = Pt(CUERPO_PT)
            pf = st[sid].paragraph_format
            pf.space_before, pf.space_after, pf.line_spacing = Pt(0), Pt(0), 1.0
            pf.widow_control = True
    if "BodyText" in st:
        st["BodyText"].paragraph_format.first_line_indent = Cm(0.4)
        st["BodyText"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if "FirstParagraph" in st:
        st["FirstParagraph"].paragraph_format.first_line_indent = Cm(0)
        st["FirstParagraph"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if "Compact" in st:
        st["Compact"].paragraph_format.space_after = Pt(1)
        st["Compact"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    for sid, tam, antes, despues, neg, cur in (("Title", 16, 0, 8, True, False),
                                               ("Heading1", 10.5, 9, 3.5, True, False),
                                               ("Heading2", 10, 6, 2.5, True, True),
                                               ("Heading3", 10, 5, 2, False, True)):
        if sid in st:
            f = st[sid].font
            f.size, f.bold, f.italic = Pt(tam), neg, cur
            pf = st[sid].paragraph_format
            pf.keep_with_next = True
            pf.keep_together = True
            pf.space_before, pf.space_after = Pt(antes), Pt(despues)
            pf.line_spacing = 1.0
            pf.first_line_indent = Cm(0)
            st[sid].element.get_or_add_pPr().append(OxmlElement("w:suppressAutoHyphens"))
    if "Title" in st:
        st["Title"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        st["Title"].paragraph_format.line_spacing = 1.05
        # sin borde inferior ni color del estilo por defecto de pandoc
        ppr = st["Title"].element.get_or_add_pPr()
        for b in ppr.findall(qn("w:pBdr")):
            ppr.remove(b)
    for sid in ("TableCaption", "ImageCaption"):
        if sid in st:
            f = st[sid].font
            f.size, f.italic, f.bold = Pt(8.5), False, False
            pf = st[sid].paragraph_format
            pf.line_spacing = 1.0
            pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            pf.first_line_indent = Cm(0)
            pf.keep_together = True          # una leyenda no se parte entre paginas
    if "TableCaption" in st:
        pf = st["TableCaption"].paragraph_format
        pf.keep_with_next = True
        pf.space_before, pf.space_after = Pt(8), Pt(3)
    if "ImageCaption" in st:
        pf = st["ImageCaption"].paragraph_format
        pf.space_before, pf.space_after = Pt(3), Pt(9)
    if "CaptionedFigure" in st:
        pf = st["CaptionedFigure"].paragraph_format
        pf.keep_with_next = True
        pf.space_before, pf.space_after = Pt(6), Pt(0)
        pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pf.first_line_indent = Cm(0)
    # idioma (separacion silabica en espanol)
    estilos_el = d.styles.element
    for lang in estilos_el.iter(qn("w:lang")):
        lang.set(qn("w:val"), "es-PE")


def _numeracion(d):
    """Sangria de listas reducida para columnas estrechas."""
    try:
        num = d.part.numbering_part.element
    except Exception:  # noqa: BLE001
        return
    for lvl in num.iter(qn("w:lvl")):
        nivel = int(lvl.get(qn("w:ilvl")))
        ind = lvl.find(qn("w:pPr") + "/" + qn("w:ind"))
        if ind is not None:
            ind.set(qn("w:left"), str(340 + 340 * nivel))
            ind.set(qn("w:hanging"), "340")


def _separacion_silabica(d):
    s = d.settings.element
    for k in ("autoHyphenation", "consecutiveHyphenLimit", "hyphenationZone"):
        for el in s.findall(qn(f"w:{k}")):
            s.remove(el)
    nuevos = [OxmlElement("w:autoHyphenation"), OxmlElement("w:consecutiveHyphenLimit"),
              OxmlElement("w:hyphenationZone")]
    nuevos[1].set(qn("w:val"), "2")
    nuevos[2].set(qn("w:val"), "284")
    # orden del esquema de settings.xml: justo despues de defaultTabStop
    ancla = s.find(qn("w:defaultTabStop"))
    for el in reversed(nuevos):
        if ancla is not None:
            ancla.addnext(el)
        else:
            s.insert(0, el)


# Orden de los hijos segun el esquema de WordprocessingML (Word rechaza a veces el desorden)
_ORDEN = {
    "pPr": "pStyle keepNext keepLines pageBreakBefore framePr widowControl numPr suppressLineNumbers pBdr shd "
           "tabs suppressAutoHyphens kinsoku wordWrap overflowPunct topLinePunct autoSpaceDE autoSpaceDN bidi "
           "adjustRightInd snapToGrid spacing ind contextualSpacing mirrorIndents suppressOverlap jc "
           "textDirection textAlignment textboxTightWrap outlineLvl divId cnfStyle rPr sectPr pPrChange",
    "rPr": "ins del moveFrom moveTo rStyle rFonts b bCs i iCs caps smallCaps strike dstrike outline shadow "
           "emboss imprint noProof snapToGrid vanish webHidden color spacing w kern position sz szCs highlight u "
           "effect bdr shd fitText vertAlign rtl cs em lang eastAsianLayout specVanish oMath rPrChange",
    "tblPr": "tblStyle tblpPr tblOverlap bidiVisual tblStyleRowBandSize tblStyleColBandSize tblW jc "
             "tblCellSpacing tblInd tblBorders shd tblLayout tblCellMar tblLook tblCaption tblDescription "
             "tblPrChange",
    "tcPr": "cnfStyle tcW gridSpan hMerge vMerge tcBorders shd noWrap tcMar textDirection tcFitText vAlign "
            "hideMark headers cellIns cellDel cellMerge tcPrChange",
    "sectPr": "headerReference footerReference footnotePr endnotePr type pgSz pgMar paperSrc pgBorders "
              "lnNumType pgNumType cols formProt vAlign noEndnote titlePg textDirection bidi rtlGutter docGrid "
              "printerSettings sectPrChange",
}
_ORDEN = {k: {n: i for i, n in enumerate(v.split())} for k, v in _ORDEN.items()}
_REPETIBLES = {"headerReference", "footerReference"}


def _ordenar_xml(raiz):
    """Ordena (y deja sin duplicados) los hijos de pPr, rPr, tblPr, tcPr y sectPr."""
    for padre_local, orden in _ORDEN.items():
        for padre in raiz.iter(qn(f"w:{padre_local}")):
            hijos = list(padre)
            vistos, quedan = {}, []
            for h in reversed(hijos):                 # ante un duplicado queda el ultimo agregado
                local = h.tag.split("}")[-1]
                if local in vistos and local not in _REPETIBLES:
                    for k, v in h.attrib.items():     # conserva los atributos que el ultimo no fija
                        if k not in vistos[local].attrib:
                            vistos[local].set(k, v)
                    continue
                vistos[local] = h
                quedan.append(h)
            quedan.reverse()
            quedan.sort(key=lambda h: orden.get(h.tag.split("}")[-1], len(orden)))
            if quedan != hijos:
                for h in hijos:
                    padre.remove(h)
                for h in quedan:
                    padre.append(h)


# ================================================================ figuras y tablas
def _redimensionar_figura(p_el, ancho_cm):
    ext = p_el.find(".//" + qn("wp:extent"))
    if ext is None:
        return
    cx, cy = int(ext.get("cx")), int(ext.get("cy"))
    nx = int(ancho_cm * EMU)
    ny = int(cy * nx / cx)
    ext.set("cx", str(nx))
    ext.set("cy", str(ny))
    for e in p_el.iter(qn("a:ext")):
        if e.get("cx") is not None:
            e.set("cx", str(nx))
            e.set("cy", str(ny))


def _em(palabra):
    """Ancho aproximado de una palabra en Times New Roman, en em."""
    total = 0.0
    for ch in palabra:
        if ch.isupper():
            total += 0.70
        elif ch.isdigit() or ch in "–−*_#":
            total += 0.50
        elif ch in ".,;:'()[]/|!lijtf ":
            total += 0.30
        elif ch in "mwMW":
            total += 0.75
        else:
            total += 0.46
    return total


def _anchos_tabla(tbl_el, total_cm, tam_pt):
    """Anchos de columna segun contenido (palabra mas larga y longitud), escalados al total."""
    filas = tbl_el.findall(qn("w:tr"))
    n = len(tbl_el.find(qn("w:tblGrid")).findall(qn("w:gridCol")))
    largo, palabra = [0] * n, [0.0] * n
    for i, f in enumerate(filas):
        negrita = 1.07 if i == 0 else 1.0               # la fila de encabezado va en negrita
        for j, c in enumerate(f.findall(qn("w:tc"))[:n]):
            t = _texto(c).strip()
            largo[j] = max(largo[j], min(len(t), 70))
            palabra[j] = max([palabra[j]] + [_em(w) * negrita for w in t.split()])
    pad = 0.22                        # margenes de celda (0.16 cm) y holgura
    minw = [pw * tam_pt * 0.03528 + pad for pw in palabra]
    necesario = sum(minw)
    if sum(minw) > total_cm:
        minw = [x * total_cm / sum(minw) for x in minw]
    resto = total_cm - sum(minw)
    peso = [max(l ** 0.5 - pw ** 0.5, 0.15) for l, pw in zip(largo, palabra)]
    w = [m + resto * p / sum(peso) for m, p in zip(minw, peso)]
    tblPr = tbl_el.find(qn("w:tblPr"))
    for el in tblPr.findall(qn("w:tblW")) + tblPr.findall(qn("w:tblLayout")):
        tblPr.remove(el)
    tw = OxmlElement("w:tblW")
    tw.set(qn("w:w"), str(int(total_cm * TW)))
    tw.set(qn("w:type"), "dxa")
    tblPr.append(tw)
    lay = OxmlElement("w:tblLayout")
    lay.set(qn("w:type"), "fixed")
    tblPr.append(lay)
    for j, gc in enumerate(tbl_el.find(qn("w:tblGrid")).findall(qn("w:gridCol"))):
        gc.set(qn("w:w"), str(int(w[j] * TW)))
    for f in filas:
        for j, c in enumerate(f.findall(qn("w:tc"))[:n]):
            tcPr = c.find(qn("w:tcPr"))
            if tcPr is None:
                tcPr = OxmlElement("w:tcPr")
                c.insert(0, tcPr)
            for el in tcPr.findall(qn("w:tcW")):
                tcPr.remove(el)
            tcw = OxmlElement("w:tcW")
            tcw.set(qn("w:w"), str(int(w[j] * TW)))
            tcw.set(qn("w:type"), "dxa")
            tcPr.insert(0, tcw)
    return necesario


def _formatear_tabla(tbl_el, total_cm):
    n = len(tbl_el.find(qn("w:tblGrid")).findall(qn("w:gridCol")))
    tam = 7.5 if (n >= 8 or total_cm < 10) else 8
    if _anchos_tabla(tbl_el, total_cm, tam) > total_cm:
        tam = 7                       # si alguna palabra no cabe entera, cuerpo menor
    tblPr = tbl_el.find(qn("w:tblPr"))
    for el in tblPr.findall(qn("w:tblBorders")) + tblPr.findall(qn("w:tblCellMar")) + tblPr.findall(qn("w:jc")):
        tblPr.remove(el)
    jc = OxmlElement("w:jc")
    jc.set(qn("w:val"), "center")
    tblPr.append(jc)
    b = OxmlElement("w:tblBorders")
    _borde(b, "top", 8)
    _borde(b, "bottom", 8)
    _borde(b, "insideH", 2, "BFBFBF")
    tblPr.append(b)
    mar = OxmlElement("w:tblCellMar")
    for lado, v in (("top", 17), ("bottom", 17), ("left", 45), ("right", 45)):
        e = OxmlElement(f"w:{lado}")
        e.set(qn("w:w"), str(v))
        e.set(qn("w:type"), "dxa")
        mar.append(e)
    tblPr.append(mar)
    _anchos_tabla(tbl_el, total_cm, tam)
    filas = tbl_el.findall(qn("w:tr"))
    corta = len(filas) <= 30
    for i, fila in enumerate(filas):
        trPr = fila.find(qn("w:trPr"))
        if trPr is None:
            trPr = OxmlElement("w:trPr")
            fila.insert(0, trPr)
        trPr.append(OxmlElement("w:cantSplit"))
        if i == 0:
            trPr.append(OxmlElement("w:tblHeader"))
        for c in fila.findall(qn("w:tc")):
            tcPr = c.find(qn("w:tcPr"))
            if i == 0:
                bd = OxmlElement("w:tcBorders")
                _borde(bd, "bottom", 6)
                tcPr.append(bd)
            for p in c.findall(qn("w:p")):
                ppr = p.find(qn("w:pPr"))
                if ppr is None:
                    ppr = OxmlElement("w:pPr")
                    p.insert(0, ppr)
                for el in ppr.findall(qn("w:spacing")) + ppr.findall(qn("w:keepNext")) + ppr.findall(qn("w:ind")):
                    ppr.remove(el)
                if corta and i < len(filas) - 1:
                    ppr.append(OxmlElement("w:keepNext"))
                sp = OxmlElement("w:spacing")
                sp.set(qn("w:before"), "0")
                sp.set(qn("w:after"), "0")
                sp.set(qn("w:line"), "228")
                sp.set(qn("w:lineRule"), "auto")
                ppr.append(sp)
                ind = OxmlElement("w:ind")
                ind.set(qn("w:firstLine"), "0")
                ppr.append(ind)
                ppr.append(OxmlElement("w:suppressAutoHyphens"))
                for r in p.iter(qn("w:r")):
                    rpr = r.find(qn("w:rPr"))
                    if rpr is None:
                        rpr = OxmlElement("w:rPr")
                        r.insert(0, rpr)
                    for el in rpr.findall(qn("w:sz")) + rpr.findall(qn("w:szCs")):
                        rpr.remove(el)
                    for k in ("w:sz", "w:szCs"):
                        e = OxmlElement(k)
                        e.set(qn("w:val"), str(int(tam * 2)))
                        rpr.append(e)
                    if i == 0 and rpr.find(qn("w:b")) is None:
                        rpr.append(OxmlElement("w:b"))
    # espacio antes del parrafo que sigue a la tabla
    return tam


def _rotulo_negrita(p_el):
    """'Tabla N.' / 'Figura N.' en negrita al inicio de la leyenda."""
    rs = p_el.findall(qn("w:r"))
    if not rs:
        return
    t = rs[0].find(qn("w:t"))
    if t is None or not t.text:
        return
    m = re.match(r"^((?:Tabla|Figura) [A-Z]?\d+\.)", t.text)
    if not m:
        return
    et = m.group(1)
    resto = t.text[len(et):]
    r2 = copy.deepcopy(rs[0])
    t.text = et
    t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    rpr = rs[0].find(qn("w:rPr"))
    if rpr is None:
        rpr = OxmlElement("w:rPr")
        rs[0].insert(0, rpr)
    rpr.append(OxmlElement("w:b"))
    r2.find(qn("w:t")).text = resto
    r2.find(qn("w:t")).set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    rs[0].addnext(r2)


# ================================================================ estructura
class Flotante:
    def __init__(self, ident, clase, elementos, ancho, horizontal=False):
        self.ident, self.clase, self.elementos, self.ancho, self.horizontal = ident, clase, elementos, ancho, horizontal
        self.hueco = None       # elemento del flujo tras el que aparece en el manuscrito


def _detectar_flotantes(hijos):
    flot = []
    i = 0
    while i < len(hijos):
        el = hijos[i]
        es = _estilo(el)
        if es == "CaptionedFigure":
            cap = hijos[i + 1] if i + 1 < len(hijos) and _estilo(hijos[i + 1]) == "ImageCaption" else None
            descr = el.find(".//" + qn("pic:cNvPr"))
            archivo = (descr.get("descr") if descr is not None else "") or ""
            base = re.sub(r"^.*/|\.png$", "", archivo)
            clase, ancho = FIGURAS.get(base, ("full", 16.0))
            m = re.match(r"^(Figura [A-Z]?\d+)\.", _texto(cap) if cap is not None else "")
            ident = m.group(1) if m else base
            elems = [el] + ([cap] if cap is not None else [])
            flot.append(Flotante(ident, clase, elems, ancho))
            i += len(elems)
            continue
        if es == "TableCaption" and i + 1 < len(hijos) and hijos[i + 1].tag == qn("w:tbl"):
            texto = _texto(el)
            tbl = hijos[i + 1]
            elems = [el, tbl]
            j = i + 2
            if j < len(hijos) and hijos[j].tag == qn("w:p") and _texto(hijos[j]).startswith("Nota:"):
                elems.append(hijos[j])
            ncol = len(tbl.find(qn("w:tblGrid")).findall(qn("w:gridCol")))
            col = any(k in texto for k in TABLAS_COLUMNA)
            horizontal = ncol >= 11 and not col
            m = re.match(r"^(Tabla [A-Z]?\d+)\.", texto)
            flot.append(Flotante(m.group(1) if m else texto[:20], "col" if col else "full", elems,
                                 ANCHO_COL if col else (PAG_H - 4.0 if horizontal else ANCHO_TEXTO), horizontal))
            i += len(elems)
            continue
        i += 1
    return flot


def _es_hueco(el):
    """Elementos tras los cuales puede insertarse una banda de ancho completo."""
    es = _estilo(el)
    if es in ESTILOS_TEXTO:
        return True
    if es == "ImageCaption":
        return True
    if el.tag == qn("w:p") and _texto(el).startswith("Nota:"):
        return True
    if el.tag == qn("w:tbl"):
        return True
    return False


def _formato_nota(el):
    ppr = el.find(qn("w:pPr"))
    if ppr is None:
        ppr = OxmlElement("w:pPr")
        el.insert(0, ppr)
    for x in ppr.findall(qn("w:ind")) + ppr.findall(qn("w:spacing")):
        ppr.remove(x)
    sp = OxmlElement("w:spacing")
    sp.set(qn("w:before"), "50")
    sp.set(qn("w:after"), "100")
    ppr.append(sp)
    ind = OxmlElement("w:ind")
    ind.set(qn("w:firstLine"), "0")
    ppr.append(ind)
    ppr.append(OxmlElement("w:keepLines"))
    for r in el.iter(qn("w:r")):
        rpr = r.find(qn("w:rPr"))
        if rpr is None:
            rpr = OxmlElement("w:rPr")
            r.insert(0, rpr)
        for k in ("w:sz", "w:szCs"):
            e = OxmlElement(k)
            e.set(qn("w:val"), "16")
            rpr.append(e)


def _espacio_antes(el, twips):
    ppr = el.find(qn("w:pPr"))
    if ppr is None:
        ppr = OxmlElement("w:pPr")
        el.insert(0, ppr)
    sp = ppr.find(qn("w:spacing"))
    if sp is None:
        sp = OxmlElement("w:spacing")
        ppr.append(sp)
    sp.set(qn("w:before"), str(twips))


def _keep_next(p):
    ppr = p.find(qn("w:pPr"))
    if ppr is None:
        ppr = OxmlElement("w:pPr")
        p.insert(0, ppr)
    if ppr.find(qn("w:keepNext")) is None:
        ppr.append(OxmlElement("w:keepNext"))


def _mantener_unida(elems):
    """Una banda no se parte entre paginas: LibreOffice superpone el texto siguiente cuando una
    seccion de una columna continua en la pagina siguiente."""
    for e in elems[:-1]:
        if e.tag == qn("w:p"):
            _keep_next(e)
        elif e.tag == qn("w:tbl"):
            for p in e.iter(qn("w:p")):
                _keep_next(p)


def maquetar(docx_in, docx_out, desplazamientos=None, informe=None):
    """Aplica la maquetacion. desplazamientos: {ident: k} mueve la banda k huecos (parrafos)
    respecto de su posicion en el manuscrito (negativo: antes; positivo: despues)."""
    desplazamientos = desplazamientos or {}
    d = Document(docx_in)
    _estilos(d)
    _numeracion(d)
    _separacion_silabica(d)
    body = d.element.body
    sect_final = body.find(qn("w:sectPr"))
    hijos = [h for h in body if h is not sect_final]

    # --- regiones: portada | cuerpo a dos columnas | anexos a una columna
    fin_portada = max(k for k, h in enumerate(hijos)
                      if h.tag == qn("w:p") and _texto(h).startswith(("Palabras clave", "Keywords")))
    ini_anexos = next((k for k, h in enumerate(hijos)
                       if _estilo(h) == "Heading1" and _texto(h).startswith("Anexo")), len(hijos))
    _portada(d, hijos[:fin_portada + 1])
    _referencias(hijos)

    # --- figuras y tablas
    flot = _detectar_flotantes(hijos)
    interior = {id(e) for f in flot for e in f.elementos[:-1]}    # una banda no parte otro flotante
    for f in flot:
        en_anexo = hijos.index(f.elementos[0]) >= ini_anexos
        if en_anexo:
            f.clase = "anexo"
            if f.elementos[0].find(".//" + qn("w:drawing")) is not None:
                f.ancho = min(f.ancho, ANCHO_TEXTO)
            else:
                f.ancho = (PAG_H - 4.0) if f.horizontal else ANCHO_TEXTO
        for el in f.elementos:
            es = _estilo(el)
            if es in ("TableCaption", "ImageCaption"):
                _rotulo_negrita(el)
            if es == "CaptionedFigure":
                _redimensionar_figura(el, f.ancho)
            if el.tag == qn("w:tbl"):
                _formatear_tabla(el, ANCHO_COL if f.clase == "col" else f.ancho)
            if el.tag == qn("w:p") and _texto(el).startswith("Nota:"):
                _formato_nota(el)
        # leyenda, tabla y nota de una tabla de columna no se separan
        if f.clase == "col" and all(len(e.findall(qn("w:tr"))) <= 30 for e in f.elementos if e.tag == qn("w:tbl")):
            _mantener_unida(f.elementos)
        # el parrafo que sigue a una tabla sin nota recibe algo de aire
        ult = f.elementos[-1]
        if ult.tag == qn("w:tbl"):
            sig = ult.getnext()
            while sig is not None and sig.tag != qn("w:p"):
                sig = sig.getnext()
            if sig is not None and _estilo(sig) in ESTILOS_TEXTO:
                _espacio_antes(sig, 140)
    # parrafos con imagen sin leyenda (ecuaciones como imagen en la version PDF): centrados
    for h in hijos:
        if h.tag == qn("w:p") and _estilo(h) in ESTILOS_TEXTO and h.find(".//" + qn("w:drawing")) is not None \
                and not _texto(h).strip():
            ppr = h.find(qn("w:pPr"))
            jc = OxmlElement("w:jc")
            jc.set(qn("w:val"), "center")
            ppr.append(jc)
            ind = OxmlElement("w:ind")
            ind.set(qn("w:firstLine"), "0")
            ppr.append(ind)
            sp_el = OxmlElement("w:spacing")
            sp_el.set(qn("w:before"), "50")
            sp_el.set(qn("w:after"), "50")
            ppr.append(sp_el)

    # --- bandas de ancho completo dentro del cuerpo
    anchas = [f for f in flot if f.clase == "full"]
    quitar = {id(e) for f in anchas for e in f.elementos}
    for f in anchas:
        k = hijos.index(f.elementos[0]) - 1
        while k >= 0 and (id(hijos[k]) in quitar or id(hijos[k]) in interior or not _es_hueco(hijos[k])):
            k -= 1
        f.hueco = hijos[k]
    flujo = [h for h in hijos[:ini_anexos] if id(h) not in quitar]
    huecos = [h for h in flujo[fin_portada + 1:] if _es_hueco(h) and id(h) not in interior]
    # una tabla (o figura) ancha no salta sobre una tabla (o figura) de columna: se conserva la numeracion
    pos_hueco = {id(h): i for i, h in enumerate(huecos)}
    anclas = {"Tabla": [], "Figura": []}
    for f in flot:
        if f.clase == "col" and id(f.elementos[-1]) in pos_hueco:
            anclas[f.ident.split()[0]].append(pos_hueco[id(f.elementos[-1])])

    def _previos(tipo, i):
        return sum(1 for a in anclas.get(tipo, []) if a <= i)
    # una banda no sale de su seccion (encabezado de nivel 1) ni se adelanta a la anterior
    apartado, c = {}, 0
    for h in flujo:
        if _estilo(h) == "Heading1":
            c += 1
        apartado[id(h)] = c
    for f in anchas:
        for el in f.elementos:
            el.getparent().remove(el)
    destino = {}
    previo = -1
    for f in anchas:
        i0 = huecos.index(f.hueco)
        i1 = max(0, min(len(huecos) - 1, i0 + desplazamientos.get(f.ident, 0)))
        tipo = f.ident.split()[0]
        while apartado[id(huecos[i1])] != apartado[id(f.hueco)] or _previos(tipo, i1) != _previos(tipo, i0):
            i1 += -1 if i1 > i0 else 1
        i1 = max(i1, previo)
        previo = i1
        f.destino = i1
        destino.setdefault(i1, []).append(f)
    for i1 in sorted(destino, reverse=True):
        grupo = destino[i1]
        _mantener_unida([e for f in grupo for e in f.elementos])
        corte_antes = _parrafo_corte(2)
        huecos[i1].addnext(corte_antes)
        prev = corte_antes
        for e in [e for f in grupo for e in f.elementos]:
            prev.addnext(e)
            prev = e
        prev.addnext(_parrafo_corte(1))
        if informe is not None:
            informe.append((i1, [f.ident for f in grupo]))

    # --- secciones
    hijos[fin_portada].addnext(_parrafo_corte(1))
    if ini_anexos < len(hijos):
        # salto continuo (las columnas de las referencias quedan equilibradas) y anexos en pagina nueva
        hijos[ini_anexos].addprevious(_parrafo_corte(2))
        ppr_anx = hijos[ini_anexos].find(qn("w:pPr"))
        ppr_anx.append(OxmlElement("w:pageBreakBefore"))
        for h in hijos[ini_anexos:]:
            if _estilo(h) == "Heading1" and _texto(h).startswith("Anexo D."):
                h.find(qn("w:pPr")).append(OxmlElement("w:pageBreakBefore"))
        # tablas apaisadas en anexos: seccion horizontal propia
        for f in flot:
            if f.clase == "anexo" and f.horizontal:
                cab = f.elementos[0]
                k = hijos.index(cab) - 1
                while k > ini_anexos and _estilo(hijos[k]) != "Heading1":
                    k -= 1
                hijos[k].addprevious(_parrafo_corte(1, "nextPage"))
                f.elementos[-1].addnext(_parrafo_corte(1, "nextPage", horizontal=True))
        tipo_final, cols_final = "continuous", 1
    else:
        tipo_final, cols_final = "continuous", 2
    for el in list(sect_final):
        if el.tag in (qn("w:cols"), qn("w:pgSz"), qn("w:pgMar"), qn("w:type")):
            sect_final.remove(el)
    for el in list(_sectpr(cols_final, tipo_final)):
        sect_final.append(el)
    _cabecera_pie(d)
    _propiedades(d)
    _ordenar_xml(d.element)
    _ordenar_xml(d.styles.element)
    for sec in d.sections:
        for hf in (sec.header, sec.footer, sec.first_page_header, sec.first_page_footer):
            if not hf.is_linked_to_previous:
                _ordenar_xml(hf._element)
    d.save(docx_out)
    return [f.ident for f in anchas]


def _portada(d, elems):
    for el in elems:
        es = _estilo(el)
        txt = _texto(el)
        ppr = el.find(qn("w:pPr"))
        if ppr is None:
            continue
        if es == "Author":
            for x in ppr.findall(qn("w:jc")) + ppr.findall(qn("w:spacing")):
                ppr.remove(x)
            jc = OxmlElement("w:jc")
            jc.set(qn("w:val"), "center")
            ppr.append(jc)
            sp = OxmlElement("w:spacing")
            sp.set(qn("w:before"), "0")
            sp.set(qn("w:after"), "0")
            ppr.append(sp)
            for r in el.iter(qn("w:r")):
                rpr = r.find(qn("w:rPr"))
                if rpr is None:
                    rpr = OxmlElement("w:rPr")
                    r.insert(0, rpr)
                e = OxmlElement("w:sz")
                e.set(qn("w:val"), "22")
                rpr.append(e)
        elif txt.startswith("Ingeniería Industrial") or txt.startswith("Manuscrito base"):
            jc = OxmlElement("w:jc")
            jc.set(qn("w:val"), "center")
            ppr.append(jc)
            ind = OxmlElement("w:ind")
            ind.set(qn("w:firstLine"), "0")
            ppr.append(ind)
            sp = OxmlElement("w:spacing")
            sp.set(qn("w:before"), "120" if txt.startswith("Ingeniería") else "40")
            sp.set(qn("w:after"), "0")
            ppr.append(sp)
            for r in el.iter(qn("w:r")):
                rpr = r.find(qn("w:rPr"))
                if rpr is None:
                    rpr = OxmlElement("w:rPr")
                    r.insert(0, rpr)
                e = OxmlElement("w:sz")
                e.set(qn("w:val"), "18")
                rpr.append(e)
                if txt.startswith("Ingeniería"):
                    rpr.append(OxmlElement("w:i"))
                c = OxmlElement("w:color")
                c.set(qn("w:val"), "404040")
                rpr.append(c)
        elif es == "Heading1" and txt.strip() == "Resumen":
            for x in ppr.findall(qn("w:spacing")):
                ppr.remove(x)
            bd = OxmlElement("w:pBdr")
            _borde(bd, "top", 6, "000000")
            ppr.append(bd)
            sp = OxmlElement("w:spacing")
            sp.set(qn("w:before"), "360")
            sp.set(qn("w:after"), "60")
            ppr.append(sp)
        elif es in ESTILOS_TEXTO or es == "Abstract":
            # resumen y palabras clave
            for x in ppr.findall(qn("w:ind")):
                ppr.remove(x)
            ind = OxmlElement("w:ind")
            ind.set(qn("w:firstLine"), "0")
            ppr.append(ind)
            jc = OxmlElement("w:jc")
            jc.set(qn("w:val"), "both")
            ppr.append(jc)
            if txt.startswith("Keywords"):
                bd = OxmlElement("w:pBdr")
                _borde(bd, "bottom", 6, "000000", "single")
                ppr.append(bd)
                sp = OxmlElement("w:spacing")
                sp.set(qn("w:before"), "80")
                sp.set(qn("w:after"), "240")
                ppr.append(sp)
            for r in el.iter(qn("w:r")):
                rpr = r.find(qn("w:rPr"))
                if rpr is None:
                    rpr = OxmlElement("w:rPr")
                    r.insert(0, rpr)
                for k in ("w:sz", "w:szCs"):
                    e = OxmlElement(k)
                    e.set(qn("w:val"), "19")
                    rpr.append(e)


def _referencias(hijos):
    dentro = False
    for h in hijos:
        es = _estilo(h)
        if es == "Heading1":
            dentro = _texto(h).strip() == "Referencias"
            continue
        if dentro and h.tag == qn("w:p"):
            ppr = h.find(qn("w:pPr"))
            sp = OxmlElement("w:spacing")
            sp.set(qn("w:after"), "30")
            ppr.append(sp)
            jc = OxmlElement("w:jc")
            jc.set(qn("w:val"), "left")
            ppr.append(jc)
            for r in h.iter(qn("w:r")):
                rpr = r.find(qn("w:rPr"))
                if rpr is None:
                    rpr = OxmlElement("w:rPr")
                    r.insert(0, rpr)
                for k in ("w:sz", "w:szCs"):
                    e = OxmlElement(k)
                    e.set(qn("w:val"), "16")
                    rpr.append(e)


def _campo(run_el, instr):
    for tipo, texto in (("begin", None), (None, instr), ("separate", None), (None, "1"), ("end", None)):
        if tipo:
            e = OxmlElement("w:fldChar")
            e.set(qn("w:fldCharType"), tipo)
        elif texto == instr:
            e = OxmlElement("w:instrText")
            e.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
            e.text = f" {instr} "
        else:
            e = OxmlElement("w:t")
            e.text = texto
        run_el.append(e)


def _cabecera_pie(d):
    s0 = d.sections[0]
    s0.different_first_page_header_footer = True
    hp = s0.header.paragraphs[0]
    hp.text = ""
    r = hp.add_run(CABECERA)
    r.font.size, r.font.color.rgb, r.font.name, r.font.italic = Pt(8), GRIS, FUENTE, True
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    ppr = hp._p.get_or_add_pPr()
    bd = OxmlElement("w:pBdr")
    _borde(bd, "bottom", 4, "808080")
    ppr.append(bd)
    for pie in (s0.footer, s0.first_page_footer):
        fp = pie.paragraphs[0]
        fp.text = ""
        fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = fp.add_run()
        r.font.size, r.font.name = Pt(9), FUENTE
        _campo(r._r, "PAGE")
    fh = s0.first_page_header.paragraphs[0]
    fh.text = ""
    for sec in d.sections[1:]:
        sec.header.is_linked_to_previous = True
        sec.footer.is_linked_to_previous = True
        sec.first_page_header.is_linked_to_previous = True
        sec.first_page_footer.is_linked_to_previous = True


def _propiedades(d):
    cp = d.core_properties
    cp.title = "Optimization of the Facility Layout Problem (FLP) via Constructive Algorithms in Python: A Case Study at BIOCRETO S.A.C."
    cp.author = "Richard Hernan Vergara Olaya; Anjeli Ariana Herquinio Yaranga; Rodolfo Antonio Chávez Castillo"
    cp.language = "es-PE"
    cp.subject = "Distribución de planta; SLP; CORELAP; IDL"
