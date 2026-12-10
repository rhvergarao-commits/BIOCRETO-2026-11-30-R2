# -*- coding: utf-8 -*-
"""Genera base_datos_BIOCRETO.xlsx a partir de los resultados del modelo.
Ejecutar despues de modelo_corelap_BIOCRETO.py:  python base_excel_BIOCRETO.py
"""
import csv
import json
import os

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill, Border, Side
from openpyxl.utils import get_column_letter

AQUI = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(AQUI, "resultados")
import modelo_corelap_BIOCRETO as M

P = M.P
R = json.load(open(os.path.join(RES, "resumen_resultados.json"), encoding="utf-8"))
G = json.load(open(os.path.join(RES, "geometria_y_distribuciones.json"), encoding="utf-8"))

wb = Workbook()
CAB = PatternFill("solid", fgColor="1C2B4A")
FCAB = Font(bold=True, color="FFFFFF")
FIN = Border(bottom=Side(style="thin", color="BBBBBB"))
TIPO_FILL = {"registro documental": "FFFFFF", "confirmacion del autor": "EAF2FB", "inferencia tecnica": "FFF4E0",
             "supuesto de simulacion": "F3EAF8", "resultado calculado": "E8F5EC"}


def hoja(nombre, cab, filas, anchos=None, nota=None):
    ws = wb.create_sheet(nombre)
    r0 = 1
    if nota:
        ws.cell(1, 1, nota).font = Font(italic=True, color="52514E")
        r0 = 3
    for j, c in enumerate(cab, 1):
        x = ws.cell(r0, j, c)
        x.fill, x.font = CAB, FCAB
        x.alignment = Alignment(wrap_text=True, vertical="center")
    for i, f in enumerate(filas, r0 + 1):
        for j, v in enumerate(f, 1):
            ws.cell(i, j, v).border = FIN
    for j in range(1, len(cab) + 1):
        ws.column_dimensions[get_column_letter(j)].width = (anchos[j - 1] if anchos else 14)
    ws.freeze_panes = ws.cell(r0 + 1, 1)
    return ws, r0


def leer(nombre):
    with open(nombre, encoding="utf-8") as fh:
        return list(csv.reader(fh))


def num(v):
    try:
        f = float(v)
        return int(f) if f.is_integer() and "." not in v else f
    except (ValueError, TypeError):
        return {"True": True, "False": False}.get(v, v)


# ------------------------------------------------------------------ LEEME
ws = wb.active
ws.title = "LEEME"
lineas = [
    "Base de datos del estudio BIOCRETO S.A.C. (archivo nuevo; no sustituye ni modifica Formato_DAP_y_DOP (1).xlsx)",
    "",
    "Tipos de informacion usados en las hojas (columna 'tipo' o nota de la hoja):",
    "  registro documental: transcrito de los archivos originales (DAP del Excel, DOP.docx, mapa PDF, plan).",
    "  confirmacion del autor: informacion confirmada por Richard (p. ej., un unico pedido observado; ida y retorno del cargador).",
    "  inferencia tecnica: interpretacion razonada de los autores del modelo (p. ej., uso de cada registro en el modelo, matriz MR).",
    "  supuesto de simulacion: parametro introducido por falta de datos (participaciones, reticula, pesos, intensidades).",
    "  resultado calculado: salida del programa modelo_corelap_BIOCRETO.py.",
    "",
    "Convenciones: tiempos en s; distancias del DAP en m tal como se registraron; distancias del modelo en unidades relativas (u.r.), no en metros.",
    "Celda vacia en distancia = 'no registrada' (no es cero). IDL en escala 0-1; Ifo e Ifs en porcentaje.",
    "T-U: tiempos de 8-10 por repeticion (x7). T-A: tiempos de 8-10 ya acumulados. D-U: 18 m de 8 y 9 por tramo (x7). D-A: sin ponderar.",
    "Las hojas con formulas se recalculan al abrir el archivo en Excel o LibreOffice.",
]
for i, l in enumerate(lineas, 1):
    ws.cell(i, 1, l)
ws.column_dimensions["A"].width = 140
for i, (k, v) in enumerate(TIPO_FILL.items(), len(lineas) + 2):
    ws.cell(i, 1, k).fill = PatternFill("solid", fgColor=v)

# ------------------------------------------------------------------ DAP
cab = ["N", "Fila Excel", "Descripcion (ortografia normalizada)", "Cantidad", "Distancia registrada (m)",
       "Tiempo registrado (s)", "Clase", "Tiempo T-U (s)", "Tiempo T-A (s)", "Distancia D-U (m)", "Distancia D-A (m)",
       "Uso en el modelo espacial"]
uso = {1: "abastecimiento general; no se imputa por pedido", 2: "abastecimiento general", 3: "abastecimiento general (flujo 1-7 solo en escenario F-DU-S)",
       4: "abastecimiento general", 6: "flujo vehicular 7-3 (ingreso a carga)", 8: "operacion en area 1; distancia de ubicacion",
       9: "flujo 1-2 del cargador (ida y retorno)", 10: "operacion en area 2", 11: "distancia sin significado espacial documentado; no usada",
       12: "distancia sin significado espacial documentado; no usada", 13: "flujo 2-3 por faja (contiguidad H6)", 14: "control en caseta (componente del area 2)",
       19: "flujo peatonal 2-5", 21: "flujo peatonal 5-3", 23: "flujo peatonal 4-3", 26: "flujo peatonal 3-4", 39: "flujo vehicular 7-3 (lavadero en el area 3)",
       29: "ciclo externo; excluido", 30: "ciclo externo; excluido", 38: "ciclo externo; excluido"}
filas = []
for k, (n, d, q, dist, t, c) in enumerate(M.DAP):
    r = k + 4
    filas.append([n, n + 19, d, q, dist, t, c,
                  f"=IF(OR(A{r}=8,A{r}=9,A{r}=10),D{r}*F{r},F{r})", f"=F{r}",
                  f'=IF(E{r}="","",IF(OR(A{r}=8,A{r}=9),D{r}*E{r},E{r}))', f'=IF(E{r}="","",E{r})',
                  uso.get(n, "ciclo externo; excluido" if 29 <= n <= 38 else "sin desplazamiento entre areas")])
ws, r0 = hoja("DAP", cab, filas, [5, 7, 46, 8, 11, 10, 7, 11, 11, 11, 11, 46],
              "Registros del DAP (A-G; fuente: hoja DAP, B20:M59), lecturas T-U/T-A y D-U/D-A (H-K) y uso en el modelo (L).")
for r in range(r0 + 1, r0 + 41):
    if ws.cell(r, 5).value is None:
        ws.cell(r, 5).value = None
        ws.cell(r, 5).fill = PatternFill("solid", fgColor="FFF4E0")
fila_tot = r0 + 41
ws.cell(fila_tot, 3, "Totales (sumas aritmeticas, no tiempos de ciclo)").font = Font(bold=True)
for col in "DEFHIJK":
    ws[f"{col}{fila_tot}"] = f"=SUM({col}{r0+1}:{col}{r0+40})"
    ws[f"{col}{fila_tot}"].font = Font(bold=True)
ws.cell(fila_tot + 1, 3, "Recuento de registros (COUNT sobre A4:A43)")
ws.cell(fila_tot + 1, 4, f"=COUNT(A{r0+1}:A{r0+40})")

# ------------------------------------------------------------------ Escenarios de tiempo y distancia
ref = "DAP!"
esc = [["Suma de los 40 registros", f"=SUM({ref}H4:H43)", f"=SUM({ref}I4:I43)", f"=SUM({ref}J4:J43)", f"=SUM({ref}K4:K43)"],
       ["Tareas 8-10", f"=SUM({ref}H11:H13)", f"=SUM({ref}I11:I13)", f"=SUM({ref}J11:J13)", f"=SUM({ref}K11:K13)"]]
hoja("Escenarios_T_D", ["Ambito", "T-U (s)", "T-A (s)", "D-U (m)", "D-A (m)"], esc, [40, 12, 12, 12, 12],
     "Sumas aritmeticas bajo dos ejes independientes de interpretacion (tiempo y distancia). No son tiempos de ciclo observados.")

# ------------------------------------------------------------------ Matrices
for nom in ("M0", "MR"):
    Mx = M.matriz(nom)
    filas = [[a, M.NOMBRE[a]] + [("-" if a == b else Mx[(a, b)]) for b in M.AREAS] + [R["matriz"]["TCR_" + nom][str(a)]]
             for a in M.AREAS]
    hoja(f"Matriz_{nom}", ["ID", "Area"] + [str(b) for b in M.AREAS] + ["TCR (A6...X1)"], filas,
         [5, 34] + [5] * 8 + [12],
         "Matriz relacional del plan aprobado (M0); hipotesis de modelado" if nom == "M0" else
         "Revision tecnica MR (inferencia; variante de sensibilidad). Cambios en hoja Cambios_MR.")
hoja("Cambios_MR", ["Par", "M0", "MR", "Justificacion"],
     [[k, v["de"], v["a"], v["justificacion"]] for k, v in P["revision_tecnica_MR"]["cambios"].items()], [8, 6, 6, 120])
esc = P["escalas"]
filas = [[n] + [esc["CR_TCR_Lee_Moore"][n], esc["PR_colocacion"]["exp5"][n], esc["PR_colocacion"]["lin4"][n],
                esc["R_IDL"]["PG10"][n], esc["R_IDL"]["PG10_X20"][n], esc["R_IDL"]["lin4"][n]] for n in "AEIOUX"]
hoja("Escalas", ["Codigo", "CR para TCR", "PR exp5", "PR lin4", "R PG10 (base)", "R PG10_X20", "R lin4"], filas,
     [8, 12, 10, 10, 13, 12, 10], "Supuestos de simulacion definidos para el experimento; ver articulo.")

# ------------------------------------------------------------------ Geometria y flujos
geo = [["V" + str(i + 1), x, y, "contorno normalizado (registro documental transformado)"] for i, (x, y) in enumerate(P["geometria"]["contorno_rel"])]
geo += [[f"Ref {k}", x, y, "punto estimado visualmente (inferencia)"] for k, (x, y) in P["geometria"]["referencias_rel"].items()]
geo += [["Acceso", *P["geometria"]["acceso_rel"], "referencia aproximada de acceso (inferencia)"]]
hoja("Geometria", ["Elemento", "x_rel (u.r.)", "y_rel (u.r.)", "tipo"], geo, [12, 12, 12, 60])
part = P["geometria"]["participaciones"]
filas = [[a, M.NOMBRE[a], part["G-base"][str(a)], part["G-patio"][str(a)], part["G-acopio"][str(a)], G["objetivos"][str(a)]] for a in M.AREAS]
hoja("Participaciones", ["ID", "Area", "G-base (%)", "G-patio (%)", "G-acopio (%)", "Celdas G-base, h = 2.5"], filas,
     [5, 34, 11, 11, 12, 20], f"Supuesto de simulacion. Area del poligono = {R['reticula']['area_poligono_ur2']:.2f} u.r.2; "
     f"{R['reticula']['celdas']} celdas de {R['reticula']['lado']} u.r.")
fl = P["flujos_por_pedido"]
pares = sorted({k for v in fl.values() if isinstance(v, dict) for k in v})
filas = [[p] + [fl[e].get(p, 0) for e in ("F-DU", "F-DA", "TM-TU", "TM-TA", "F-DU-S")] for p in pares]
hoja("Intensidades", ["Par", "F-DU (mov.)", "F-DA (mov.)", "TM-TU (s)", "TM-TA (s)", "F-DU-S (mov.)"], filas, [8, 12, 12, 12, 12, 14],
     "Intensidades por pedido observado (inferencia) y escenarios sinteticos (supuesto). No son flujos historicos.")

# ------------------------------------------------------------------ Resultados
for nombre, archivo, nota in (
        ("Resultados_base", os.path.join(AQUI, "resultados_BIOCRETO.csv"), "Resultado calculado. Evaluacion base: alpha 0.5, R PG10, intensidad F-DU, matriz M0, adyacencia >= 1 arista."),
        ("Verif_IDL_P0", os.path.join(RES, "verificacion_idl_P0_pares.csv"), "Comprobacion manual con formulas al pie."),
        ("Sens_eval_resumen", os.path.join(RES, "resumen_sensibilidad_evaluacion.csv"), "Resultado calculado."),
        ("Sens_cons_resumen", os.path.join(RES, "resumen_sensibilidad_construccion.csv"), "Resultado calculado; diferencias pareadas respecto de P0 del mismo escenario."),
        ("Sens_evaluacion", os.path.join(RES, "sensibilidad_evaluacion.csv"), "Resultado calculado (1260 filas)."),
        ("Sens_construccion", os.path.join(RES, "sensibilidad_construccion.csv"), "Resultado calculado (196 filas)."),
        ("DAP_csv_modelo", os.path.join(RES, "dap_registros.csv"), "Copia de la tabla usada por el programa.")):
    rows = leer(archivo)
    ws, r0 = hoja(nombre, rows[0], [[num(v) for v in r] for r in rows[1:]], [14] * len(rows[0]), nota)
    if nombre == "Verif_IDL_P0":
        n = len(rows) - 1
        a, b = r0 + 1, r0 + n
        t = b + 2
        ws.cell(t, 1, "Suma T"); ws.cell(t, 2, f"=SUM(D{a}:D{b})")
        ws.cell(t + 1, 1, "Suma T*X"); ws.cell(t + 1, 2, f"=SUM(G{a}:G{b})")
        ws.cell(t + 2, 1, "Ifo (%)"); ws.cell(t + 2, 2, f"=100*B{t+1}/B{t}")
        ws.cell(t + 3, 1, "Suma R"); ws.cell(t + 3, 2, f"=SUM(C{a}:C{b})")
        ws.cell(t + 4, 1, "Suma R*X"); ws.cell(t + 4, 2, f"=SUM(F{a}:F{b})")
        ws.cell(t + 5, 1, "Ifs original (%)"); ws.cell(t + 5, 2, f"=100*B{t+4}/B{t+3}")
        ws.cell(t + 6, 1, "Smax"); ws.cell(t + 6, 2, f'=SUMIF(C{a}:C{b},">0")')
        ws.cell(t + 7, 1, "Smin"); ws.cell(t + 7, 2, f'=SUMIF(C{a}:C{b},"<0")')
        ws.cell(t + 8, 1, "Ifs* normalizado (%)"); ws.cell(t + 8, 2, f"=100*(B{t+4}-B{t+7})/(B{t+6}-B{t+7})")
        ws.cell(t + 9, 1, "IDL* (alpha 0.5)"); ws.cell(t + 9, 2, f"=(0.5*B{t+2}+0.5*B{t+8})/100")
        ws.cell(t + 10, 1, "IDL original (alpha 0.5)"); ws.cell(t + 10, 2, f"=(0.5*B{t+2}+0.5*B{t+5})/100")

rest = []
for k, v in R["restricciones"].items():
    if v:
        rest.append([k] + [v[x] for x in v])
hoja("Restricciones", ["Configuracion"] + list(next(iter(R["restricciones"].values())).keys()), rest, [14] + [18] * 10,
     "H1 contorno; H2 asignacion completa sin solape; H3 contiguidad; H4 acceso en 7; H5 7 limita con 1 y 3; H6 2-3 contiguas; "
     "H7 rutas vehiculares; H8 evacuacion de 8 al acceso sin cruzar 1-3; H9 rutas peatonales y de evacuacion.")

reg = json.load(open(os.path.join(RES, "registro_construccion_corelap.json"), encoding="utf-8"))
filas = []
for k, pasos in reg.items():
    if k == "P0":
        continue
    for p in pasos:
        filas.append([k, p.get("paso"), p.get("area"), p.get("modo"), p.get("motivo"), p.get("tcr"), p.get("semilla"),
                      p.get("PR"), p.get("PR_frontera"), p.get("perimetro_aristas"), p.get("semillas_evaluadas"),
                      p.get("colocaciones_validas"), p.get("celdas")])
hoja("Registro_CORELAP", ["Configuracion", "Paso", "Area", "Modo", "Motivo de seleccion", "TCR", "Semilla", "PR", "PR frontera",
                          "Perimetro", "Semillas evaluadas", "Colocaciones validas", "Celdas"], filas,
     [12, 6, 6, 34, 20, 6, 8, 6, 10, 9, 10, 11, 7])

cel = [[i, G["xy"][i][0], G["xy"][i][1]] + [(G["distribuciones"][k][i] if G["distribuciones"][k] else None) for k in G["distribuciones"]]
       for i in range(G["n_celdas"])]
hoja("Celdas_distribuciones", ["Celda", "x (u.r.)", "y (u.r.)"] + list(G["distribuciones"].keys()), cel, [7, 9, 9] + [6] * 7,
     f"Asignacion de cada celda de {G['h']} u.r. a un area (configuracion base).")

# ------------------------------------------------------------------ Analisis complementarios (revision integrada)
def hoja_csv(nombre, ruta, nota, ancho=14):
    filas = leer(ruta)
    hoja(nombre, filas[0], [[num(v) for v in f] for f in filas[1:]], [ancho] * len(filas[0]), nota)


for clave, nombre, nota in (
        ("punto_transferencia", "Sens_transferencia", "Sensibilidad de LDveh al punto de transferencia: centroide (base) frente a frente mas cercano. Resultado calculado (analisis_complementarios_BIOCRETO.py)."),
        ("adyacencia_tolerancia", "Sens_adyacencia", "Adyacencia por tolerancia de distancia entre centros de celda (2.5 = regla base; 3.6 cuenta el contacto en esquina). Resultado calculado."),
        ("escala_semantica", "Sens_escala_R", "Escala R por significado (A 10, E 7.5, I 5, O 2, U 0, X -10) frente a la base ordinal (I 3). Resultado calculado."),
        ("intensidad_actividad8", "Sens_actividad8", "Intensidades TM con y sin el tiempo de la actividad 8 en el par 1-2. Resultado calculado."),
        ("penalizacion_peatonal", "Sens_penal_peaton", "Penalizacion peatonal del area 7 entre 1 y 5 (base 2). Resultado calculado.")):
    hoja_csv(nombre, os.path.join(RES, f"complementarios_{clave}.csv"), nota)

RF = os.path.join(AQUI, "analisis_complementarios", "refuerzo", "resultados")
hoja_csv("Rutas_evacuacion", os.path.join(RES, "evacuacion_rutas_base.csv"),
         "Longitudes modeladas al punto de encuentro, en unidades relativas. Escenario base.", ancho=20)
hoja_csv("Sens_referencias_P0", os.path.join(RES, "sensibilidad_referencias_P0.csv"),
         "Desplazamientos ortogonales de 2.5 u.r. de una referencia de P0 a la vez, con C2b fija.", ancho=19)
for arch, nombre, nota in (
        ("a3_tamano_poblaciones.csv", "Poblaciones_ref", "Poblaciones de referencia generadas con el mismo programa, huellas y restricciones (semilla 20261117). Resultado calculado del refuerzo cuantitativo."),
        ("a3_percentiles.csv", "Percentiles_ref", "Percentil de cada configuracion en su poblacion de referencia (mayor es mejor). Resultado calculado."),
        ("a3_efecto_reglas.csv", "Delta_Cliff", "Efecto de la colocacion por puntaje frente a la aleatoria: delta de Cliff con IC bootstrap del 95 %. Descriptivo, no prueba de significancia."),
        ("a3_concordancia.csv", "Spearman_IDL", "Correlacion de Spearman entre IDL* y metricas que no intervienen en la construccion."),
        ("a3_dominan_a_C2b.csv", "Dominan_C2b", "Distribuciones factibles que dominan a C2b en IDL*, LDveh, LDped y distancia 8-acceso."),
        ("a4_aceptabilidad_rango.csv", "Prob_rango", "Frecuencias de rango (SMAA) en las 32 768 filas de la matriz A, bajo los supuestos de muestreo."),
        ("a4_sobol.csv", "Sobol", "Índices de Sobol por grupo, con dos matrices base y cinco híbridas de 32 768 filas cada una."),
        ("a5_resumen.csv", "Robustez_secuencias", "Secuencias de seleccion fijas aplicadas a las 28 reconstrucciones.")):
    hoja_csv(nombre, os.path.join(RF, arch), nota)

out = os.path.join(AQUI, "base_datos_BIOCRETO.xlsx")
# Ortografia: las cadenas del modelo se escriben sin tildes; aqui se restituyen en las celdas de texto.
import re as _re
_TILDES = {"anade": "añade", "senales": "señales", "diseno": "diseño", "peaton": "peatón", "camion": "camión",
           "almacen": "almacén", "cucharon": "cucharón", "nucleo": "núcleo", "poligono": "polígono",
           "simbolo": "símbolo", "simbolos": "símbolos", "transito": "tránsito", "ambito": "ámbito",
           "unico": "único", "numero": "número", "codigo": "código", "parametro": "parámetro",
           "perimetro": "perímetro", "reticula": "retícula", "tecnica": "técnica", "critica": "crítica",
           "fisica": "física", "clasico": "clásico", "grafico": "gráfico", "graficos": "gráficos",
           "historicos": "históricos", "sinteticos": "sintéticos", "hipoteticas": "hipotéticas",
           "aritmeticas": "aritméticas", "hipotesis": "hipótesis", "guia": "guía", "lejania": "lejanía",
           "ortografia": "ortografía", "geometria": "geometría", "vehiculo": "vehículo", "area": "área",
           "areas": "áreas", "macroarea": "macroárea", "contiguidad": "contigüidad", "validas": "válidas",
           "formulas": "fórmulas", "vacia": "vacía", "articulo": "artículo", "evalua": "evalúa"}


def _tilde(m):
    w = m.group(0)
    b = w.lower()
    r = _TILDES.get(b)
    if r is None:
        if _re.fullmatch(r"[a-z]+[cs]ion", b):
            r = b[:-2] + "ón"
        else:
            return w
    return r.upper() if w.isupper() and len(w) > 1 else (r[0].upper() + r[1:] if w[0].isupper() else r)


for _ws in wb:
    for _row in _ws.iter_rows():
        for _c in _row:
            if isinstance(_c.value, str) and not _c.value.startswith("="):
                _c.value = _re.sub(r"(?<![\w./])[A-Za-z]+(?![\w.]*[_/]|\.(?:py|json|csv|xlsx|docx|md))", _tilde, _c.value)

wb.save(out)
print("guardado", out)
