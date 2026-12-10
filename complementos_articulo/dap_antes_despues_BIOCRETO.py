# -*- coding: utf-8 -*-
"""DAP actual frente a DAP propuesto (distribucion C2b) para BIOCRETO S.A.C.

El DAP propuesto se deriva del DAP registrado y de las rutas del modelo, sin mediciones nuevas:
  - La distribucion no cambia la secuencia ni el numero de actividades; cambia la longitud de los
    recorridos entre areas.
  - Cada distancia registrada de un recorrido entre areas se multiplica por la razon
    ruta(C2b) / ruta(P0) del mismo par de areas (rutas de Dijkstra del modelo, puntos de
    transferencia en el centroide, escenario base). Asi no hace falta convertir u.r. a metros.
  - El tiempo de esos transportes se ajusta con la misma razon (velocidad registrada constante).
  - Operaciones, inspecciones, almacenamiento, faja 2-3 (areas contiguas en ambas distribuciones)
    y ciclo externo 29-38 conservan sus valores. La actividad 8 ajusta solo su distancia.
  - Los valores propuestos se redondean a 0.1 por registro; los totales salen de esos valores.

Uso:  python dap_antes_despues_BIOCRETO.py [carpeta_salida_BIOCRETO] [carpeta_de_salida]
Requiere el paquete salida_BIOCRETO (modelo, parametros, resultados/geometria_y_distribuciones.json,
evidencia_BIOCRETO.py) y LibreOffice para el PDF.
"""
import csv
import json
import os
import subprocess
import sys

sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__))
PAQUETE_DEF = os.path.normpath(os.path.join(AQUI, "..")) if os.path.exists(
    os.path.join(AQUI, "..", "modelo_corelap_BIOCRETO.py")) else os.path.normpath(
    os.path.join(AQUI, "..", "..", "salida_BIOCRETO"))  # dentro del paquete: la carpeta superior
RUTAS_CLI = [a for a in sys.argv[1:] if a != "--solo-word"]
PAQ = os.path.abspath(RUTAS_CLI[0]) if RUTAS_CLI else PAQUETE_DEF
SAL = os.path.abspath(RUTAS_CLI[1]) if len(RUTAS_CLI) > 1 else AQUI
sys.path.insert(0, PAQ)

import numpy as np
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt
from openpyxl import Workbook
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

import modelo_corelap_BIOCRETO as M
import evidencia_BIOCRETO as E

PROPUESTA = "C2b"
# Recorridos entre areas del DAP (Tabla de intensidades del articulo) y su ruta en el modelo
RUTA_DE = {6: "acceso-3", 8: "1-2", 9: "1-2", 19: "2-5", 21: "5-3", 23: "4-3", 26: "4-3", 39: "acceso-3"}
SOLO_DISTANCIA = {8}   # operacion con desplazamiento (retorno del cargador): su tiempo se conserva
PARES = [
    ("acceso-3", "Mixer: acceso a zona de carga y lavado", "6 y 39", "vehicular"),
    ("1-2", "Cargador frontal: acopio a tolva", "8 y 9", "vehicular"),
    ("2-5", "Ayudante de planta: producción a oficina", "19", "peatonal"),
    ("5-3", "Retorno con la guía al operador del mixer", "21", "peatonal"),
    ("4-3", "Personal de calidad: laboratorio a zona de carga", "23 y 26", "peatonal"),
]
SIM = [("O", "●", "Operación"), ("T", "➔", "Transporte"), ("I", "■", "Inspección"),
       ("D", "D", "Demora"), ("A", "▼", "Almacenamiento")]
NOM_PAR = {"acceso-3": "acceso–3", "1-2": "1–2", "2-5": "2–5", "5-3": "5–3", "4-3": "4–3"}


def fmt(x, nd=1):
    if x is None:
        return "n. r."
    if abs(x - round(x)) < 1e-9:
        return str(int(round(x)))
    return f"{x:.{nd}f}"


# ------------------------------------------------------------------ calculo
def rutas_modelo():
    with open(os.path.join(PAQ, "resultados", "geometria_y_distribuciones.json"), encoding="utf-8") as fh:
        g = json.load(fh)
    R = M.Reticula(g["h"])
    assert R.n == g["n_celdas"]
    L = {}
    for k in ("P0", PROPUESTA):
        rt = M.rutas(R, np.array(g["distribuciones"][k]))
        esp = M.metricas_espaciales(rt)
        for t in ("vehiculares", "peatonales"):
            for x in rt[t]:
                L[(k, f'{x["o"]}-{x["d"]}')] = x["L"]
        L[(k, "LD_veh_DU")], L[(k, "LD_ped")] = esp["LD_veh_DU"], esp["LD_ped"]
    return L


def resumen(filas):
    """Mismas sumas que dap_resumen() del modelo, para cualquier juego de registros."""
    def s(key, sel=lambda f: True):
        return round(sum(f[key] for f in filas if sel(f) and f[key] is not None), 6)
    res = dict(n_registros=len(filas), suma_cantidades=s("cantidad"),
               DU=s("distancia_DU_m"), DA=s("distancia_DA_m"), TU=s("tiempo_TU_s"), TA=s("tiempo_TA_s"),
               DU_planta=s("distancia_DU_m", lambda f: not 29 <= f["N"] <= 38),
               DA_planta=s("distancia_DA_m", lambda f: not 29 <= f["N"] <= 38),
               TU_planta=s("tiempo_TU_s", lambda f: not 29 <= f["N"] <= 38),
               TA_planta=s("tiempo_TA_s", lambda f: not 29 <= f["N"] <= 38))
    res["por_clase"] = {c: dict(n=sum(1 for f in filas if f["clasificacion"] == c),
                                TU_s=s("tiempo_TU_s", lambda f, c=c: f["clasificacion"] == c),
                                TA_s=s("tiempo_TA_s", lambda f, c=c: f["clasificacion"] == c),
                                DU_m=s("distancia_DU_m", lambda f, c=c: f["clasificacion"] == c),
                                DA_m=s("distancia_DA_m", lambda f, c=c: f["clasificacion"] == c))
                        for c in "OTIDA"}
    return res


def calcular():
    L = rutas_modelo()
    fac = {p: L[(PROPUESTA, p)] / L[("P0", p)] for p, *_ in PARES}
    actual, _ = M.dap_resumen()
    prop = []
    for f in actual:
        n = f["N"]
        par = RUTA_DE.get(n)
        kd = fac[par] if par else 1.0
        kt = kd if (par and n not in SOLO_DISTANCIA) else 1.0
        d0, t0, q = f["distancia_registrada_m"], f["tiempo_registrado_s"], f["cantidad"]
        d1 = None if d0 is None else round(d0 * kd, 1)
        t1 = round(t0 * kt, 1)
        g = dict(f)
        g.update(par=par, razon_distancia=kd, razon_tiempo=kt,
                 distancia_registrada_m=d1, tiempo_registrado_s=t1,
                 distancia_DU_m=None if d1 is None else round(d1 * q if n in (8, 9) else d1, 1),
                 distancia_DA_m=d1,
                 tiempo_TU_s=round(t1 * q if n in M.REPETIDAS else t1, 1), tiempo_TA_s=t1)
        prop.append(g)
    return L, fac, actual, prop, resumen(actual), resumen(prop)


# ------------------------------------------------------------------ tablas de salida
def filas_resumen(r0, r1):
    out = []
    for c, s, nom in SIM:
        a, b = r0["por_clase"][c]["n"], r1["por_clase"][c]["n"]
        out.append((f"{nom}", s, a, b))
    out.append(("Total de registros", "", r0["n_registros"], r1["n_registros"]))
    for k, nom in (("DU", "Distancias disponibles D-U (m)"), ("DA", "Distancias disponibles D-A (m)"),
                   ("TU", "Suma de duraciones T-U (s)"), ("TA", "Suma de duraciones T-A (s)")):
        out.append((nom, "", r0[k], r1[k]))
    return out


def var(a, b):
    return None if a == 0 else 100 * (b - a) / a


def escribir_csv(L, fac, actual, prop, r0, r1):
    with open(os.path.join(SAL, "tabla_resumen_DAP_antes_despues.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["actividad", "actual", "propuesto_C2b", "economia", "variacion_pct"])
        for nom, _, a, b in filas_resumen(r0, r1):
            v = var(a, b)
            w.writerow([nom, fmt(a), fmt(b), fmt(round(a - b, 1)), "" if v is None else f"{v:.1f}"])
        for k, nom in (("DU_planta", "Distancia D-U dentro de planta (m)"), ("DA_planta", "Distancia D-A dentro de planta (m)"),
                       ("TU_planta", "Tiempo T-U dentro de planta (s)"), ("TA_planta", "Tiempo T-A dentro de planta (s)")):
            a, b = r0[k], r1[k]
            w.writerow([nom, fmt(a), fmt(b), fmt(round(a - b, 1)), f"{var(a, b):.1f}"])
    with open(os.path.join(SAL, "tabla_recorridos_DAP_antes_despues.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["N", "actividad", "clase", "cantidad", "par_de_areas", "ruta_P0_ur", "ruta_C2b_ur", "razon",
                    "distancia_actual_m", "distancia_propuesta_m", "tiempo_actual_s", "tiempo_propuesto_s"])
        for f, g in zip(actual, prop):
            if g["par"]:
                p = g["par"]
                w.writerow([f["N"], E.TEXTO_DAP[f["N"]][0], f["clasificacion"], f["cantidad"], NOM_PAR[p],
                            f'{L[("P0", p)]:.2f}', f'{L[(PROPUESTA, p)]:.2f}', f"{fac[p]:.3f}",
                            fmt(f["distancia_registrada_m"]), fmt(g["distancia_registrada_m"]),
                            fmt(f["tiempo_registrado_s"]), fmt(g["tiempo_registrado_s"])])
    with open(os.path.join(SAL, "dap_propuesto_registros.csv"), "w", newline="", encoding="utf-8") as fh:
        cols = ["N", "descripcion", "cantidad", "clasificacion", "par", "razon_distancia", "razon_tiempo",
                "distancia_registrada_m", "tiempo_registrado_s", "tiempo_TU_s", "tiempo_TA_s", "distancia_DU_m", "distancia_DA_m"]
        w = csv.writer(fh)
        w.writerow(["N", "descripcion", "cantidad", "clasificacion", "par_de_areas", "razon_distancia", "razon_tiempo",
                    "distancia_propuesta_m", "tiempo_propuesto_s", "tiempo_TU_s", "tiempo_TA_s", "distancia_DU_m", "distancia_DA_m"])
        for g in prop:
            w.writerow([g["N"], E.TEXTO_DAP[g["N"]][0], g["cantidad"], g["clasificacion"],
                        NOM_PAR.get(g["par"], ""), f'{g["razon_distancia"]:.4f}', f'{g["razon_tiempo"]:.4f}',
                        "" if g["distancia_registrada_m"] is None else fmt(g["distancia_registrada_m"]),
                        fmt(g["tiempo_registrado_s"]), fmt(g["tiempo_TU_s"]), fmt(g["tiempo_TA_s"]),
                        "" if g["distancia_DU_m"] is None else fmt(g["distancia_DU_m"]),
                        "" if g["distancia_DA_m"] is None else fmt(g["distancia_DA_m"])])


# ------------------------------------------------------------------ Word
AZUL = E.AZUL
C = WD_ALIGN_PARAGRAPH.CENTER


def titulo(d, txt, size=10.5):
    p = d.add_paragraph(); p.paragraph_format.space_after = Pt(3); p.paragraph_format.space_before = Pt(4)
    r = p.add_run(txt); r.bold = True; r.font.size = Pt(size)


def tabla_simple(d, cab, filas, anchos, negrita_ultimas=0, sombra_filas=()):
    t = d.add_table(rows=1, cols=len(cab)); E.bordes(t); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for c, h in zip(t.rows[0].cells, cab):
        E.celda(c, h, bold=True, size=8, align=C, color="FFFFFF"); E.sombra(c, AZUL)
    E.repetir_cabecera(t.rows[0])
    for i, fila in enumerate(filas):
        r = t.add_row().cells
        neg = i >= len(filas) - negrita_ultimas
        for k, (c, v) in enumerate(zip(r, fila)):
            sym = isinstance(v, str) and v in ("●", "➔", "■", "D", "▼")
            E.celda(c, v, bold=neg, size=9 if sym else 8.5, align=None if k == 0 else C,
                    font="DejaVu Sans" if sym else None)
            if i in sombra_filas:
                E.sombra(c, "F3F5F9")
    E.anchos(t, anchos)
    return t


def tabla_dap(d, filas, res, propuesto):
    cab = ["N.º", "Descripción de la actividad"] + [s for _, s, _ in SIM] + ["Cant.", "Dist. (m)", "Tiempo (s)", "Observación"]
    t = d.add_table(rows=1, cols=len(cab)); E.bordes(t); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for c, h in zip(t.rows[0].cells, cab):
        E.celda(c, h, bold=True, size=8, align=C, color="FFFFFF", font="DejaVu Sans" if len(h) == 1 else None)
        E.sombra(c, AZUL)
    E.repetir_cabecera(t.rows[0])
    ETAPAS = {1: "Abastecimiento de materias primas (1–4)", 5: "Carga y despacho interno (5–28)",
              29: "Ciclo externo: obra y retorno, fuera de la planta (29–38)", 39: "Retorno interno y lavado (39–40)"}
    for f in filas:
        if f["N"] in ETAPAS:
            r = t.add_row().cells; m = r[0].merge(r[-1]); E.celda(m, ETAPAS[f["N"]], bold=True, size=8); E.sombra(m, "E9EDF4")
        r = t.add_row().cells
        E.celda(r[0], f["N"], size=8, align=C)
        E.celda(r[1], E.TEXTO_DAP[f["N"]][0], size=8)
        for k, (cl, s, _) in enumerate(SIM):
            if f["clasificacion"] == cl:
                E.celda(r[2 + k], s, size=9, align=C, font="DejaVu Sans", bold=(s == "D")); E.sombra(r[2 + k], "DCE6F5")
            else:
                E.celda(r[2 + k], "", size=8)
        E.celda(r[7], f["cantidad"], size=8, align=C)
        cambia = propuesto and f.get("par")
        cambia_t = bool(cambia and f["razon_tiempo"] != 1.0)
        E.celda(r[8], f'{f["distancia_registrada_m"]:.1f}' if cambia else fmt(f["distancia_registrada_m"]), size=8, align=C, bold=bool(cambia))
        E.celda(r[9], f'{f["tiempo_registrado_s"]:.1f}' if cambia_t else fmt(f["tiempo_registrado_s"]), size=8, align=C, bold=cambia_t)
        obs = E.TEXTO_DAP[f["N"]][1]
        if cambia:
            q = "distancia × " if f["N"] in SOLO_DISTANCIA else "distancia y tiempo × "
            obs = f'{q}{f["razon_distancia"]:.3f} (ruta {NOM_PAR[f["par"]]})'
            for k in (8, 9):
                E.sombra(r[k], "FFF2CC")
        E.celda(r[10], obs, size=7.5)
    r = t.add_row().cells
    m = r[0].merge(r[1]); E.celda(m, "Total de los 40 registros (sin ponderar por cantidad)", bold=True, size=8)
    for k, (cl, s, _) in enumerate(SIM):
        E.celda(r[2 + k], res["por_clase"][cl]["n"], bold=True, size=8, align=C)
    E.celda(r[7], res["suma_cantidades"], bold=True, size=8, align=C)
    E.celda(r[8], fmt(res["DA"]), bold=True, size=8, align=C)
    E.celda(r[9], fmt(res["TA"]), bold=True, size=8, align=C)
    E.celda(r[10], "2 distancias no registradas (29 y 38)", size=7.5)
    for c in r:
        E.sombra(c, "F3F5F9")
    E.anchos(t, [0.8, 5.4, 0.75, 0.75, 0.75, 0.75, 0.75, 1.1, 1.2, 1.4, 3.75])
    if propuesto:
        E.nota(d, "Símbolos: ● operación; ➔ transporte; ■ inspección; D demora; ▼ almacenamiento. n. r. = distancia no registrada (no equivale a cero). "
                  "Celdas resaltadas: valores estimados con el modelo (razón entre la ruta modelada en la distribución propuesta y en la actual, "
                  "para el mismo par de áreas). Los demás valores se conservan del registro. Distancia y tiempo por registro, sin multiplicar por la cantidad.")
    else:
        E.nota(d, "Símbolos: ● operación; ➔ transporte; ■ inspección; D demora; ▼ almacenamiento. n. r. = distancia no registrada (no equivale a cero). "
                  "Distancia y tiempo se transcriben tal como figuran en el registro, sin multiplicar por la cantidad.")
    d.add_paragraph()
    titulo(d, "Resumen")
    cab2 = ["Actividad", "Símbolo", "Registros", "Tiempo T-U (s)", "Tiempo T-A (s)", "Distancia D-U (m)", "Distancia D-A (m)"]
    filas2 = [[nom, s] + [fmt(res["por_clase"][cl][k]) for k in ("n", "TU_s", "TA_s", "DU_m", "DA_m")] for cl, s, nom in SIM]
    filas2.append(["Total", "", res["n_registros"], fmt(res["TU"]), fmt(res["TA"]), fmt(res["DU"]), fmt(res["DA"])])
    tabla_simple(d, cab2, filas2, [3.2, 1.6, 2.0, 2.6, 2.6, 2.7, 2.7], negrita_ultimas=1, sombra_filas=(5,))
    if propuesto:
        notas = [
            "T-U: los tiempos de las actividades 8, 9 y 10 (cantidad 7) se interpretan por repetición y se multiplican por siete. "
            "T-A: se interpretan como ya acumulados. Se aplican las mismas dos lecturas que en el DAP actual.",
            "D-U: las distancias de las actividades 8 y 9 se multiplican por siete (siete idas y siete retornos del cargador). D-A: se suman tal como figuran.",
            "Las sumas son aritméticas: no son tiempos de ciclo observados ni horas-hombre. Cero demoras registradas no demuestra que no existan esperas.",
        ]
    else:   # mismo texto que evidencia/DAP_BIOCRETO.docx
        notas = [
            "T-U: los tiempos de las actividades 8, 9 y 10 (120, 120 y 240 s, cantidad 7) se interpretan por repetición y se multiplican por siete. "
            "T-A: se interpretan como ya acumulados. El registro no permite decidir entre ambas lecturas; por eso se presentan las dos.",
            "D-U: los 18 m de las actividades 8 y 9 se multiplican por siete (siete idas y siete retornos del cargador). D-A: se suman tal como se registraron.",
            "Las sumas son aritméticas: no son tiempos de ciclo observados ni horas-hombre. Cero demoras registradas no demuestra que no existan esperas.",
        ]
    for s in notas:
        E.nota(d, "• " + s)


def word(L, fac, actual, prop, r0, r1):
    d = E.nuevo()
    W = 17.4
    E.cabecera(d, "DAP ACTUAL Y DAP PROPUESTO: COMPARACIÓN", [
        (("Empresa", "BIOCRETO S.A.C."), ("Proceso", "Producción y despacho de concreto premezclado")),
        (("Actual", "DAP registrado (un pedido)"), ("Propuesto", "Distribución C2b seleccionada entre las seis variantes iniciales")),
        (("Naturaleza", "Estimación con el modelo; la propuesta no se ha implantado ni medido"), ("Unidad", "Un pedido")),
        (("Elaboración", E.AUTORES), ("Programa", "Ingeniería Industrial, Universidad Continental")),
    ], W)
    titulo(d, "1. Resumen comparativo")
    filas = []
    for nom, s, a, b in filas_resumen(r0, r1):
        v = var(a, b)
        filas.append([nom, s, fmt(a), fmt(b), fmt(round(a - b, 1)), "—" if v is None else f"{v:+.1f} %".replace("+0.0", "0.0")])
    tabla_simple(d, ["Actividad", "Símbolo", "Actual", "Propuesto", "Economía", "Variación"], filas,
                 [5.2, 1.6, 2.4, 2.4, 2.4, 2.4], sombra_filas=(5,))
    E.nota(d, "Economía = actual − propuesto. El bloque 29–38 incluye 33 m registrados en obra y 2875 s. "
              "Las distancias de ida a obra y retorno carecen de dato. "
              f"Sin él, la distancia baja {abs(var(r0['DU_planta'], r1['DU_planta'])):.1f} % (D-U) y {abs(var(r0['DA_planta'], r1['DA_planta'])):.1f} % (D-A), "
              f"y el tiempo {abs(var(r0['TU_planta'], r1['TU_planta'])):.1f} % (T-U) y {abs(var(r0['TA_planta'], r1['TA_planta'])):.1f} % (T-A).")
    titulo(d, "2. Recorridos entre áreas que cambian")
    filas = []
    for f, g in zip(actual, prop):
        if g["par"]:
            p = g["par"]
            filas.append([f'{f["N"]}. {E.TEXTO_DAP[f["N"]][0]}', NOM_PAR[p], f'{L[("P0", p)]:.2f}', f'{L[(PROPUESTA, p)]:.2f}',
                          f"{fac[p]:.3f}", f'{fmt(f["distancia_registrada_m"])} → {g["distancia_registrada_m"]:.1f}',
                          (f'{fmt(f["tiempo_registrado_s"])} → {g["tiempo_registrado_s"]:.1f}' if g["razon_tiempo"] != 1.0
                           else f'{fmt(f["tiempo_registrado_s"])} (sin cambio)')])
    tabla_simple(d, ["Actividad del DAP", "Par de áreas", "Ruta actual (u.r.)", "Ruta propuesta (u.r.)", "Razón",
                     "Distancia (m)", "Tiempo (s)"], filas, [5.6, 1.6, 1.8, 1.9, 1.3, 2.6, 2.6])
    for s in [
        "Rutas: longitud del recorrido calculado por el modelo sobre la retícula (algoritmo de Dijkstra, puntos de transferencia en el centroide de cada área, "
        "escenario base). Razón = ruta propuesta / ruta actual. Las unidades relativas (u.r.) no se convierten a metros: la razón se aplica a la distancia registrada en el DAP.",
        "El tiempo de los transportes se ajusta con la misma razón, con la velocidad del registro. La actividad 8 es una operación (carga con el cucharón): "
        "se ajusta su distancia, que corresponde al retorno del cargador, y se conserva su tiempo. Las actividades 8 y 9 se repiten siete veces por pedido.",
        "Se conservan los valores de las demás actividades. El registro 29 se usa para inferir la salida interna del mixer en el modelo, con distancia y tiempo propios desconocidos.",
        "La propuesta no elimina ni agrega actividades. Los valores propuestos son estimaciones del modelo y dependen de sus supuestos geométricos (punto de transferencia y participaciones).",
    ]:
        E.nota(d, "• " + s)
    d.add_page_break()
    E.cabecera(d, "DIAGRAMA DE ANÁLISIS DEL PROCESO (DAP) — ACTUAL", [
        (("Empresa", "BIOCRETO S.A.C."), ("Método", "Actual (sin cambios implantados)")),
        (("Proceso", "Producción y despacho de concreto premezclado"), ("Unidad observada", "Un pedido")),
        (("Inicia", "Recepción de materias primas (1)"), ("Termina", "Lavado de cuba (40)")),
        (("Fuente", "Hoja DAP de Formato_DAP_y_DOP (1).xlsx, celdas B20:M59"),
         ("Fechas", "Archivo: 03/10/2026. Observación: no confirmada")),
        (("Elaboración", E.AUTORES), ("Programa", "Ingeniería Industrial, Universidad Continental")),
    ], W)
    tabla_dap(d, actual, r0, propuesto=False)
    d.add_page_break()
    E.cabecera(d, "DIAGRAMA DE ANÁLISIS DEL PROCESO (DAP) — PROPUESTO", [
        (("Empresa", "BIOCRETO S.A.C."), ("Método", "Propuesto: distribución C2b (no implantado)")),
        (("Proceso", "Producción y despacho de concreto premezclado"), ("Unidad", "Un pedido")),
        (("Inicia", "Recepción de materias primas (1)"), ("Termina", "Lavado de cuba (40)")),
        (("Fuente", "DAP actual y rutas del modelo CORELAP (P0 y C2b)"),
         ("Valores", "Estimados; sin medición en planta")),
        (("Elaboración", E.AUTORES), ("Programa", "Ingeniería Industrial, Universidad Continental")),
    ], W)
    tabla_dap(d, prop, r1, propuesto=True)
    path = os.path.join(SAL, "Anexo_DAP_actual_y_propuesto_BIOCRETO.docx")
    d.save(path)
    if "--solo-word" not in sys.argv:
        subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", SAL, path], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


# ------------------------------------------------------------------ Excel (con formulas)
AR = "Arial"
F_TIT = Font(name=AR, size=12, bold=True, color="1C2B4A")
F_CAB = Font(name=AR, size=9, bold=True, color="FFFFFF")
F_TXT = Font(name=AR, size=9)
F_IN = Font(name=AR, size=9, color="0000FF")          # dato de entrada (registro o modelo)
F_LNK = Font(name=AR, size=9, color="008000")         # vinculo a otra hoja
F_TOT = Font(name=AR, size=9, bold=True)
FILL_CAB = PatternFill("solid", fgColor="1C2B4A")
FILL_TOT = PatternFill("solid", fgColor="F3F5F9")
FILL_EST = PatternFill("solid", fgColor="FFF2CC")
LADO = Side(style="thin", color="8A8A8A")
BORDE = Border(left=LADO, right=LADO, top=LADO, bottom=LADO)
WRAP = Alignment(wrap_text=True, vertical="top")
CEN = Alignment(horizontal="center", vertical="top")


def cabeza(ws, fila, textos, anchos=None):
    for k, h in enumerate(textos, 1):
        c = ws.cell(fila, k, h); c.font = F_CAB; c.fill = FILL_CAB; c.border = BORDE
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    if anchos:
        for k, w in enumerate(anchos, 1):
            ws.column_dimensions[get_column_letter(k)].width = w


def poner(ws, fila, col, v, font=F_TXT, fmt_=None, fill=None, al=None):
    c = ws.cell(fila, col, v); c.font = font; c.border = BORDE
    if fmt_:
        c.number_format = fmt_
    if fill:
        c.fill = fill
    c.alignment = al or (CEN if col > 2 else WRAP)
    return c


def excel(L, actual):
    wb = Workbook()
    # ---- Factores del modelo
    wf = wb.active; wf.title = "Factores_modelo"
    wf["A1"] = "Rutas del modelo y razón propuesto/actual por par de áreas"; wf["A1"].font = F_TIT
    cabeza(wf, 3, ["Par de áreas", "Recorrido", "Actividades del DAP", "Tipo de ruta", "Ruta actual P0 (u.r.)",
                   "Ruta propuesta C2b (u.r.)", "Razón (propuesta/actual)"], [13, 42, 18, 13, 16, 18, 16])
    for i, (p, desc, acts, tipo) in enumerate(PARES, start=4):
        poner(wf, i, 1, p, al=CEN); poner(wf, i, 2, desc); poner(wf, i, 3, acts); poner(wf, i, 4, tipo)
        poner(wf, i, 5, L[("P0", p)], F_IN, "0.00"); poner(wf, i, 6, L[(PROPUESTA, p)], F_IN, "0.00")
        poner(wf, i, 7, f"=F{i}/E{i}", F_TXT, "0.000")
    wf["E4"].comment = Comment("Fuente: modelo_corelap_BIOCRETO.py, funcion rutas(), sobre resultados/geometria_y_distribuciones.json "
                               "(Dijkstra, centroide, escenario base). Valores en u.r. con precision completa.", "BIOCRETO")
    n = 4 + len(PARES)
    wf.cell(n + 1, 1, "Rutas calculadas por el modelo (texto azul = dato de entrada). La razón se aplica a la distancia registrada en el DAP; "
                      "las u.r. no se convierten a metros.").font = F_TXT
    # ---- DAP actual
    wa = wb.create_sheet("DAP_actual")
    wa["A1"] = "DAP actual (registrado, un pedido)"; wa["A1"].font = F_TIT
    cabeza(wa, 3, ["N.º", "Descripción de la actividad", "Clase", "Cantidad", "Distancia (m)", "Tiempo (s)",
                   "Distancia D-U (m)", "Distancia D-A (m)", "Tiempo T-U (s)", "Tiempo T-A (s)", "Observación"],
           [6, 46, 7, 9, 11, 10, 13, 13, 12, 12, 30])
    for i, f in enumerate(actual, start=4):
        poner(wa, i, 1, f["N"], al=CEN); poner(wa, i, 2, E.TEXTO_DAP[f["N"]][0]); poner(wa, i, 3, f["clasificacion"], al=CEN)
        poner(wa, i, 4, f["cantidad"], F_IN); poner(wa, i, 5, f["distancia_registrada_m"], F_IN, "0.0")
        poner(wa, i, 6, f["tiempo_registrado_s"], F_IN, "0.0")
        poner(wa, i, 7, f'=IF(E{i}="","",IF(OR(A{i}=8,A{i}=9),E{i}*D{i},E{i}))', fmt_="0.0")
        poner(wa, i, 8, f'=IF(E{i}="","",E{i})', fmt_="0.0")
        poner(wa, i, 9, f'=IF(OR(A{i}=8,A{i}=9,A{i}=10),F{i}*D{i},F{i})', fmt_="0.0")
        poner(wa, i, 10, f"=F{i}", fmt_="0.0")
        poner(wa, i, 11, E.TEXTO_DAP[f["N"]][1] or ("distancia no registrada" if f["distancia_registrada_m"] is None else ""))
    ua = 3 + len(actual)
    t = ua + 1
    poner(wa, t, 2, "Total", F_TOT, fill=FILL_TOT)
    for col in range(4, 11):
        L_ = get_column_letter(col)
        poner(wa, t, col, f"=SUM({L_}4:{L_}{ua})", F_TOT, "0.0", FILL_TOT)
    # ---- DAP propuesto
    wp = wb.create_sheet("DAP_propuesto")
    wp["A1"] = "DAP propuesto (distribución C2b; estimado con el modelo, no implantado)"; wp["A1"].font = F_TIT
    cabeza(wp, 3, ["N.º", "Descripción de la actividad", "Clase", "Cantidad", "Par de áreas", "Ajuste",
                   "Razón distancia", "Razón tiempo", "Distancia (m)", "Tiempo (s)",
                   "Distancia D-U (m)", "Distancia D-A (m)", "Tiempo T-U (s)", "Tiempo T-A (s)"],
           [6, 46, 7, 9, 12, 18, 10, 10, 11, 10, 13, 13, 12, 12])
    for i, f in enumerate(actual, start=4):
        n_ = f["N"]; par = RUTA_DE.get(n_)
        aj = "sin cambio" if not par else ("solo distancia" if n_ in SOLO_DISTANCIA else "distancia y tiempo")
        poner(wp, i, 1, f"=DAP_actual!A{i}", F_LNK, al=CEN); poner(wp, i, 2, f"=DAP_actual!B{i}", F_LNK)
        poner(wp, i, 3, f"=DAP_actual!C{i}", F_LNK, al=CEN); poner(wp, i, 4, f"=DAP_actual!D{i}", F_LNK)
        poner(wp, i, 5, par or "—", al=CEN); poner(wp, i, 6, aj, al=CEN)
        poner(wp, i, 7, f'=IF(E{i}="—",1,INDEX(Factores_modelo!$G$4:$G${n - 1},MATCH(E{i},Factores_modelo!$A$4:$A${n - 1},0)))', fmt_="0.000")
        poner(wp, i, 8, f'=IF(F{i}="distancia y tiempo",G{i},1)', fmt_="0.000")
        est = FILL_EST if par else None
        poner(wp, i, 9, f'=IF(DAP_actual!E{i}="","",ROUND(DAP_actual!E{i}*G{i},1))', fmt_="0.0", fill=est)
        poner(wp, i, 10, f"=ROUND(DAP_actual!F{i}*H{i},1)", fmt_="0.0", fill=est if aj == "distancia y tiempo" else None)
        poner(wp, i, 11, f'=IF(I{i}="","",IF(OR(A{i}=8,A{i}=9),I{i}*D{i},I{i}))', fmt_="0.0")
        poner(wp, i, 12, f'=IF(I{i}="","",I{i})', fmt_="0.0")
        poner(wp, i, 13, f"=IF(OR(A{i}=8,A{i}=9,A{i}=10),J{i}*D{i},J{i})", fmt_="0.0")
        poner(wp, i, 14, f"=J{i}", fmt_="0.0")
    poner(wp, t, 2, "Total", F_TOT, fill=FILL_TOT)
    for col in (4, 9, 10, 11, 12, 13, 14):
        L_ = get_column_letter(col)
        poner(wp, t, col, f"=SUM({L_}4:{L_}{ua})", F_TOT, "0.0", FILL_TOT)
    wp.cell(t + 2, 1, "Celdas amarillas: valores estimados (razón del par de áreas × valor registrado, redondeado a 0.1). "
                      "Las demás actividades conservan el registro.").font = F_TXT
    # ---- Resumen (ACTUAL / PROPUESTO / ECONOMIA)
    wr = wb.create_sheet("Resumen", 0)
    wr["A1"] = "Resumen del DAP: actual frente a propuesto (distribución C2b)"; wr["A1"].font = F_TIT
    cabeza(wr, 3, ["Actividad", "Símbolo", "Actual", "Propuesto", "Economía", "Variación"], [34, 9, 12, 12, 12, 12])
    filas = [(nom, s, f'=COUNTIF(DAP_actual!$C$4:$C${ua},"{c}")', f'=COUNTIF(DAP_propuesto!$C$4:$C${ua},"{c}")', "0")
             for c, s, nom in SIM]
    filas.append(("Total de registros", "", "=SUM(C4:C8)", "=SUM(D4:D8)", "0"))
    for nom, ca, cp in (("Distancias disponibles D-U (m)", "G", "K"), ("Distancias disponibles D-A (m)", "H", "L"),
                        ("Suma de duraciones T-U (s)", "I", "M"), ("Suma de duraciones T-A (s)", "J", "N")):
        filas.append((nom, "", f"=SUM(DAP_actual!{ca}4:{ca}{ua})", f"=SUM(DAP_propuesto!{cp}4:{cp}{ua})", "0.0"))
    planta = [("Distancia D-U dentro de planta (m)", "G", "K"), ("Distancia D-A dentro de planta (m)", "H", "L"),
              ("Tiempo T-U dentro de planta (s)", "I", "M"), ("Tiempo T-A dentro de planta (s)", "J", "N")]
    i0, i1 = 4 + 28, 4 + 37          # filas de los registros 29 a 38 (ciclo externo)
    for nom, ca, cp in planta:
        filas.append((nom, "", f"=SUM(DAP_actual!{ca}4:{ca}{ua})-SUM(DAP_actual!{ca}{i0}:{ca}{i1})",
                      f"=SUM(DAP_propuesto!{cp}4:{cp}{ua})-SUM(DAP_propuesto!{cp}{i0}:{cp}{i1})", "0.0"))
    for i, (nom, s, fa, fp, nf) in enumerate(filas, start=4):
        tot = nom.startswith("Total")
        poner(wr, i, 1, nom, F_TOT if tot else F_TXT, fill=FILL_TOT if tot else None)
        poner(wr, i, 2, s, Font(name="DejaVu Sans", size=9), al=CEN)
        poner(wr, i, 3, fa, F_LNK, nf); poner(wr, i, 4, fp, F_LNK, nf)
        poner(wr, i, 5, f"=C{i}-D{i}", F_TXT, nf)
        poner(wr, i, 6, f'=IF(C{i}=0,"—",(D{i}-C{i})/C{i})', F_TXT, "0.0%")
    k = 4 + len(filas) + 1
    notas = [
        "Economía = actual − propuesto; variación = (propuesto − actual) / actual.",
        "Dentro de planta: excluye el ciclo externo 29–38 (traslado a obra, descarga y retorno), que no depende de la distribución.",
        "Los totales de distancias disponibles incluyen 33 m en obra. La ida y el retorno (29 y 38) carecen de distancia registrada.",
        "D-U/T-U: las actividades 8 y 9 (distancia) y 8–10 (tiempo) se multiplican por su cantidad (7). D-A/T-A: se suman tal como figuran.",
        "Propuesto: cada recorrido entre áreas se multiplica por la razón de rutas del modelo (hoja Factores_modelo). "
        "Las demás actividades conservan el registro. Es una estimación del modelo: la propuesta no se ha implantado ni medido.",
        "Las sumas son aritméticas: no son tiempos de ciclo observados ni horas-hombre.",
    ]
    for j, s in enumerate(notas):
        c = wr.cell(k + j, 1, "• " + s); c.font = F_TXT
    for ws in wb.worksheets:
        ws.sheet_view.showGridLines = False
        ws.freeze_panes = "A4"
    path = os.path.join(SAL, "DAP_comparacion_BIOCRETO.xlsx")
    wb.save(path)
    return path


# ------------------------------------------------------------------ principal
def main():
    os.makedirs(SAL, exist_ok=True)
    L, fac, actual, prop, r0, r1 = calcular()
    # comprobaciones: el DAP actual coincide con el paquete y las rutas reproducen el articulo
    assert (r0["DU"], r0["DA"], r0["TU"], r0["TA"]) == (477, 261, 8253, 5373)
    assert abs(L[("P0", "LD_veh_DU")] - 1130.67) < 0.01 and abs(L[(PROPUESTA, "LD_veh_DU")] - 489.53) < 0.01
    assert abs(L[("P0", "LD_ped")] - 365.13) < 0.01 and abs(L[(PROPUESTA, "LD_ped")] - 135.53) < 0.01
    assert r1["n_registros"] == 40 and all(r0["por_clase"][c]["n"] == r1["por_clase"][c]["n"] for c in "OTIDA")
    escribir_csv(L, fac, actual, prop, r0, r1)
    excel(L, actual)
    word(L, fac, actual, prop, r0, r1)
    with open(os.path.join(SAL, "resumen_DAP_antes_despues.json"), "w", encoding="utf-8") as fh:
        json.dump(dict(razones={p: round(v, 6) for p, v in fac.items()},
                       rutas_ur={f"{k}|{p}": round(v, 4) for (k, p), v in L.items()},
                       actual={k: v for k, v in r0.items()}, propuesto={k: v for k, v in r1.items()}),
                  fh, ensure_ascii=False, indent=1)
    for k in ("DU", "DA", "TU", "TA", "DU_planta", "DA_planta", "TU_planta", "TA_planta"):
        print(f"{k:10s} actual {r0[k]:8.1f}  propuesto {r1[k]:8.1f}  economia {r0[k] - r1[k]:7.1f}  ({var(r0[k], r1[k]):+.1f} %)")
    print("salidas en", SAL)


if __name__ == "__main__":
    main()
