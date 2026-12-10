# -*- coding: utf-8 -*-
"""Indicadores clave de BIOCRETO: situacion actual (P0) frente a la propuesta (C2b).

Genera, a partir de los resultados ya calculados por el modelo (no vuelve a
ejecutar CORELAP ni recalcula indicadores):
  - tabla_indicadores_clave.csv   (valores con su archivo de origen)
  - tabla_indicadores_clave.md    (tabla lista para el manuscrito en Markdown)
  - fig_indicadores_clave.{svg,pdf,png}          (ancho de pagina, 17 cm)
  - fig_indicadores_clave_columna.{svg,pdf,png}  (ancho de columna, 8.4 cm)

Uso:  python indicadores_clave.py [carpeta_salida_BIOCRETO] [carpeta_destino]
Por defecto lee la carpeta superior (si el script esta dentro del paquete) o ../../salida_BIOCRETO
y escribe junto a este archivo.
"""
import csv
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
import matplotlib.transforms as mtransforms
from matplotlib.patches import Patch
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
PAQUETE_DEF = os.path.normpath(os.path.join(AQUI, "..")) if os.path.exists(
    os.path.join(AQUI, "..", "modelo_corelap_BIOCRETO.py")) else os.path.normpath(
    os.path.join(AQUI, "..", "..", "salida_BIOCRETO"))  # dentro del paquete: la carpeta superior
BASE = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else PAQUETE_DEF
DEST = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else AQUI
os.makedirs(DEST, exist_ok=True)

RES = os.path.join(BASE, "resultados")
REF = os.path.join(BASE, "analisis_complementarios", "refuerzo", "resultados")
ACTUAL, PROPUESTA = "P0", "C2b"


# ---------------------------------------------------------------------------
# 1. Lectura de resultados del modelo
# ---------------------------------------------------------------------------
def leer_csv(ruta, clave):
    with open(ruta, encoding="utf-8") as f:
        return {fila[clave]: fila for fila in csv.DictReader(f)}


res = leer_csv(os.path.join(BASE, "resultados_BIOCRETO.csv"), "configuracion")
P = json.load(open(os.path.join(BASE, "parametros_BIOCRETO.json"), encoding="utf-8"))
G = json.load(open(os.path.join(RES, "geometria_y_distribuciones.json"), encoding="utf-8"))
sens_ev = leer_csv(os.path.join(RES, "resumen_sensibilidad_evaluacion.csv"), "configuracion")
gan_ev = leer_csv(os.path.join(RES, "ganadores_sensibilidad_evaluacion.csv"), "configuracion")
sens_co = leer_csv(os.path.join(RES, "resumen_sensibilidad_construccion.csv"), "configuracion")
comp = json.load(open(os.path.join(RES, "complementarios_resumen.json"), encoding="utf-8"))
glob = leer_csv(os.path.join(REF, "a4_aceptabilidad_rango.csv"), "")
glob_res = json.load(open(os.path.join(REF, "a4_resumen.json"), encoding="utf-8"))
with open(os.path.join(REF, "a3_percentiles.csv"), encoding="utf-8") as f:
    pct = {(r["configuracion"], r["poblacion"], r["metrica"]): r for r in csv.DictReader(f)}


def v(conf, col):
    return float(res[conf][col])


def i(conf, col):
    return int(round(float(res[conf][col])))


# Comprobaciones de coherencia: los valores leidos se reconstruyen con sus definiciones
alpha = P["evaluacion_base"]["alpha"]
flujo = P["flujos_por_pedido"][P["evaluacion_base"]["intensidad"]]          # F-DU
for c in (ACTUAL, PROPUESTA):
    F = np.array(G["fronteras"][c])
    adyacente = {k: F[int(k[0]), int(k[2])] >= P["geometria"]["adyacencia_min_aristas"] for k in flujo}
    ifo = 100 * sum(t for k, t in flujo.items() if adyacente[k]) / sum(flujo.values())
    assert abs(ifo - v(c, "Ifo")) < 1e-4, (c, ifo)
    ld = 3 * v(c, "d_acceso_3") + 14 * v(c, "d_cargador_1_2")
    assert abs(ld - v(c, "LD_veh_DU")) < 1e-4, (c, ld)
    idl = (alpha * v(c, "Ifo") + (1 - alpha) * v(c, "Ifs_norm")) / 100
    assert abs(idl - v(c, "IDL_norm")) < 1e-5, (c, idl)
    assert res[c]["factible"] == "True"


# ---------------------------------------------------------------------------
# 2. Tabla
# ---------------------------------------------------------------------------
MENOS = "−"


def num(x, d=2):
    s = f"{x:,.{d}f}" if abs(x) >= 10000 else f"{x:.{d}f}"   # separador de miles solo desde 5 cifras, como el articulo
    s = s.replace(",", "\u00a0")
    return s.replace("-", MENOS)


def signo(x, d=2, suf=""):
    s = f"{abs(x):.{d}f}{suf}"
    return ("+" if x > 0 else MENOS if x < 0 else "") + s


def rel(a, b):
    return signo(100 * (b - a) / a, 1, "\u00a0%")


def de(a, b):
    return f"{a} de {b}"


R_RES = "resultados_BIOCRETO.csv"
filas = []   # (grupo, indicador, actual, propuesta, cambio, fuente)


def fila(grupo, ind, act, prop, cambio, fuente):
    filas.append(dict(grupo=grupo, indicador=ind, actual=act, propuesta=prop, cambio=cambio, fuente=fuente))


g = "Flujo de materiales"
a, b = v(ACTUAL, "Ifo"), v(PROPUESTA, "Ifo")
fila(g, "Flujo entre áreas contiguas, Ifo (%)", num(a), num(b), signo(b - a, 2, "\u00a0pp"), R_RES + ": Ifo")
a, b = v(ACTUAL, "d_cargador_1_2"), v(PROPUESTA, "d_cargador_1_2")
fila(g, "Recorrido del cargador acopio–tolvas, d(1, 2) (u.r.)", num(a), num(b), rel(a, b), R_RES + ": d_cargador_1_2")
a, b = v(ACTUAL, "d_acceso_3"), v(PROPUESTA, "d_acceso_3")
fila(g, "Recorrido del mixer acceso–zona de carga, d(acceso, 3) (u.r.)", num(a), num(b), rel(a, b), R_RES + ": d_acceso_3")
a, b = v(ACTUAL, "LD_veh_DU"), v(PROPUESTA, "LD_veh_DU")
fila(g, "Carga–distancia vehicular, LDveh D-U (mov·u.r.)", num(a), num(b), rel(a, b), R_RES + ": LD_veh_DU")
a, b = v(ACTUAL, "LD_veh_DA"), v(PROPUESTA, "LD_veh_DA")
fila(g, "Carga–distancia vehicular, LDveh D-A (mov·u.r.)", num(a), num(b), rel(a, b), R_RES + ": LD_veh_DA")

g = "Relaciones de cercanía e índice global"
a, b = i(ACTUAL, "A_cumplidas"), i(PROPUESTA, "A_cumplidas")
fila(g, "Relaciones A satisfechas", de(a, i(ACTUAL, "A_total")), de(b, i(PROPUESTA, "A_total")), signo(b - a, 0), R_RES + ": A_cumplidas")
a, b = i(ACTUAL, "X_presentes"), i(PROPUESTA, "X_presentes")
fila(g, "Relaciones X presentes", de(a, i(ACTUAL, "X_total")), de(b, i(PROPUESTA, "X_total")), signo(b - a, 0), R_RES + ": X_presentes")
a, b = v(ACTUAL, "Ifs_norm"), v(PROPUESTA, "Ifs_norm")
fila(g, "Índice de relaciones, Ifs* (%)", num(a), num(b), signo(b - a, 2, "\u00a0pp"), R_RES + ": Ifs_norm")
a, b = v(ACTUAL, "IDL_norm"), v(PROPUESTA, "IDL_norm")
fila(g, "IDL* (0–1; α = 0.5)", num(a, 3), num(b, 3), signo(b - a, 3), R_RES + ": IDL_norm")

g = "Circulación de personas y evacuación"
a, b = v(ACTUAL, "LD_ped"), v(PROPUESTA, "LD_ped")
fila(g, "Carga–distancia peatonal, LDped (mov·u.r.)", num(a), num(b), rel(a, b), R_RES + ": LD_ped")
a, b = v(ACTUAL, "L7_ped"), v(PROPUESTA, "L7_ped")
fila(g, "Recorrido peatonal dentro del patio, L7 (mov·u.r.)", num(a), num(b), rel(a, b), R_RES + ": L7_ped")
a, b = i(ACTUAL, "evac_rutas_que_cruzan_7"), i(PROPUESTA, "evac_rutas_que_cruzan_7")
fila(g, "Rutas de evacuación que cruzan el patio", de(a, i(ACTUAL, "evac_rutas_total")), de(b, i(PROPUESTA, "evac_rutas_total")),
     signo(b - a, 0), R_RES + ": evac_rutas_que_cruzan_7")
a, b = v(ACTUAL, "d_8_acceso"), v(PROPUESTA, "d_8_acceso")
fila(g, "Distancia del punto de encuentro al acceso (u.r.)", num(a), num(b), rel(a, b), R_RES + ": d_8_acceso")

g = "Factibilidad y robustez"
hk = [k for k in res[ACTUAL] if k.startswith("H")]
na = sum(res[ACTUAL][k] == "True" for k in hk)
nb = sum(res[PROPUESTA][k] == "True" for k in hk)
fila(g, "Restricciones H1–H9 cumplidas", de(na, len(hk)), de(nb, len(hk)), "sin cambio" if na == nb else signo(nb - na, 0),
     R_RES + ": H1-H9")
pa = float(pct[(ACTUAL, "AZAR_RES", "IDL*")]["percentil"])
pb = float(pct[(PROPUESTA, "AZAR_RES", "IDL*")]["percentil"])
n_azar = int(pct[(ACTUAL, "AZAR_RES", "IDL*")]["n"])
fila(g, f"Percentil del IDL* entre {n_azar} distribuciones factibles aleatorias",
     num(pa, 1), num(pb, 1), signo(pb - pa, 1), "analisis_complementarios/refuerzo/resultados/a3_percentiles.csv (AZAR_RES)")
n_ev = int(sens_ev[PROPUESTA]["escenarios"])
k_ev = round(float(sens_ev[PROPUESTA]["fraccion_IDLnorm_mayor_que_P0"]) * n_ev)
n_co = int(sens_co[PROPUESTA]["configuraciones"])
k_co = round(float(sens_co[PROPUESTA]["fraccion_IDLnorm_mayor_que_P0"]) * int(sens_co[PROPUESTA]["factibles"]))
n_gl = int(glob_res["N_muestra"])
k_gl = round(float(glob[PROPUESTA]["P_supera_P0"]) * n_gl)
f_gl = lambda x: f"{x:,}".replace(",", "\u00a0")
todos = (k_ev == n_ev) and (k_co == n_co) and (k_gl == n_gl)
fila(g, f"Escenarios de sensibilidad con IDL* mayor que en P0 ({n_ev}; {n_co}; {f_gl(n_gl)})", "—",
     "100\u00a0%" if todos else f"{k_ev}/{n_ev}; {k_co}/{n_co}; {f_gl(k_gl)}/{f_gl(n_gl)}", "—",
     "resultados/resumen_sensibilidad_evaluacion.csv; resumen_sensibilidad_construccion.csv; refuerzo/a4_aceptabilidad_rango.csv")

# Valores citados en la nota de la tabla
frente = comp["A_punto_transferencia"]["base"][PROPUESTA]
nota_vals = dict(
    frente_DU=frente["cambio_LDveh_DU_frente"], frente_DA=frente["cambio_LDveh_DA_frente"],
    idl_orig_a=v(ACTUAL, "IDL_orig"), idl_orig_b=v(PROPUESTA, "IDL_orig"),
    gana_ev=int(gan_ev[PROPUESTA]["escenarios_con_mayor_IDLnorm"]), n_ev=n_ev,
    gana_gl=100 * float(glob[PROPUESTA]["rango_1"]),
    x0_rec=round(float(sens_co[PROPUESTA]["fraccion_X_cero"]) * n_co), n_co=n_co,
)

with open(os.path.join(DEST, "tabla_indicadores_clave.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["grupo", "indicador", "actual", "propuesta", "cambio", "fuente"])
    w.writeheader()
    for r in filas:
        w.writerow({k: (r[k].replace("\u00a0", " ") if isinstance(r[k], str) else r[k]) for k in r})

md = ["Table: Tabla N. Indicadores clave de la distribución actual (P0) y de la propuesta (C2b) en el escenario base "
      "(α = 0.5, escala R = PG10, intensidades F-DU, matriz M0, adyacencia ≥ 1 arista). "
      "u.r.: unidades relativas; mov·u.r.: movimientos por pedido × u.r.; pp: puntos porcentuales.",
      "",
      "| Indicador | Actual (P0) | Propuesta (C2b) | Cambio |",
      "|:--------------------------|--------:|--------:|--------:|"]
grupo = None
for r in filas:
    if r["grupo"] != grupo:
        grupo = r["grupo"]
        md.append(f"| ***{grupo}*** | | | |")
    md.append(f"| {r['indicador'].replace('*', chr(92) + '*')} | {r['actual']} | {r['propuesta']} | {r['cambio']} |")
md += ["",
       "*Nota:* los cambios de distancias y carga–distancias son relativos a P0; los de índices, diferencias absolutas. "
       "Todos los indicadores mejoran o se mantienen, salvo la distancia del punto de encuentro al acceso. "
       f"Con el punto de transferencia en el frente más cercano, LDveh baja {num(abs(nota_vals['frente_DU']), 1)}\u00a0% (D-U) "
       f"y {num(abs(nota_vals['frente_DA']), 1)}\u00a0% (D-A). "
       f"El IDL original (sin normalizar) pasa de {num(nota_vals['idl_orig_a'], 3)} a {num(nota_vals['idl_orig_b'], 3)}, "
       "fuera del intervalo [0, 1]; por eso se compara con IDL\\*. "
       "La ausencia de relaciones X de C2b no se mantiene si se cuenta el contacto en esquina y solo se reprodujo en "
       f"{nota_vals['x0_rec']} de {nota_vals['n_co']} reconstrucciones geométricas. "
       f"Escenarios de sensibilidad: {nota_vals['n_ev']} combinaciones de evaluación, {nota_vals['n_co']} reconstrucciones "
       f"geométricas y {f_gl(n_gl)} escenarios de sensibilidad global; C2b fue la mejor configuración en "
       f"{nota_vals['gana_ev']} de {nota_vals['n_ev']} y en el {num(nota_vals['gana_gl'], 1)}\u00a0% de los globales.",
       ""]
with open(os.path.join(DEST, "tabla_indicadores_clave.md"), "w", encoding="utf-8") as f:
    f.write("\n".join(md))


# ---------------------------------------------------------------------------
# 3. Figura
# ---------------------------------------------------------------------------
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7.5, "axes.edgecolor": "#52514e",
                     "axes.linewidth": 0.6, "svg.fonttype": "none", "pdf.fonttype": 42,
                     "xtick.color": "#52514e", "ytick.color": "#0b0b0b",
                     "xtick.major.width": 0.6, "ytick.major.size": 0, "xtick.major.size": 2.5})
TXT, TXT2, GRID, FONDO = "#0b0b0b", "#52514e", "#d9d8d4", "#ffffff"
C1, C2 = "#2a78d6", "#eb6834"          # mismas series que las figuras del articulo
FILAS = [PROPUESTA, ACTUAL]             # de abajo arriba: P0 arriba
ETIQ = {ACTUAL: "Actual (P0)", PROPUESTA: "Propuesta (C2b)"}


def paneles():
    d = {}
    # (a) flujo de materiales: carga-distancia vehicular por flujo (D-U)
    t12, t3 = 14, 3   # movimientos por pedido del cargador y del mixer (F-DU, Tabla de intensidades)
    d["a"] = dict(
        titulo="(a) Flujo de materiales\nLDveh por pedido, D-U (mov·u.r.)",
        seg={c: [t12 * v(c, "d_cargador_1_2"), t3 * v(c, "d_acceso_3")] for c in FILAS},
        nombres=[f"Cargador, acopio→tolvas ({t12} mov.)", f"Mixer, acceso↔carga ({t3} mov.)"],
        total=lambda c: v(c, "LD_veh_DU"), fmt=lambda x: f"{x:.0f}", xmax=None, umbral=None,
        cambio=lambda: rel(v(ACTUAL, "LD_veh_DU"), v(PROPUESTA, "LD_veh_DU")).replace("\u00a0", " "))
    # (b) IDL* y su composicion
    d["b"] = dict(
        titulo=f"(b) Índice de desempeño IDL*\nα·Ifo + (1 − α)·Ifs*, α = {alpha:g}",
        seg={c: [alpha * v(c, "Ifo") / 100, (1 - alpha) * v(c, "Ifs_norm") / 100] for c in FILAS},
        nombres=["Flujo, α·Ifo", "Relaciones, (1 − α)·Ifs*"],
        total=lambda c: v(c, "IDL_norm"), fmt=lambda x: f"{x:.3f}", xmax=1.0, umbral=None, holgura=1.50,
        cambio=lambda: signo(v(PROPUESTA, "IDL_norm") - v(ACTUAL, "IDL_norm"), 3))
    # (c) circulacion peatonal: parte del recorrido que atraviesa el patio vehicular
    d["c"] = dict(
        titulo="(c) Circulación de personas\nLDped por pedido (mov·u.r.)",
        seg={c: [v(c, "LD_ped") - v(c, "L7_ped"), v(c, "L7_ped")] for c in FILAS},
        nombres=["Fuera del patio", "Dentro del patio, L7"],
        total=lambda c: v(c, "LD_ped"), fmt=lambda x: f"{x:.0f}", xmax=None, umbral=None,
        cambio=lambda: rel(v(ACTUAL, "LD_ped"), v(PROPUESTA, "LD_ped")).replace("\u00a0", " "))
    return d


def dibujar(ax, p, etiquetas_y=True, alto=0.56):
    xmax = p["xmax"] or 1.0 * max(p["total"](c) for c in FILAS)
    ax.set_xlim(0, xmax * p.get("holgura", 1.55))
    if p["xmax"]:
        ticks = np.linspace(0, p["xmax"], 6)
    else:
        ticks = [t for t in matplotlib.ticker.MaxNLocator(4).tick_values(0, xmax) if t <= xmax * 1.10]
    ax.set_xticks(ticks)
    ax.spines["bottom"].set_bounds(0, ticks[-1])
    ax.set_ylim(-0.6, 1.6)
    for y, c in enumerate(FILAS):
        x0 = 0.0
        for k, w in enumerate(p["seg"][c]):
            if w <= 0:
                continue
            ax.barh(y, w, left=x0, height=alto, color=(C1, C2)[k], edgecolor=FONDO, linewidth=1.0, zorder=3)
            x0 += w
        tot = p["total"](c)
        txt = p["fmt"](tot) + (f"  ({p['cambio']()})" if c == PROPUESTA else "")
        ax.text(tot + 0.015 * xmax, y, txt, va="center", ha="left", color=TXT, fontsize=7.2, zorder=4)
    if p["umbral"] is not None:
        ax.axvline(p["umbral"], color=TXT2, lw=0.7, ls=(0, (3, 2)), zorder=2)
        ax.text(p["umbral"] + 0.02, 1.45, f"umbral {p['umbral']:g}", ha="left", va="center", color=TXT2, fontsize=6.5)
    ax.set_yticks(range(len(FILAS)))
    ax.set_yticklabels([ETIQ[c] for c in FILAS] if etiquetas_y else [], fontsize=7.4)
    ax.xaxis.grid(True, color=GRID, lw=0.5, zorder=0)
    ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(axis="x", labelsize=6.8)
    ax.set_title(p["titulo"], loc="left", fontsize=7.6, color=TXT, pad=4)
    ax.legend(handles=[Patch(facecolor=C1, label=p["nombres"][0]), Patch(facecolor=C2, label=p["nombres"][1])],
              loc="upper left", bbox_to_anchor=(0, 0), ncol=1, frameon=False, fontsize=6.7,
              bbox_transform=mtransforms.offset_copy(ax.transAxes, fig=ax.figure, x=0, y=-15, units="points"),
              handlelength=1.1, handleheight=0.9, borderaxespad=0, labelspacing=0.3)


def guardar(fig, nombre):
    for ext in ("svg", "pdf"):
        fig.savefig(os.path.join(DEST, f"{nombre}.{ext}"), bbox_inches="tight", facecolor=FONDO)
    fig.savefig(os.path.join(DEST, f"{nombre}.png"), dpi=300, bbox_inches="tight", facecolor=FONDO)
    plt.close(fig)


CM = 1 / 2.54
pp = paneles()

# Ancho de pagina: tres paneles en una fila
fig, axs = plt.subplots(1, 3, figsize=(17.0 * CM, 5.4 * CM), gridspec_kw=dict(wspace=0.13))
for k, ax in zip("abc", axs):
    dibujar(ax, pp[k], etiquetas_y=(k == "a"))
fig.subplots_adjust(left=0.115, right=0.995, top=0.80, bottom=0.36)
guardar(fig, "fig_indicadores_clave")

# Ancho de columna: tres paneles apilados
fig, axs = plt.subplots(3, 1, figsize=(8.4 * CM, 10.6 * CM), gridspec_kw=dict(hspace=1.45))
for k, ax in zip("abc", axs):
    dibujar(ax, pp[k], etiquetas_y=True)
fig.subplots_adjust(left=0.25, right=0.97, top=0.93, bottom=0.12)
guardar(fig, "fig_indicadores_clave_columna")

print("Tabla y figuras escritas en", DEST)
for r in filas:
    print(f"  {r['indicador']:<75} {r['actual']:>12} {r['propuesta']:>26} {r['cambio']:>12}")
print("Nota:", nota_vals)
