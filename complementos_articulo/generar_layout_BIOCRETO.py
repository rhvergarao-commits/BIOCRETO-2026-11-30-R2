# -*- coding: utf-8 -*-
"""Layout de BIOCRETO S.A.C. generado por el propio modelo en Python.

El script no lee las distribuciones de un archivo: ejecuta el modelo
(modelo_corelap_BIOCRETO.py) para
  1. reconstruir el estado de partida P0 (distribución actual), y
  2. construir con CORELAP la alternativa propuesta C2b (área 7 residual, desempate por
     mayor superficie, escenario base),
calcula los indicadores con las mismas funciones del modelo, comprueba que coinciden con los
resultados publicados del paquete y dibuja las plantas.

Salidas (SVG y PDF vectoriales + PNG de 300 ppp, al tamaño final de impresión):
  fig_layout_P0_C2b_pagina    ancho de página (17.4 cm): plantas lado a lado + indicadores
  fig_layout_P0_C2b_columna   ancho de columna (8.4 cm): plantas lado a lado
  fig_layout_construccion_C2b ancho de página: los pasos de CORELAP que generan C2b
  indicadores_layout.csv      indicadores de P0 y C2b recalculados por este script
  verificacion_layout.txt     comparación con los resultados del paquete

Uso:
  python generar_layout_BIOCRETO.py [--modelo RUTA/salida_BIOCRETO] [--salida CARPETA]

Unidades relativas (u.r.): ancho máximo del contorno = 100 u.r.; no son metros.
"""
import argparse
import json
import os
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch, PathPatch, Polygon, Rectangle
from matplotlib.path import Path
from scipy import ndimage

AQUI = os.path.dirname(os.path.abspath(__file__))
PAQUETE_DEF = os.path.normpath(os.path.join(AQUI, "..")) if os.path.exists(
    os.path.join(AQUI, "..", "modelo_corelap_BIOCRETO.py")) else os.path.normpath(
    os.path.join(AQUI, "..", "..", "salida_BIOCRETO"))  # dentro del paquete: la carpeta superior
CM = 1 / 2.54

# ------------------------------------------------------------------ argumentos y modelo
ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
# por defecto: la misma carpeta si el script se copia junto al modelo; si no, ../../salida_BIOCRETO
MODELO_DEF = AQUI if os.path.exists(os.path.join(AQUI, "modelo_corelap_BIOCRETO.py")) else PAQUETE_DEF
ap.add_argument("--modelo", default=MODELO_DEF,
                help="carpeta que contiene modelo_corelap_BIOCRETO.py y parametros_BIOCRETO.json")
ap.add_argument("--salida", default=os.path.join(AQUI, "figuras"), help="carpeta de las figuras")
args = ap.parse_args()

sys.dont_write_bytecode = True          # no deja __pycache__ en la carpeta del modelo
sys.path.insert(0, args.modelo)
import modelo_corelap_BIOCRETO as modelo  # noqa: E402  (el modelo del artículo, sin cambios)

os.makedirs(args.salida, exist_ok=True)
P = modelo.P

# ------------------------------------------------------------------ 1. ejecutar el modelo
h = P["geometria"]["lado_celda_base"]              # 2.5 u.r.
k_min = P["geometria"]["adyacencia_min_aristas"]
partic = P["geometria"]["participaciones"]["G-base"]
ev = P["evaluacion_base"]                          # alfa 0.5, R PG10, intensidades F-DU, matriz M0
M0 = modelo.matriz(ev["matriz"])
R = modelo.Reticula(h)
obj = R.objetivos(partic)

lab_P0, info_P0 = modelo.reconstruir_partida(R, partic)
vid, desc_C2b, anclas, modo7, desempate, _ = next(v for v in modelo.VARIANTES if v[0] == "C2b")
log_C2b = []
lab_C2b, log_C2b = modelo.corelap(R, partic, M0, "exp5", desempate, anclas, modo7, lab_P0, log_C2b)

CONF = {}
for clave, lab in (("P0", lab_P0), ("C2b", lab_C2b)):
    rt = modelo.rutas(R, lab)
    chk, F = modelo.restricciones(R, lab, obj, rt, k_min)
    e = modelo.evaluar(F, rt, M0, P["escalas"]["R_IDL"][ev["R"]], P["flujos_por_pedido"][ev["intensidad"]],
                       ev["alpha"], k_min)
    esp = modelo.metricas_espaciales(rt)
    CONF[clave] = dict(lab=lab, rt=rt, chk=chk, F=F, e=e, esp=esp)

ORDEN = [s["area"] for s in log_C2b]               # orden de colocación de CORELAP
MOTIVO = {s["area"]: s.get("motivo", "") for s in log_C2b}

# ------------------------------------------------------------------ 2. comprobación
lineas = ["Comprobación del layout regenerado frente a los resultados del paquete", ""]
ok_total = True
ruta_geo = os.path.join(args.modelo, "resultados", "geometria_y_distribuciones.json")
if os.path.exists(ruta_geo):
    G = json.load(open(ruta_geo, encoding="utf-8"))
    for k in ("P0", "C2b"):
        dif = int((np.array(G["distribuciones"][k]) != CONF[k]["lab"]).sum())
        ok_total &= dif == 0
        lineas.append(f"{k}: celdas distintas respecto de resultados/geometria_y_distribuciones.json = {dif} de {R.n}")
ruta_res = os.path.join(args.modelo, "resultados_BIOCRETO.csv")
if os.path.exists(ruta_res):
    import csv
    filas = {f["configuracion"]: f for f in csv.DictReader(open(ruta_res, encoding="utf-8"))}
    for k in ("P0", "C2b"):
        for c in ("IDL_norm", "Ifo", "Ifs_norm", "A_cumplidas", "X_presentes", "d_acceso_3", "d_cargador_1_2",
                  "LD_veh_DU", "LD_veh_DA", "LD_ped", "L7_ped", "evac_rutas_que_cruzan_7", "d_8_acceso"):
            v = CONF[k]["e"].get(c, CONF[k]["esp"].get(c))
            ref = float(filas[k][c])
            bien = abs(float(v) - ref) < 1e-5
            ok_total &= bien
            lineas.append(f"{k:4s} {c:24s} script {float(v):12.6f}  paquete {ref:12.6f}  {'igual' if bien else 'DISTINTO'}")
lineas += ["", f"Restricciones H1-H9: P0 {'factible' if CONF['P0']['chk']['factible'] else 'NO factible'}; "
           f"C2b {'factible' if CONF['C2b']['chk']['factible'] else 'NO factible'}",
           f"Orden de colocación de CORELAP en C2b: {' -> '.join(map(str, ORDEN))} (7 = espacio residual)",
           "", "RESULTADO: " + ("coincide con el paquete" if ok_total else "HAY DIFERENCIAS")]
open(os.path.join(args.salida, "verificacion_layout.txt"), "w", encoding="utf-8").write("\n".join(lineas) + "\n")
print("\n".join(lineas))

# indicadores usados en las figuras
IND = [  # clave, etiqueta, formato, origen
    ("IDL_norm", "IDL* (0-1, mayor es mejor)", "{:.3f}", "e"),
    ("A_cumplidas", "Relaciones A satisfechas (de 3)", "{:.0f}", "e"),
    ("X_presentes", "Relaciones X adyacentes (de 2)", "{:.0f}", "e"),
    ("d_cargador_1_2", "Distancia del cargador 1-2 (u.r.)", "{:.2f}", "esp"),
    ("d_acceso_3", "Distancia acceso-zona de carga 3 (u.r.)", "{:.2f}", "esp"),
    ("LD_veh_DU", "Carga-distancia vehicular D-U (mov·u.r.)", "{:.1f}", "esp"),
    ("L7_ped", "Recorrido peatonal en el patio (mov·u.r.)", "{:.2f}", "esp"),
    ("evac_rutas_que_cruzan_7", "Rutas de evacuación que cruzan el patio (de 4)", "{:.0f}", "esp"),
    ("d_8_acceso", "Distancia punto de encuentro-acceso (u.r.)", "{:.2f}", "esp"),
]
with open(os.path.join(args.salida, "indicadores_layout.csv"), "w", encoding="utf-8") as fh:
    fh.write("indicador,clave,P0,C2b,cambio_porcentual\n")
    for c, et, fmt, o in IND:
        a, b = float(CONF["P0"][o][c]), float(CONF["C2b"][o][c])
        cambio = f"{100 * (b - a) / a:.1f}" if a not in (0,) and c not in ("A_cumplidas", "X_presentes",
                                                                       "evac_rutas_que_cruzan_7") else ""
        fh.write(f"\"{et}\",{c},{a:.6f},{b:.6f},{cambio}\n")

# ------------------------------------------------------------------ 3. geometría para dibujar
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7, "svg.fonttype": "none", "pdf.fonttype": 42,
                     "axes.linewidth": 0.5})
TXT, TXT2 = "#0b0b0b", "#52514e"
BORDE = "#1c2b4a"
# misma identidad de color que el resto de figuras del artículo
COLOR_AREA = {1: "#eda100", 2: "#2a78d6", 3: "#e34948", 4: "#6250d6", 5: "#eb6834", 6: "#1baf7a",
              7: "#cfcdc6", 8: "#008300"}
ALFA = {a: 0.55 for a in range(1, 9)}
ALFA[7] = 0.75
NOMBRE = {1: "Agregados", 2: "Tolvas / dosificación", 3: "Mezclado / mixers", 4: "Laboratorio",
          5: "Administración / comedor", 6: "Almacén", 7: "Patio / estacionamiento", 8: "Punto de encuentro"}

POLY = np.array(P["geometria"]["contorno_rel"])
ACC = np.array(P["geometria"]["acceso_rel"])
X0, Y0 = POLY[:, 0].min(), POLY[:, 1].min()
NX, NY = R.nx, R.ny


def rejilla_dibujo(lab):
    """Etiquetas en la rejilla completa nx x ny.

    Las celdas del modelo conservan su área. Solo para el dibujo, las celdas cuyo centro queda
    fuera del contorno pero que lo tocan toman el área de la celda del modelo más cercana; luego
    todo se recorta al contorno. Así las áreas llegan al borde sin escalones salientes.
    """
    Lg = np.zeros((NX, NY), dtype=int)
    Lg[R.ij[:, 0], R.ij[:, 1]] = lab
    camino = Path(np.vstack([POLY, POLY[:1]]))
    _, (ii, jj) = ndimage.distance_transform_edt(~R.inside, return_indices=True)
    t = (np.arange(6) + 0.5) / 6 - 0.5
    for i in range(NX):
        for j in range(NY):
            if R.inside[i, j]:
                continue
            cx, cy = X0 + h / 2 + i * h, Y0 + h / 2 + j * h
            pts = np.array([(cx + a * h, cy + b * h) for a in t for b in t])
            if camino.contains_points(pts).any():
                Lg[i, j] = Lg[ii[i, j], jj[i, j]]
    return Lg


def camino_area(mask):
    """Contorno (uno o varios anillos) de un conjunto de celdas, como Path de matplotlib."""
    sal = {}

    def arista(p, q):
        sal.setdefault(p, []).append(q)
    m = np.pad(mask, 1)
    for i, j in np.argwhere(mask):
        I, J = i + 1, j + 1
        if not m[I, J - 1]:
            arista((i, j), (i + 1, j))
        if not m[I + 1, J]:
            arista((i + 1, j), (i + 1, j + 1))
        if not m[I, J + 1]:
            arista((i + 1, j + 1), (i, j + 1))
        if not m[I - 1, J]:
            arista((i, j + 1), (i, j))
    verts, codes = [], []
    while sal:
        ini = next(iter(sal))
        anillo, p = [ini], ini
        while True:
            q = sal[p].pop()
            if not sal[p]:
                del sal[p]
            if q == ini:
                break
            anillo.append(q)
            p = q
        # quita vértices intermedios colineales
        lim = []
        n = len(anillo)
        for k in range(n):
            a, b, c = anillo[k - 1], anillo[k], anillo[(k + 1) % n]
            if (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]) != 0:
                lim.append(b)
        xy = [(X0 + i * h, Y0 + j * h) for i, j in lim]
        verts += xy + [xy[0]]
        codes += [Path.MOVETO] + [Path.LINETO] * (len(xy) - 1) + [Path.CLOSEPOLY]
    return Path(verts, codes)


def punto_rotulo(lab, a):
    """Celda más alejada del borde del área (polo de inaccesibilidad discreto)."""
    mask = np.zeros((NX, NY), dtype=bool)
    sel = lab == a
    mask[R.ij[sel, 0], R.ij[sel, 1]] = True
    d = ndimage.distance_transform_edt(np.pad(mask, 1))[1:-1, 1:-1]
    c = R.xy[sel].mean(axis=0)
    cand = np.argwhere(d >= d.max() - 0.5)
    xy = np.c_[X0 + h / 2 + cand[:, 0] * h, Y0 + h / 2 + cand[:, 1] * h]
    return xy[np.argmin(np.hypot(xy[:, 0] - c[0], xy[:, 1] - c[1]))]


def dibujar_planta(ax, lab, areas_visibles=None, nueva=None, rutas=None, rotulos=True, tam=7.0,
                   desplaz=None, flujos=True, escala=True, acceso_txt=True, escala_flecha=1.0):
    """Planta de una distribución.

    areas_visibles: áreas que se pintan (las demás quedan como espacio libre); nueva: área que se
    resalta (paso de CORELAP); rotulos: número de cada área (los nombres van en la leyenda).
    """
    desplaz = desplaz or {}
    Lg = rejilla_dibujo(lab)
    clip = Polygon(POLY, closed=True, transform=ax.transData)
    ax.add_patch(Polygon(POLY, closed=True, fc="#ffffff", ec="none", zorder=0))
    vis = set(range(1, 9)) if areas_visibles is None else set(areas_visibles)
    if areas_visibles is not None and 7 not in vis:      # espacio aún libre (futura área 7)
        libre = np.isin(Lg, [a for a in range(1, 9) if a not in vis]) & (Lg > 0)
        p = PathPatch(camino_area(libre), fc="#f4f3f0", ec="none", hatch="////", lw=0, zorder=1)
        p.set_edgecolor("#d6d4ce")
        p.set_linewidth(0)
        ax.add_patch(p)
        p.set_clip_path(clip)
    for a in sorted(vis):
        mask = Lg == a
        if not mask.any():
            continue
        cam = camino_area(mask)
        p = PathPatch(cam, fc=COLOR_AREA[a], alpha=ALFA[a], ec="none", lw=0, zorder=2)
        ax.add_patch(p)
        p.set_clip_path(clip)
        b = PathPatch(cam, fc="none", ec="#ffffff", lw=0.9, zorder=3)
        ax.add_patch(b)
        b.set_clip_path(clip)
    if nueva is not None:
        b = PathPatch(camino_area(Lg == nueva), fc="none", ec=TXT, lw=0.9, zorder=4)
        ax.add_patch(b)
        b.set_clip_path(clip)
    ax.add_patch(Polygon(POLY, closed=True, fill=False, ec=BORDE, lw=0.9, zorder=6))

    if rutas is not None and flujos:
        veh = {(v["o"], v["d"]): v for v in rutas["vehiculares"]}
        for (o, d), ancho in ((("1", "2"), 1.5), (("acceso", "3"), 1.0)):
            r = R.xy[veh[(o, d)]["ruta"]]
            if (o, d) == ("acceso", "3"):        # el concreto sale del área 3 hacia el acceso
                r = r[::-1]
            ax.plot(r[:, 0], r[:, 1], color=TXT, lw=ancho, solid_capstyle="round", solid_joinstyle="round",
                    zorder=7)
            ax.add_patch(FancyArrowPatch(r[-3], r[-1], arrowstyle="-|>,head_length=0.55,head_width=0.3",
                                         mutation_scale=9 * escala_flecha, color=TXT, lw=0.4, zorder=7,
                                         shrinkA=0, shrinkB=0))
        for p_ in rutas["peatonales"]:
            r = R.xy[p_["ruta"]]
            ax.plot(r[:, 0], r[:, 1], color="#6250d6", lw=0.8, ls=(0, (2.4, 1.4)), zorder=7)

    if rotulos:
        for a in sorted(vis):
            if not (lab == a).any():
                continue
            x, y = punto_rotulo(lab, a)
            dx, dy = desplaz.get(a, (0, 0))
            ax.text(x + dx, y + dy, str(a), ha="center", va="center", fontsize=tam, fontweight="bold", color=TXT,
                    zorder=9, bbox=dict(boxstyle="circle,pad=0.15", fc="white", ec=BORDE, lw=0.5))
    ax.plot(*ACC, marker="*", ms=7.5 if tam >= 6.5 else 6, color=TXT, mec="white", mew=0.5, zorder=10)
    if acceso_txt:
        ax.annotate("Acceso", xy=ACC, xytext=(ACC[0] - 3.5, ACC[1] + 11), fontsize=tam - 1.2, color=TXT,
                    ha="center", zorder=10, arrowprops=dict(arrowstyle="-", color=TXT2, lw=0.5, shrinkB=3))
    if escala:
        ax.plot([2, 22], [2, 2], color=TXT, lw=1.0, solid_capstyle="butt", zorder=10)
        for xx in (2, 22):
            ax.plot([xx, xx], [0.8, 3.2], color=TXT, lw=0.7, zorder=10)
        ax.text(12, 4.2, "20 u.r.", ha="center", va="bottom", fontsize=tam - 1.4, color=TXT2)
    ax.set_xlim(-2, 104)
    ax.set_ylim(-1.5, 154)
    ax.set_aspect("equal")
    ax.axis("off")


def guardar(fig, nombre):
    for ext in ("svg", "pdf"):
        fig.savefig(os.path.join(args.salida, f"{nombre}.{ext}"))
    fig.savefig(os.path.join(args.salida, f"{nombre}.png"), dpi=300)
    plt.close(fig)


def v(k, c):
    o = "e" if c in CONF[k]["e"] else "esp"
    return float(CONF[k][o][c])




def eje_cm(fig, x, y, w, hgt, W, H):
    """Ejes ubicados en centímetros desde la esquina inferior izquierda de la figura."""
    return fig.add_axes([x / W, y / H, w / W, hgt / H])


def texto_cm(fig, x, y, s, W, H, **kw):
    return fig.text(x / W, y / H, s, **kw)


def leyenda_areas(fig, x0, y0, columnas, ancho_col, alto_fila, W, H, tam=6.2):
    for a in range(1, 9):
        filas = 8 // columnas
        col, fila = (a - 1) // filas, (a - 1) % filas
        x, y = x0 + col * ancho_col, y0 - fila * alto_fila
        fig.patches.append(Rectangle((x / W, (y - 0.13) / H), 0.36 / W, 0.26 / H, transform=fig.transFigure,
                                     fc=COLOR_AREA[a], alpha=ALFA[a], ec="none"))
        texto_cm(fig, x + 0.18, y, str(a), W, H, ha="center", va="center", fontsize=tam - 0.3, fontweight="bold",
                 color=TXT)
        texto_cm(fig, x + 0.48, y, NOMBRE[a], W, H, va="center", fontsize=tam, color=TXT)


def leyenda_lineas(fig, x, y, W, H, textos, tam=6.2):
    hand = [Line2D([], [], color=TXT, lw=1.4, marker=">", markevery=[1], ms=3.5),
            Line2D([], [], color="#6250d6", lw=0.8, ls=(0, (2.4, 1.4))),
            Line2D([], [], marker="*", color=TXT, ls="none", ms=6.5)]
    fig.legend(hand, textos, loc="center", ncol=3, frameon=False, fontsize=tam, bbox_to_anchor=(x / W, y / H),
               handlelength=2.2, columnspacing=1.4, handletextpad=0.5)


# desplazamientos de los números (u.r.) para que no tapen las rutas
DESP_P0 = {7: (-4, 6), 4: (0, 6), 2: (-2, 6)}
DESP_C2b = {1: (-3, 10), 2: (2, 6), 3: (-2, 4)}


# ------------------------------------------------------------------ 4. figura a ancho de página
def fig_pagina():
    W, H = 17.4, 11.2
    fig = plt.figure(figsize=(W * CM, H * CM))
    alto_mapa, base = 8.7, 1.55
    ancho_mapa = alto_mapa * 106 / 155.5
    ax0 = eje_cm(fig, 0.0, base, ancho_mapa, alto_mapa, W, H)
    ax1 = eje_cm(fig, W - ancho_mapa, base, ancho_mapa, alto_mapa, W, H)
    dibujar_planta(ax0, CONF["P0"]["lab"], rutas=CONF["P0"]["rt"], desplaz=DESP_P0, tam=7.4, escala_flecha=1.15)
    dibujar_planta(ax1, CONF["C2b"]["lab"], rutas=CONF["C2b"]["rt"], desplaz=DESP_C2b, tam=7.4, escala_flecha=1.15)
    texto_cm(fig, 0.1, H - 0.1, "(a) Distribución actual (P0)", W, H, fontsize=8, fontweight="bold", color=TXT,
             va="top")
    texto_cm(fig, 0.1, H - 0.48, "estado de partida reconstruido por el modelo", W, H, fontsize=6.4, color=TXT2,
             va="top")
    xb = W - ancho_mapa + 0.1
    texto_cm(fig, xb, H - 0.1, "(b) Distribución propuesta (C2b)", W, H, fontsize=8, fontweight="bold", color=TXT,
             va="top")
    texto_cm(fig, xb, H - 0.48, "alternativa construida por el modelo", W, H, fontsize=6.4, color=TXT2, va="top")

    # columna central: cómo se generó (b) e indicadores
    x_et, x_der = ancho_mapa + 0.25, W - ancho_mapa - 0.15
    xc = (x_et + x_der) / 2
    texto_cm(fig, xc, H - 0.55, "CORELAP en Python", W, H, ha="center", fontsize=7.2, fontweight="bold",
             color=TXT)
    fig.patches.append(FancyArrowPatch(((x_et + 0.1) / W, (H - 1.05) / H), ((x_der + 0.1) / W, (H - 1.05) / H),
                                       transform=fig.transFigure, color="#8c8b86", lw=0,
                                       arrowstyle="simple,head_width=7,head_length=7,tail_width=2.4"))
    texto_cm(fig, xc, H - 1.45, "orden de colocación", W, H, ha="center", va="top", fontsize=6.2, color=TXT2)
    texto_cm(fig, xc, H - 1.8, " → ".join(str(a) for a in ORDEN[:-1]), W, H, ha="center", va="top", fontsize=7,
             fontweight="bold", color=TXT)
    texto_cm(fig, xc, H - 2.18, "7 = espacio libre restante", W, H, ha="center", va="top", fontsize=6.2,
             color=TXT2)

    filas = [("IDL*", "IDL_norm", "{:.3f}"),
             ("Relaciones A (de 3)", "A_cumplidas", "{:.0f}"),
             ("Relaciones X (de 2)", "X_presentes", "{:.0f}"),
             ("Cargador 1–2 (u.r.)", "d_cargador_1_2", "{:.1f}"),
             ("Mixer acceso–3 (u.r.)", "d_acceso_3", "{:.1f}"),
             ("LDveh (mov·u.r.)", "LD_veh_DU", "{:.0f}"),
             ("Peatonal en el patio\n(mov·u.r.)", "L7_ped", "{:.1f}"),
             ("Punto de encuentro–\nacceso (u.r.)", "d_8_acceso", "{:.1f}")]
    x_a, x_b = x_der - 1.15, x_der
    y = H - 3.05
    texto_cm(fig, x_et, y, "Indicador", W, H, fontsize=6.3, fontweight="bold", color=TXT, va="bottom")
    texto_cm(fig, x_a, y, "P0", W, H, ha="right", fontsize=6.3, fontweight="bold", color=TXT, va="bottom")
    texto_cm(fig, x_b, y, "C2b", W, H, ha="right", fontsize=6.3, fontweight="bold", color=TXT, va="bottom")
    fig.lines.append(Line2D([x_et / W, x_b / W], [(y - 0.08) / H] * 2, transform=fig.transFigure, color=TXT,
                            lw=0.5))
    y -= 0.2
    for et, c, fmt in filas:
        a, b = v("P0", c), v("C2b", c)
        alto = 0.62 if "\n" in et else 0.42
        texto_cm(fig, x_et, y, et, W, H, va="top", fontsize=6.3, color=TXT, linespacing=1.0)
        texto_cm(fig, x_a, y, fmt.format(a), W, H, ha="right", va="top", fontsize=6.5, color=TXT)
        texto_cm(fig, x_b, y, fmt.format(b), W, H, ha="right", va="top", fontsize=6.5, color=TXT,
                 fontweight="bold")
        y -= alto
        fig.lines.append(Line2D([x_et / W, x_b / W], [(y + 0.1) / H] * 2, transform=fig.transFigure,
                                color="#d9d8d4", lw=0.4))
    texto_cm(fig, x_et, y - 0.02, "LDveh: carga–distancia vehicular (D-U),\npuntos de transferencia en el centroide.", W, H,
             va="top", fontsize=5.6, color=TXT2, linespacing=1.05)

    # leyenda inferior: áreas (2 filas x 4) y líneas
    leyenda_areas(fig, 0.35, 1.2, columnas=4, ancho_col=4.25, alto_fila=0.36, W=W, H=H)
    leyenda_lineas(fig, W / 2, 0.22, W, H,
                   ["Flujo de materiales modelado: agregados 1→2 (cargador, 14 mov.) y concreto 3→acceso "
                    "(mixer, 3 mov.)", "Ruta peatonal operativa", "Acceso"], tam=6.0)
    guardar(fig, "fig_layout_P0_C2b_pagina")


# ------------------------------------------------------------------ 5. figura a ancho de columna
def fig_columna():
    W, H = 8.4, 9.3
    fig = plt.figure(figsize=(W * CM, H * CM))
    alto_mapa, base = 6.0, 2.75
    ancho_mapa = alto_mapa * 106 / 155.5
    ax0 = eje_cm(fig, 0.0, base, ancho_mapa, alto_mapa, W, H)
    ax1 = eje_cm(fig, W - ancho_mapa, base, ancho_mapa, alto_mapa, W, H)
    kw = dict(tam=6.2, acceso_txt=False, escala_flecha=1.0)
    dibujar_planta(ax0, CONF["P0"]["lab"], rutas=CONF["P0"]["rt"], desplaz=DESP_P0, **kw)
    dibujar_planta(ax1, CONF["C2b"]["lab"], rutas=CONF["C2b"]["rt"], desplaz=DESP_C2b, **kw)
    texto_cm(fig, 0.05, H - 0.08, "(a) Actual (P0)", W, H, fontsize=7.2, fontweight="bold", color=TXT, va="top")
    texto_cm(fig, W - ancho_mapa + 0.05, H - 0.08, "(b) Propuesta (C2b)", W, H, fontsize=7.2, fontweight="bold",
             color=TXT, va="top")
    for x, k in ((0.05, "P0"), (W - ancho_mapa + 0.05, "C2b")):
        texto_cm(fig, x, base + 0.02,
                 f"IDL* {v(k, 'IDL_norm'):.3f} · A {v(k, 'A_cumplidas'):.0f}/3 · X {v(k, 'X_presentes'):.0f}/2\n"
                 f"LDveh {v(k, 'LD_veh_DU'):.0f} mov·u.r.", W, H, fontsize=5.9, color=TXT, va="top",
                 linespacing=1.15)
    leyenda_areas(fig, 0.1, 1.85, columnas=2, ancho_col=4.2, alto_fila=0.34, W=W, H=H, tam=6.0)
    leyenda_lineas(fig, W / 2, 0.2, W, H, ["Flujo de materiales", "Ruta peatonal", "Acceso"], tam=6.0)
    guardar(fig, "fig_layout_P0_C2b_columna")


# ------------------------------------------------------------------ 6. pasos de CORELAP
def fig_construccion():
    lab = CONF["C2b"]["lab"]
    n = len(ORDEN)
    W, H = 17.4, 4.5
    fig = plt.figure(figsize=(W * CM, H * CM))
    ancho = W / n
    alto_mapa = ancho * 155.5 / 106
    for k in range(n):
        ax = eje_cm(fig, k * ancho, 0.0, ancho, alto_mapa, W, H)
        dibujar_planta(ax, lab, areas_visibles=ORDEN[:k + 1], nueva=ORDEN[k], tam=5.6, flujos=False,
                       escala=(k == 0), acceso_txt=False)
        a = ORDEN[k]
        motivo = MOTIVO[a]
        if motivo.startswith("relacion"):
            _, niv, _, otra = motivo.split()
            motivo = f"relación {niv} con {otra}"
        elif motivo != "mayor TCR":
            motivo = "espacio libre\nrestante"
        xc = (k + 0.5) * ancho
        texto_cm(fig, xc, H - 0.08, f"Paso {k + 1}", W, H, ha="center", va="top", fontsize=6.5, fontweight="bold",
                 color=TXT)
        texto_cm(fig, xc, H - 0.42, f"área {a}\n{motivo}", W, H, ha="center", va="top", fontsize=5.9, color=TXT2,
                 linespacing=1.05)
    guardar(fig, "fig_layout_construccion_C2b")


fig_pagina()
fig_columna()
fig_construccion()
print("figuras en", args.salida)
