# -*- coding: utf-8 -*-
"""Figuras del articulo BIOCRETO (SVG y PDF vectoriales + PNG 300 ppp).
Ejecutar despues de modelo_corelap_BIOCRETO.py:  python figuras_BIOCRETO.py
"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, FancyBboxPatch, Circle, Rectangle
from matplotlib.lines import Line2D
import numpy as np
import pandas as pd

AQUI = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(AQUI, "resultados")
FIG = os.path.join(AQUI, "figuras")
os.makedirs(FIG, exist_ok=True)

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.5, "axes.edgecolor": "#52514e",
                     "axes.linewidth": 0.6, "svg.fonttype": "none", "pdf.fonttype": 42})
TXT, TXT2, GRID = "#0b0b0b", "#52514e", "#d9d8d4"
SERIE = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6", "#e34948"]
# Color por area (identidad fija; el numero rotulado garantiza lectura sin color)
COLOR_AREA = {1: "#eda100", 2: "#2a78d6", 3: "#e34948", 4: "#6250d6", 5: "#eb6834", 6: "#1baf7a", 7: "#cfcdc6", 8: "#008300"}
NOMBRE_CORTO = {1: "Agregados", 2: "Tolvas/dosif.", 3: "Mezclado/mixers", 4: "Laboratorio",
                5: "Adm./comedor", 6: "Almacén", 7: "Patio/tránsito", 8: "P. encuentro"}

G = json.load(open(os.path.join(RES, "geometria_y_distribuciones.json"), encoding="utf-8"))
P = json.load(open(os.path.join(AQUI, "parametros_BIOCRETO.json"), encoding="utf-8"))
XY = np.array(G["xy"])
H = G["h"]
CONT = np.array(G["contorno"])
ACC = P["geometria"]["acceso_rel"]


def guardar(fig, nombre):
    for ext in ("svg", "pdf"):
        fig.savefig(os.path.join(FIG, f"{nombre}.{ext}"), bbox_inches="tight")
    fig.savefig(os.path.join(FIG, f"{nombre}.png"), dpi=300, bbox_inches="tight")
    plt.close(fig)


def dibujar_distribucion(ax, lab, rutas=None, titulo="", rotulo_tipo=""):
    lab = np.array(lab)
    for a in range(1, 9):
        m = lab == a
        for x, y in XY[m]:
            ax.add_patch(Rectangle((x - H / 2, y - H / 2), H, H, facecolor=COLOR_AREA[a], edgecolor="none",
                                   alpha=0.55 if a != 7 else 0.6, lw=0))
    # bordes entre areas
    ij = np.array(G["ij"])
    idx = {(int(i), int(j)): k for k, (i, j) in enumerate(ij)}
    segs = []
    for k, (i, j) in enumerate(ij):
        for di, dj, seg in ((1, 0, ((XY[k, 0] + H / 2, XY[k, 1] - H / 2), (XY[k, 0] + H / 2, XY[k, 1] + H / 2))),
                            (0, 1, ((XY[k, 0] - H / 2, XY[k, 1] + H / 2), (XY[k, 0] + H / 2, XY[k, 1] + H / 2)))):
            o = idx.get((int(i) + di, int(j) + dj))
            if o is not None and lab[o] != lab[k]:
                segs.append(seg)
    for (x0, y0), (x1, y1) in segs:
        ax.plot([x0, x1], [y0, y1], color="#ffffff", lw=0.9, solid_capstyle="butt")
    ax.add_patch(Polygon(CONT, closed=True, fill=False, edgecolor="#1c2b4a", lw=1.1))
    if rutas:
        for v in rutas["vehiculares"]:
            if v["ruta"]:
                r = XY[v["ruta"]]
                ax.plot(r[:, 0], r[:, 1], color="#0b0b0b", lw=1.3, ls="-", zorder=5)
        for v in rutas["peatonales"]:
            if v["ruta"]:
                r = XY[v["ruta"]]
                ax.plot(r[:, 0], r[:, 1], color="#6250d6", lw=1.2, ls=(0, (3, 1.6)), zorder=6)
        for v in rutas["evacuacion"]:
            if v["ruta"] and v["d"] == "8":
                r = XY[v["ruta"]]
                ax.plot(r[:, 0], r[:, 1], color="#008300", lw=1.0, ls=(0, (0.8, 1.4)), zorder=6)
    for a in range(1, 9):
        m = lab == a
        if m.any():
            c = XY[m].mean(axis=0)
            # para areas no convexas se usa la celda mas cercana al centroide
            k = np.argmin(np.hypot(XY[m, 0] - c[0], XY[m, 1] - c[1]))
            c = XY[m][k]
            ax.text(c[0], c[1], str(a), ha="center", va="center", fontsize=9, fontweight="bold", color=TXT, zorder=8,
                    bbox=dict(boxstyle="circle,pad=0.18", fc="white", ec="#1c2b4a", lw=0.6))
    ax.plot(*ACC, marker="*", ms=11, color="#0b0b0b", mec="white", mew=0.6, zorder=9)
    ax.set_aspect("equal")
    ax.set_xlim(-4, 104)
    ax.set_ylim(-4, 156)
    ax.set_xticks([0, 50, 100])
    ax.set_yticks([0, 50, 100, 150])
    ax.tick_params(labelsize=7, colors=TXT2, length=2)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.set_title(titulo, fontsize=8.2, color=TXT, loc="left", pad=3)
    if rotulo_tipo:
        ax.text(0.0, -0.07, rotulo_tipo, transform=ax.transAxes, fontsize=6.6, color=TXT2, va="top")


def leyenda_layout(fig, y=0.0):
    hand = [Rectangle((0, 0), 1, 1, fc=COLOR_AREA[a], alpha=0.6, ec="none") for a in range(1, 9)]
    lab = [f"{a} {NOMBRE_CORTO[a]}" for a in range(1, 9)]
    hand += [Line2D([], [], color="#0b0b0b", lw=1.3), Line2D([], [], color="#6250d6", lw=1.2, ls=(0, (3, 1.6))),
             Line2D([], [], color="#008300", lw=1.0, ls=(0, (0.8, 1.4))),
             Line2D([], [], marker="*", color="#0b0b0b", ls="none", ms=10)]
    lab += ["Ruta vehicular modelada (línea continua)", "Ruta peatonal operativa (trazos)",
            "Ruta de evacuación a 8 (puntos)", "Referencia de acceso"]
    fig.legend(hand, lab, loc="lower center", ncol=4, frameon=False, fontsize=7.5, bbox_to_anchor=(0.5, y))


# ---------------------------------------------------------------- Figura: metodologia
def fig_metodo():
    fig, ax = plt.subplots(figsize=(7.2, 3.3))
    ax.axis("off")
    cajas = [
        (0.02, 0.62, "Registros documentales\nDAP (40 filas), DOP,\nmapa PDF, plan aprobado"),
        (0.26, 0.62, "Datos del proceso\nmovimientos entre áreas\nescenarios T-U/T-A\ny D-U/D-A"),
        (0.50, 0.62, "SLP\nmatriz relacional M0\ny revisión técnica MR"),
        (0.74, 0.62, "Geometría relativa\ncontorno, referencias,\nretícula y participaciones"),
        (0.02, 0.12, "Estado de partida\nreconstruido (P0)\nasignación capacitada"),
        (0.26, 0.12, "CORELAP en Python\nTCR, orden, PR,\nvariantes C1, C2, C3"),
        (0.50, 0.12, "Comprobación\nrestricciones H1-H9\ny rutas modeladas"),
        (0.74, 0.12, "Evaluación\nIDL condicionado, A/X,\ncarga-distancia y\nsensibilidad"),
    ]
    for x, y, t in cajas:
        ax.add_patch(FancyBboxPatch((x, y), 0.225, 0.30, boxstyle="round,pad=0.008,rounding_size=0.015",
                                    fc="#f3f5f9", ec="#1c2b4a", lw=0.8, transform=ax.transAxes))
        ax.text(x + 0.1125, y + 0.15, t, ha="center", va="center", fontsize=6.6, color=TXT, transform=ax.transAxes)
    flechas = [((0.24, 0.77), (0.26, 0.77)), ((0.48, 0.77), (0.50, 0.77)), ((0.72, 0.77), (0.74, 0.77)),
               ((0.24, 0.27), (0.26, 0.27)), ((0.48, 0.27), (0.50, 0.27)),
               ((0.72, 0.27), (0.74, 0.27))]
    for (x0, y0), (x1, y1) in flechas:
        ax.annotate("", xy=(x1, y1), xytext=(x0, y0), xycoords="axes fraction",
                    arrowprops=dict(arrowstyle="-|>", color="#52514e", lw=0.8, shrinkA=0, shrinkB=0,
                                    connectionstyle="arc3,rad=0" if y0 == y1 else "arc3,rad=0.0"))
    ax.plot([0.8525, 0.8525, 0.1325, 0.1325], [0.62, 0.52, 0.52, 0.44], color="#52514e", lw=0.8, transform=ax.transAxes)
    ax.annotate("", xy=(0.1325, 0.425), xytext=(0.1325, 0.45), xycoords="axes fraction",
                arrowprops=dict(arrowstyle="-|>", color="#52514e", lw=0.8, shrinkA=0, shrinkB=0))
    guardar(fig, "fig01_flujo_metodologico")


# ---------------------------------------------------------------- Figura: DOP
def fig_dop():
    fig, ax = plt.subplots(figsize=(7.2, 9.4))
    ax.axis("off")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 132)

    def rot(x, y, t, ref):
        ax.text(x + 3.3, y, t + (f"  [{ref}]" if ref else ""), ha="left", va="center", fontsize=6.9, zorder=4)

    def op(x, y, k, t, ref=""):
        ax.add_patch(Circle((x, y), 2.3, fc="white", ec=TXT, lw=0.9, zorder=3))
        ax.text(x, y, k, ha="center", va="center", fontsize=6.4, zorder=4)
        rot(x, y, t, ref)

    def ins(x, y, k, t, ref=""):
        ax.add_patch(Rectangle((x - 2.2, y - 2.2), 4.4, 4.4, fc="white", ec=TXT, lw=0.9, zorder=3))
        ax.text(x, y, k, ha="center", va="center", fontsize=6.4, zorder=4)
        rot(x, y, t, ref)

    def comb(x, y, k, t, ref=""):
        ax.add_patch(Rectangle((x - 2.5, y - 2.5), 5.0, 5.0, fc="white", ec=TXT, lw=0.9, zorder=3))
        ax.add_patch(Circle((x, y), 2.3, fc="white", ec=TXT, lw=0.9, zorder=3))
        ax.text(x, y, k, ha="center", va="center", fontsize=5.0, zorder=4)
        rot(x, y, t, ref)

    def v(x, y0, y1):
        ax.plot([x, x], [y0, y1], color=TXT, lw=0.8, zorder=1)

    ax.text(42, 130, "Recepción e inspección general de materias primas  [DAP 1-2]", fontsize=7.4, ha="center")
    v(42, 128, 125.5)
    xa, xc, xw, xd = 6, 30, 54, 78
    ax.plot([xa, xd], [125.5, 125.5], color=TXT, lw=0.8, zorder=1)
    for x, t in ((xa, "Agregados"), (xc, "Cemento"), (xw, "Agua"), (xd, "Aditivo")):
        v(x, 125.5, 99)
        ax.text(x + 1.0, 123.3, t, fontsize=7.8, fontweight="bold", ha="left", zorder=4,
                bbox=dict(fc="white", ec="none", pad=0.6))
    op(xa, 117, "1", "Descarga", "DAP 3"); ins(xa, 110, "1", "Inspección", "DAP 2")
    ax.text(xa + 3.3, 104.5, "→ acopio  [DAP 4]", fontsize=6.4, color=TXT2)
    op(xc, 117, "2", "Descarga"); ins(xc, 110, "2", "Inspección")
    ax.text(xc + 3.3, 104.5, "→ silo", fontsize=6.4, color=TXT2)
    ins(xw, 117, "3", "Inspección"); op(xw, 110, "3", "Encendido de bomba y\nbombeo al contenedor"); ins(xw, 103, "4", "Nivel")
    ins(xd, 117, "5", "Inspección")
    ax.text(xd + 3.3, 110, "→ almacenamiento", fontsize=6.4, color=TXT2)
    ax.plot([xa, xd], [99, 99], color=TXT, lw=0.8, zorder=1)
    xm = 30
    v(xm, 99, 22)
    seq = [
        ("i", "6", "Verificación del diseño de mezcla", ""),
        ("o", "4", "Abastecimiento de tolvas con cargador frontal", "DAP 7-10"),
        ("i", "7", "Verificación del tipo de agregado en cada tolva", ""),
        ("c", "5/8", "Dosificación y control de peso de agregados", "DAP 14"),
        ("n", "", "Transporte de agregados por faja (transporte; no se simboliza en el DOP)", "DAP 13"),
        ("c", "6/9", "Dosificación y control de peso de cemento", "DAP 15-17"),
        ("c", "7/10", "Dosificación y control de agua y aditivo", "DAP 12, 18"),
        ("o", "8", "Carga de componentes y mezclado en la cuba del mixer", "DAP 11, 13"),
        ("i", "11", "Control del concreto fresco y verificación del slump", "DAP 24-25"),
        ("o", "9", "Completado de carga del mixer", ""),
        ("o", "10", "Elaboración de guía de remisión en administración (apoyo)", "DAP 19-22"),
        ("i", "12", "Verificación de guía, ticket y pedido", ""),
        ("c", "11/13", "Inspección del mixer antes de salida y precinto", "DAP 27"),
        ("o", "12", "Despacho del concreto", "DAP 28"),
    ]
    y = 94
    for tipo, k, t, ref in seq:
        {"o": op, "i": ins, "c": comb}.get(tipo, lambda *a: ax.text(xm + 3.3, y, t + f"  [{ref}]", fontsize=6.4,
                                                                    color=TXT2, va="center", style="italic"))(xm, y, k, t, ref)
        y -= 5.2
    ax.add_patch(Rectangle((2, 3), 96, 16.5, fill=False, ec=TXT2, lw=0.7, ls=(0, (4, 2))))
    ax.text(4, 17.3, "Ciclo externo (fuera del límite de la planta; no atribuible a la redistribución)", fontsize=7, color=TXT2)
    ax.text(4, 13.0, "Transporte a obra → recepción y control en obra → descarga → verificación final  [DAP 29-38]", fontsize=6.9)
    ax.text(4, 8.7, "Retorno a planta; estacionamiento en zona de lavado y lavado de cuba (interno)  [DAP 38-40]", fontsize=6.9)
    ax.text(4, 4.8, "Círculo = operación; cuadrado = inspección; cuadrado con círculo = operación e inspección combinadas (O/I).",
            fontsize=6.4, color=TXT2)
    guardar(fig, "fig04_DOP")


# ---------------------------------------------------------------- Figura: geometria
def fig_geometria():
    fig, ax = plt.subplots(figsize=(4.0, 5.4))
    ax.add_patch(Polygon(CONT, closed=True, fill=True, fc="#f3f5f9", ec="#1c2b4a", lw=1.1))
    ax.scatter(XY[:, 0], XY[:, 1], s=0.6, color="#b9b8b2", lw=0)
    for k, (x, y) in P["geometria"]["referencias_rel"].items():
        ax.plot(x, y, "o", ms=11, mfc="white", mec="#1c2b4a", mew=0.8)
        ax.text(x, y, k, ha="center", va="center", fontsize=8, fontweight="bold")
    ax.plot(*ACC, marker="*", ms=12, color="#0b0b0b")
    ax.text(ACC[0] - 2, ACC[1] + 4, "acceso", fontsize=7, ha="right", color=TXT2)
    for i, (x, y) in enumerate(CONT):
        ax.text(x, y, f"V{i+1}", fontsize=6.5, color=TXT2, ha="right" if x < 50 else "left", va="bottom")
    ax.set_aspect("equal")
    ax.set_xlim(-6, 106)
    ax.set_ylim(-4, 156)
    ax.set_xlabel("x relativo (u.r.)", fontsize=7.5, color=TXT2)
    ax.set_ylabel("y relativo (u.r.)", fontsize=7.5, color=TXT2)
    ax.tick_params(labelsize=7, colors=TXT2)
    ax.grid(color=GRID, lw=0.4)
    ax.set_axisbelow(True)
    guardar(fig, "fig02_geometria_relativa")


# ---------------------------------------------------------------- Figura: distribuciones
def fig_distribuciones():
    res = pd.read_csv(os.path.join(AQUI, "resultados_BIOCRETO.csv")).set_index("configuracion")
    paneles = [("P0", "P0 · partida reconstruida"), ("C1a", "C1a · CORELAP clásico"),
               ("C1b", "C1b · clásico, no factible"), ("C2a", "C2a · área 7 residual"),
               ("C2b", "C2b · área 7 residual"), ("C3a", "C3 · núcleo fijo")]
    fig, axs = plt.subplots(2, 3, figsize=(7.2, 7.9))
    for ax, (k, t) in zip(axs.ravel(), paneles):
        r = res.loc[k]
        tipo = "estado de partida reconstruido" if k == "P0" else "alternativa simulada"
        sub = (f"{tipo}\nA {int(r.A_cumplidas)}/3 · X {int(r.X_presentes)}/2 · IDL* {r.IDL_norm:.3f}")
        dibujar_distribucion(ax, G["distribuciones"][k], G["rutas"].get(k), t, sub)
    leyenda_layout(fig, y=-0.045)
    fig.text(0.5, 0.995, "Unidades relativas (u.r.); mismo contorno, origen, orientación y escala en todos los paneles. "
             "Representación de modelo, no plano ejecutivo.", ha="center", fontsize=7, color=TXT2)
    fig.subplots_adjust(hspace=0.30, wspace=0.22, top=0.95)
    guardar(fig, "fig05_distribuciones_comparadas")


# ---------------------------------------------------------------- Figura: indicadores
def fig_indicadores():
    res = pd.read_csv(os.path.join(AQUI, "resultados_BIOCRETO.csv")).set_index("configuracion")
    orden = ["P0", "C1a", "C2a", "C2b", "C3a"]
    etiquetas = ["P0", "C1a", "C2a", "C2b", "C3"]
    ind = [("IDL_norm", "IDL* condicionado (0-1)\nmayor es mejor"),
           ("LD_veh_DU", "Carga–distancia vehicular\n(mov·u.r.; menor es mejor)"),
           ("LD_ped", "Carga–distancia peatonal\n(mov·u.r.; menor es mejor)"),
           ("L7_ped", "Recorrido peatonal en área 7\n(mov·u.r.; menor es mejor)")]
    fig, axs = plt.subplots(1, 4, figsize=(7.2, 2.6))
    for ax, (c, t) in zip(axs, ind):
        vals = [res.loc[k, c] for k in orden]
        cols = ["#8c8b86"] + ["#2a78d6"] * 4
        ax.barh(range(len(orden))[::-1], vals, color=cols, height=0.62)
        for i, vv in enumerate(vals):
            ax.text(vv, len(orden) - 1 - i, f" {vv:.3f}" if c == "IDL_norm" else f" {vv:.0f}", va="center", fontsize=6.8, color=TXT)
        ax.set_yticks(range(len(orden))[::-1])
        ax.set_yticklabels(etiquetas if ax is axs[0] else [""] * len(orden), fontsize=7.5)
        ax.set_title(t, fontsize=7.4, color=TXT, loc="left")
        ax.tick_params(axis="x", labelsize=6.5, colors=TXT2, length=2)
        ax.tick_params(axis="y", length=0)
        ax.grid(axis="x", color=GRID, lw=0.4)
        ax.set_axisbelow(True)
        for sp in ("top", "right", "left"):
            ax.spines[sp].set_visible(False)
        ax.set_xlim(0, max(vals) * 1.35)
    fig.subplots_adjust(wspace=0.18)
    guardar(fig, "fig06_indicadores_base")


# ---------------------------------------------------------------- Figura: sensibilidad
def fig_sensibilidad():
    e = pd.read_csv(os.path.join(RES, "sensibilidad_evaluacion.csv"))
    c = pd.read_csv(os.path.join(RES, "sensibilidad_construccion.csv"))
    k = ["alpha", "R", "intensidad", "matriz", "adyacencia_min_aristas"]
    p0 = e[e.configuracion == "P0"].set_index(k).IDL_norm
    kc = ["lado_celda", "geometria", "PR", "matriz_construccion"]
    p0c = c[c.configuracion == "P0"].set_index(kc)
    orden = ["C1a", "C2a", "C2b", "C3a"]
    etiq = ["C1a", "C2a", "C2b", "C3"]
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 2.9), sharey=True)
    rng = np.random.default_rng(7)
    for i, cf in enumerate(orden):
        g = e[e.configuracion == cf].set_index(k).IDL_norm
        d = (g - p0).values
        axs[0].scatter(d, np.full(len(d), len(orden) - 1 - i) + rng.uniform(-0.22, 0.22, len(d)), s=6,
                       color="#2a78d6", alpha=0.45, lw=0)
        axs[0].plot([np.median(d)] * 2, [len(orden) - 1 - i - 0.32, len(orden) - 1 - i + 0.32], color=TXT, lw=1.6)
        gc = c[(c.configuracion == cf) & (c.factible == True)].set_index(kc)
        dc = (gc.IDL_norm - p0c.loc[gc.index].IDL_norm).values
        nf = int(((c.configuracion == cf) & (c.factible != True)).sum())
        axs[1].scatter(dc, np.full(len(dc), len(orden) - 1 - i) + rng.uniform(-0.22, 0.22, len(dc)), s=9,
                       color="#eb6834", alpha=0.7, lw=0)
        if len(dc):
            axs[1].plot([np.median(dc)] * 2, [len(orden) - 1 - i - 0.32, len(orden) - 1 - i + 0.32], color=TXT, lw=1.6)
        axs[1].text(1.08, len(orden) - 1 - i, f"no factibles\n{nf}/28", fontsize=6.5, color=TXT2, va="center",
                    clip_on=False)
    for ax, t in zip(axs, ["(a) Evaluación: 180 combinaciones de α, R,\nintensidad, matriz y regla de adyacencia",
                           "(b) Construcción: 28 combinaciones de retícula,\nparticipaciones, pesos PR y matriz"]):
        ax.axvline(0, color=TXT2, lw=0.8)
        ax.set_title(t, fontsize=7.4, loc="left", color=TXT)
        ax.set_xlabel("Diferencia de IDL* respecto de P0 del mismo escenario", fontsize=7, color=TXT2)
        ax.tick_params(labelsize=6.8, colors=TXT2, length=2)
        ax.grid(axis="x", color=GRID, lw=0.4)
        ax.set_axisbelow(True)
        for sp in ("top", "right", "left"):
            ax.spines[sp].set_visible(False)
        ax.set_xlim(-0.05, 1.05)
    axs[0].set_yticks(range(len(orden))[::-1])
    axs[0].set_yticklabels(etiq)
    axs[0].tick_params(axis="y", length=0)
    axs[1].tick_params(axis="y", length=0)
    guardar(fig, "fig07_sensibilidad_IDL")


# ---------------------------------------------------------------- Boceto de la distribucion actual (P0)
COMPONENTES = {1: "Acopios de agregados y frente de carga del cargador",
               2: "Tolvas, rampa, silos de cemento, faja, balanza y caseta\nde control, aditivos, pozo y bomba de agua",
               3: "Zona de carga del mixer bajo tolva y silos; lavadero",
               4: "Laboratorio y poza de curado",
               5: "Oficina, comedor, vestuarios, baños, guardianía,\npozo séptico",
               6: "Almacén, almacén de materiales, mantenimiento\ny servicios, generador, residuos",
               7: "Patio de maniobra, estacionamiento y acceso vehicular",
               8: "Punto de encuentro y estación de emergencias"}
NOMBRE_LARGO = {1: "Agregados", 2: "Tolvas /\ndosificación", 3: "Mezclado,\nmixers", 4: "Laboratorio",
                5: "Administración,\noficina / comedor", 6: "Almacén", 7: "Estacionamiento /\ntránsito vehicular",
                8: "Punto de\nencuentro"}


def fig_boceto_p0():
    lab = np.array(G["distribuciones"]["P0"])
    fig = plt.figure(figsize=(9.6, 8.6))
    ax = fig.add_axes([0.03, 0.06, 0.56, 0.86])
    dibujar_distribucion(ax, lab, None, "", "")
    for txt in list(ax.texts):
        txt.remove()
    for a in range(1, 9):
        m = lab == a
        c = XY[m].mean(axis=0)
        k = np.argmin(np.hypot(XY[m, 0] - c[0], XY[m, 1] - c[1]))
        c = XY[m][k]
        ax.text(c[0], c[1] + 2.6, str(a), ha="center", va="center", fontsize=11, fontweight="bold", color=TXT, zorder=8,
                bbox=dict(boxstyle="circle,pad=0.2", fc="white", ec="#1c2b4a", lw=0.7))
        ax.text(c[0], c[1] - 2.2, NOMBRE_LARGO[a], ha="center", va="top", fontsize=7.6, color=TXT, zorder=8,
                linespacing=1.05, bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.75))
    ax.annotate("Acceso\n(referencia)", xy=ACC, xytext=(ACC[0] + 3, ACC[1] + 16), fontsize=7.6, color=TXT, ha="center",
                arrowprops=dict(arrowstyle="-", color=TXT2, lw=0.7))
    ax.set_xlabel("x (unidades relativas)", fontsize=7.5, color=TXT2)
    ax.set_ylabel("y (unidades relativas)", fontsize=7.5, color=TXT2)
    fig.text(0.03, 0.965, "Boceto de la distribución actual (estado de partida P0)", fontsize=13, fontweight="bold", color=TXT)
    fig.text(0.03, 0.938, "Reconstrucción esquemática en unidades relativas a partir del contorno y las posiciones del mapa de riesgos. "
             "No es un plano a escala.", fontsize=8, color=TXT2)
    n = {a: int((lab == a).sum()) for a in range(1, 9)}
    y = 0.88
    fig.text(0.62, y, "Áreas y componentes representados", fontsize=9.5, fontweight="bold", color=TXT)
    fig.text(0.62, y - 0.022, "El porcentaje es la parte de la superficie supuesta para cada área.", fontsize=7.4, color=TXT2)
    y -= 0.06
    for a in range(1, 9):
        fig.patches.append(Rectangle((0.62, y - 0.012), 0.022, 0.022, transform=fig.transFigure, fc=COLOR_AREA[a],
                                     alpha=0.6, ec="#1c2b4a", lw=0.5))
        fig.text(0.631, y - 0.001, str(a), ha="center", va="center", fontsize=8, fontweight="bold", color=TXT)
        fig.text(0.652, y + 0.004, f"{NOMBRE_LARGO[a].replace(chr(10), ' ')}  ·  {100 * n[a] / len(lab):.0f} %",
                 fontsize=8.2, fontweight="bold", color=TXT, va="center")
        fig.text(0.652, y - 0.014, COMPONENTES[a], fontsize=7.4, color=TXT2, va="top", linespacing=1.15)
        y -= 0.075 if "\n" in COMPONENTES[a] else 0.062
    y -= 0.01
    fig.text(0.62, y, "Lectura de las relaciones en este estado", fontsize=9.5, fontweight="bold", color=TXT)
    notas = ["Relación A satisfecha: 2–3 (tolvas junto a la zona de carga).",
             "Relaciones A no satisfechas: 1–2 (el patio separa acopios\ny tolvas) y 5–8.",
             "Relaciones X presentes: 5–7 y 7–8 (administración y punto\nde encuentro limitan con el patio).",
             "IDL* = 0.260 en el escenario base."]
    y -= 0.03
    for s in notas:
        fig.text(0.62, y, "•", fontsize=8, color=TXT, va="top")
        fig.text(0.633, y, s, fontsize=7.8, color=TXT, va="top", linespacing=1.15)
        y -= 0.05 if "\n" in s else 0.032
    fig.text(0.62, 0.03, "Las huellas y superficies son supuestos del modelo (retícula de 2.5 u.r.,\n"
             "1302 celdas). La estrella marca la referencia aproximada del acceso.", fontsize=7.2, color=TXT2, va="bottom")
    for ext in ("svg", "pdf"):
        fig.savefig(os.path.join(FIG, f"boceto_distribucion_actual_P0.{ext}"))
    fig.savefig(os.path.join(FIG, "boceto_distribucion_actual_P0.png"), dpi=300)
    plt.close(fig)


if __name__ == "__main__":
    fig_metodo()
    fig_dop()
    fig_geometria()
    fig_distribuciones()
    fig_indicadores()
    fig_sensibilidad()
    fig_boceto_p0()
    print("figuras generadas en", FIG)
