# -*- coding: utf-8 -*-
"""Documentos de evidencia en formato presentable (no cambian datos): DAP, DOP y boceto de la distribucion actual.
Ejecutar despues de construir_articulo_BIOCRETO.py:  python evidencia_BIOCRETO.py  (requiere LibreOffice para los PDF)
"""
import os, re, subprocess
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
import modelo_corelap_BIOCRETO as M

AQUI = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(AQUI, "evidencia")
os.makedirs(OUT, exist_ok=True)
AZUL = "1C2B4A"
AUTORES = "Richard Hernan Vergara Olaya, Anjeli Ariana Herquinio Yaranga, Rodolfo Antonio Chávez Castillo"


def sombra(c, color):
    tcPr = c._tc.get_or_add_tcPr()
    s = OxmlElement("w:shd"); s.set(qn("w:val"), "clear"); s.set(qn("w:color"), "auto"); s.set(qn("w:fill"), color)
    tcPr.append(s)


def bordes(tabla, color="8A8A8A", sz="4"):
    tblPr = tabla._tbl.tblPr
    b = OxmlElement("w:tblBorders")
    for k in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{k}"); e.set(qn("w:val"), "single"); e.set(qn("w:sz"), sz); e.set(qn("w:space"), "0"); e.set(qn("w:color"), color)
        b.append(e)
    tblPr.append(b)


def celda(c, txt, bold=False, size=8.5, align=None, color=None, font=None):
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


def anchos(tabla, cm):
    tabla.autofit = False
    tblPr = tabla._tbl.tblPr
    lay = OxmlElement("w:tblLayout"); lay.set(qn("w:type"), "fixed"); tblPr.append(lay)
    for g, w in zip(tabla._tbl.tblGrid.findall(qn("w:gridCol")), cm):
        g.set(qn("w:w"), str(int(w * 567)))
    for row in tabla.rows:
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


def repetir_cabecera(row):
    trPr = row._tr.get_or_add_trPr(); e = OxmlElement("w:tblHeader"); e.set(qn("w:val"), "true"); trPr.append(e)


def nuevo(horizontal=False):
    d = Document()
    st = d.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(10)
    s = d.sections[0]
    s.page_width, s.page_height = (Cm(29.7), Cm(21.0)) if horizontal else (Cm(21.0), Cm(29.7))
    if horizontal:
        s.orientation = WD_ORIENT.LANDSCAPE
    s.left_margin = s.right_margin = Cm(1.8); s.top_margin = Cm(1.6); s.bottom_margin = Cm(1.5)
    s.footer_distance = Cm(0.8)
    pie(s)
    return d


def _campo(run, instr):
    for tipo, txt in (("begin", None), (None, instr), ("separate", None), (None, "1"), ("end", None)):
        if tipo:
            e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), tipo)
        elif txt == instr:
            e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = f" {instr} "
        else:
            e = OxmlElement("w:t"); e.text = txt
        run._r.append(e)


def pie(seccion):
    """Pie de pagina: identificacion del estudio y numero de pagina."""
    p = seccion.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for txt, instr in (("Estudio de caso BIOCRETO S.A.C. · Ingeniería Industrial, Universidad Continental · Página ", None),
                       (None, "PAGE"), (" de ", None), (None, "NUMPAGES")):
        r = p.add_run(txt or "")
        r.font.size = Pt(7.5); r.font.color.rgb = RGBColor(0x6B, 0x6B, 0x6B)
        if instr:
            _campo(r, instr)


def cabecera(d, titulo, filas, ancho_total):
    t = d.add_table(rows=1, cols=4); bordes(t, AZUL, "6"); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    c = t.rows[0].cells[0].merge(t.rows[0].cells[3])
    celda(c, titulo, bold=True, size=13, align=WD_ALIGN_PARAGRAPH.CENTER, color="FFFFFF"); sombra(c, AZUL)
    for a, b in filas:
        r = t.add_row().cells
        if b is None:
            m = r[0].merge(r[3]); celda(m, a, size=8.5)
            continue
        (k1, v1), (k2, v2) = a, b
        celda(r[0], k1, bold=True, size=8.5); sombra(r[0], "E9EDF4"); celda(r[1], v1, size=8.5)
        celda(r[2], k2, bold=True, size=8.5); sombra(r[2], "E9EDF4"); celda(r[3], v2, size=8.5)
    w = ancho_total
    anchos(t, [0.15 * w, 0.37 * w, 0.15 * w, 0.33 * w])
    d.add_paragraph().paragraph_format.space_after = Pt(2)


def nota(d, txt, size=8):
    p = d.add_paragraph(); p.paragraph_format.space_after = Pt(2)
    r = p.add_run(txt); r.font.size = Pt(size); r.font.color.rgb = RGBColor(0x40, 0x40, 0x40)


def a_pdf(path):
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", OUT, path], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


# ------------------------------------------------------------------ DAP
# Descripciones (ortografia normalizada) y observaciones de los 40 registros del DAP
TEXTO_DAP = {
    1: ('Recepción de materias primas', ''),
    2: ('Inspección de materias primas', ''),
    3: ('Descarga de materias primas', ''),
    4: ('Almacenamiento de materias', ''),
    5: ('Orden al operador de mixer para la carga', 'radiocomunicador'),
    6: ('Estacionamiento de mixer en zona de carga', ''),
    7: ('Orden al operador de cargador frontal para el inicio', 'radiocomunicador'),
    8: ('Carga de agregados con el cucharón del cargador', ''),
    9: ('Traslado del cargador a zona de cargado', ''),
    10: ('Vaciado del contenido del cucharón hacia la tolva', ''),
    11: ('Encendido de revolución de cuba de mixer', ''),
    12: ('Vaciado de agua y aditivo a cuba de mixer', 'agua y aditivo al 80 % (anotación)'),
    13: ('Traslado de agregados a la cuba del mixer', 'faja'),
    14: ('Control de peso de las materias primas', 'balanza en caseta'),
    15: ('Apertura de compuerta de los silos', ''),
    16: ('Descarga del cemento', 'por gravedad'),
    17: ('Cierre de compuerta de los silos', ''),
    18: ('Regulación de la mezcla con agua', '20 % de agua restante (anotación)'),
    19: ('Traslado del ayudante de planta a oficina', ''),
    20: ('Entrega de guía', ''),
    21: ('Retorno hacia producción', ''),
    22: ('Entrega de guía al operador de mixer', ''),
    23: ('Traslado del personal de calidad con herramientas', ''),
    24: ('Vaciado de concreto a carretilla', ''),
    25: ('Verificación de asentamiento, ensayo slump', 'control de la empresa'),
    26: ('Retorno del personal de calidad al laboratorio', ''),
    27: ('Colocación del precinto de seguridad al mixer', ''),
    28: ('Señales al operador para iniciar su recorrido', ''),
    29: ('Traslado a obra', ''),
    30: ('Estacionamiento en el lugar del vaciado', ''),
    31: ('Recepción de carga por el encargado de obra', ''),
    32: ('Retiro del precinto de seguridad', ''),
    33: ('Vaciado de concreto a carretilla', ''),
    34: ('Verificación de asentamiento, ensayo slump', 'control para la obra'),
    35: ('Orden de descarga', ''),
    36: ('Descarga del producto', ''),
    37: ('Limpieza de chute en obra', 'restos del producto'),
    38: ('Retorno a planta', ''),
    39: ('Estacionamiento del mixer en zona de lavado', ''),
    40: ('Lavado de cuba', ''),
}


def dap():
    filas, res = M.dap_resumen()
    txt = TEXTO_DAP
    d = nuevo()
    W = 17.4
    cabecera(d, "DIAGRAMA DE ANÁLISIS DEL PROCESO (DAP)", [
        (("Empresa", "BIOCRETO S.A.C."), ("Método", "Actual (sin cambios implantados)")),
        (("Proceso", "Producción y despacho de concreto premezclado"), ("Unidad observada", "Un pedido")),
        (("Inicia", "Recepción de materias primas (1)"), ("Termina", "Lavado de cuba (40)")),
        (("Fuente", "Hoja DAP de Formato_DAP_y_DOP (1).xlsx, celdas B20:M59"),
         ("Fechas", "Archivo: 03/10/2026. Observación: no confirmada")),
        (("Elaboración", AUTORES), ("Programa", "Ingeniería Industrial, Universidad Continental")),
    ], W)
    SIM = [("O", "●"), ("T", "➔"), ("I", "■"), ("D", "D"), ("A", "▼")]
    cab = ["N.º", "Descripción de la actividad"] + [s for _, s in SIM] + ["Cant.", "Dist. (m)", "Tiempo (s)", "Observación"]
    t = d.add_table(rows=1, cols=len(cab)); bordes(t); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for c, h in zip(t.rows[0].cells, cab):
        celda(c, h, bold=True, size=8, align=WD_ALIGN_PARAGRAPH.CENTER, color="FFFFFF", font="DejaVu Sans" if len(h) == 1 else None)
        sombra(c, AZUL)
    repetir_cabecera(t.rows[0])
    ETAPAS = {1: "Abastecimiento de materias primas (1–4)", 5: "Carga y despacho interno (5–28)",
              29: "Ciclo externo: obra y retorno, fuera de la planta (29–38)", 39: "Retorno interno y lavado (39–40)"}
    for f in filas:
        if f["N"] in ETAPAS:
            r = t.add_row().cells; m = r[0].merge(r[-1]); celda(m, ETAPAS[f["N"]], bold=True, size=8); sombra(m, "E9EDF4")
        r = t.add_row().cells
        celda(r[0], f["N"], size=8, align=WD_ALIGN_PARAGRAPH.CENTER)
        celda(r[1], txt[f["N"]][0], size=8)
        for k, (cl, s) in enumerate(SIM):
            if f["clasificacion"] == cl:
                celda(r[2 + k], s, size=9, align=WD_ALIGN_PARAGRAPH.CENTER, font="DejaVu Sans", bold=(s == "D"))
                sombra(r[2 + k], "DCE6F5")
            else:
                celda(r[2 + k], "", size=8)
        celda(r[7], f["cantidad"], size=8, align=WD_ALIGN_PARAGRAPH.CENTER)
        dist = f["distancia_registrada_m"]
        celda(r[8], "n. r." if dist is None else dist, size=8, align=WD_ALIGN_PARAGRAPH.CENTER)
        celda(r[9], f["tiempo_registrado_s"], size=8, align=WD_ALIGN_PARAGRAPH.CENTER)
        celda(r[10], txt[f["N"]][1], size=7.5)
    r = t.add_row().cells
    m = r[0].merge(r[1]); celda(m, "Total de los 40 registros (sin ponderar por cantidad)", bold=True, size=8)
    pc = res["recuento_clases"]
    for k, (cl, s) in enumerate(SIM):
        celda(r[2 + k], pc.get(cl, 0), bold=True, size=8, align=WD_ALIGN_PARAGRAPH.CENTER)
    celda(r[7], res["suma_cantidades"], bold=True, size=8, align=WD_ALIGN_PARAGRAPH.CENTER)
    celda(r[8], res["suma_distancias_sin_ponderar_m"], bold=True, size=8, align=WD_ALIGN_PARAGRAPH.CENTER)
    celda(r[9], res["suma_tiempos_TA_s"], bold=True, size=8, align=WD_ALIGN_PARAGRAPH.CENTER)
    celda(r[10], "2 distancias no registradas (29 y 38)", size=7.5)
    for c in r:
        sombra(c, "F3F5F9")
    anchos(t, [0.8, 5.4, 0.75, 0.75, 0.75, 0.75, 0.75, 1.1, 1.2, 1.4, 3.75])
    nota(d, "Símbolos: ● operación; ➔ transporte; ■ inspección; D demora; ▼ almacenamiento. n. r. = distancia no registrada (no equivale a cero). "
            "Distancia y tiempo se transcriben tal como figuran en el registro, sin multiplicar por la cantidad.")
    d.add_paragraph()
    p = d.add_paragraph(); r_ = p.add_run("Resumen"); r_.bold = True; r_.font.size = Pt(10.5)
    cab2 = ["Actividad", "Símbolo", "Registros", "Tiempo T-U (s)", "Tiempo T-A (s)", "Distancia D-U (m)", "Distancia D-A (m)"]
    t2 = d.add_table(rows=1, cols=7); bordes(t2); t2.alignment = WD_TABLE_ALIGNMENT.CENTER
    for c, h in zip(t2.rows[0].cells, cab2):
        celda(c, h, bold=True, size=8, align=WD_ALIGN_PARAGRAPH.CENTER, color="FFFFFF"); sombra(c, AZUL)
    NOM = {"O": "Operación", "T": "Transporte", "I": "Inspección", "D": "Demora", "A": "Almacenamiento"}
    for cl, s in SIM:
        v = res["por_clase"][cl]; r = t2.add_row().cells
        celda(r[0], NOM[cl], size=8.5); celda(r[1], s, size=9, align=WD_ALIGN_PARAGRAPH.CENTER, font="DejaVu Sans")
        for k, key in enumerate(("n", "TU_s", "TA_s", "DU_m", "DA_m")):
            celda(r[2 + k], v[key], size=8.5, align=WD_ALIGN_PARAGRAPH.CENTER)
    r = t2.add_row().cells
    celda(r[0], "Total", bold=True, size=8.5); celda(r[1], "", size=8)
    for k, v in enumerate((res["n_registros"], res["suma_tiempos_TU_s"], res["suma_tiempos_TA_s"],
                           res["suma_distancias_ponderadas_8_9_m"], res["suma_distancias_sin_ponderar_m"])):
        celda(r[2 + k], v, bold=True, size=8.5, align=WD_ALIGN_PARAGRAPH.CENTER)
    for c in r:
        sombra(c, "F3F5F9")
    anchos(t2, [3.2, 1.6, 2.0, 2.6, 2.6, 2.7, 2.7])
    for s in [
        "T-U: los tiempos de las actividades 8, 9 y 10 (120, 120 y 240 s, cantidad 7) se interpretan por repetición y se multiplican por siete. "
        "T-A: se interpretan como ya acumulados. El registro no permite decidir entre ambas lecturas; por eso se presentan las dos.",
        "D-U: los 18 m de las actividades 8 y 9 se multiplican por siete (siete idas y siete retornos del cargador). D-A: se suman tal como se registraron.",
        "Las sumas son aritméticas: no son tiempos de ciclo observados ni horas-hombre. Cero demoras registradas no demuestra que no existan esperas.",
    ]:
        nota(d, "• " + s)
    path = os.path.join(OUT, "DAP_BIOCRETO.docx"); d.save(path); a_pdf(path)


# ------------------------------------------------------------------ DOP y boceto
def hoja_figura(nombre, titulo, filas, imagen, ancho_cm, notas, horizontal=False, tabla=None):
    d = nuevo(horizontal)
    cabecera(d, titulo, filas, 26.0 if horizontal else 17.4)
    p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(imagen, width=Cm(ancho_cm))
    if tabla:
        cab, datos, w = tabla
        t = d.add_table(rows=1, cols=len(cab)); bordes(t); t.alignment = WD_TABLE_ALIGNMENT.CENTER
        for c, h in zip(t.rows[0].cells, cab):
            celda(c, h, bold=True, size=8, align=WD_ALIGN_PARAGRAPH.CENTER, color="FFFFFF"); sombra(c, AZUL)
        for fila in datos:
            r = t.add_row().cells
            for c, v in zip(r, fila):
                celda(c, v, size=8.5, align=WD_ALIGN_PARAGRAPH.CENTER if isinstance(v, int) else None)
        anchos(t, w)
        d.add_paragraph().paragraph_format.space_after = Pt(0)
    for s in notas:
        nota(d, "• " + s)
    path = os.path.join(OUT, nombre + ".docx"); d.save(path); a_pdf(path)


def dop():
    hoja_figura("DOP_BIOCRETO", "DIAGRAMA DE OPERACIONES DEL PROCESO (DOP)", [
        (("Empresa", "BIOCRETO S.A.C."), ("Método", "Actual (sin cambios implantados)")),
        (("Proceso", "Producción y despacho de concreto premezclado"), ("Producto", "Concreto premezclado cargado en mixer")),
        (("Fuente", "DOP.docx (diagrama textual de cuatro ramas y 25 pasos)"), ("Tiempos", "No registrados en la fuente")),
        (("Elaboración", AUTORES), ("Programa", "Ingeniería Industrial, Universidad Continental")),
    ], os.path.join(AQUI, "figuras", "fig04_DOP.png"), 12.0, [
        "El diagrama conserva las etapas del documento de origen. Los transportes y almacenamientos no llevan símbolo porque corresponden al DAP; "
        "la inspección general de materias primas se representa mediante las inspecciones de cada rama para no contarla dos veces.",
        "Los números entre corchetes indican los registros del DAP que corresponden a cada etapa. Las etapas sin corchete solo figuran en el DOP "
        "y no tienen tiempo registrado (no equivale a cero).",
        "El mezclado ocurre en la cuba del mixer; la fuente no demuestra una mezcladora central.",
    ], tabla=(["Símbolo", "Actividad", "Cantidad"],
              [["Círculo", "Operación", 8], ["Cuadrado", "Inspección", 9], ["Cuadrado con círculo", "Operación e inspección combinadas", 4],
               ["", "Total de operaciones (8 + 4)", 12], ["", "Total de inspecciones (9 + 4)", 13]], [4.5, 8.0, 2.5]))


def boceto():
    hoja_figura("Boceto_distribucion_actual_BIOCRETO", "BOCETO DE LA DISTRIBUCIÓN ACTUAL DE LA PLANTA", [
        (("Empresa", "BIOCRETO S.A.C."), ("Estado", "Distribución actual (estado de partida P0)")),
        (("Fuente", "Contorno y posiciones del mapa de riesgos (PDF vectorial, marzo de 2025)"),
         ("Escala", "Unidades relativas; no es un plano a escala")),
        (("Elaboración", AUTORES), ("Programa", "Ingeniería Industrial, Universidad Continental")),
    ], os.path.join(AQUI, "figuras", "boceto_distribucion_actual_P0.png"), 17.2, [
        "Los autores confirman que la distribución no ha cambiado desde la versión del mapa de marzo de 2025.",
        "Las huellas y superficies de las áreas son supuestos del modelo; las posiciones proceden de puntos de referencia estimados sobre el mapa.",
    ])


if __name__ == "__main__":
    dap(); dop(); boceto()
    print("evidencia generada en", OUT)
