# -*- coding: utf-8 -*-
"""
Figuras que muestran la programacion del modelo BIOCRETO (ancho de columna, 8.4 cm).

  figP1_diagrama_flujo_programa  Diagrama de flujo del programa en Python, con el bucle de CORELAP.
  figP2_codigo_corelap           Extracto resaltado de la funcion corelap() con los numeros de linea
                                 reales de modelo_corelap_BIOCRETO.py.

Ejecucion:  python figuras_programacion.py [ruta a modelo_corelap_BIOCRETO.py]
Antes de dibujar el extracto se comprueba, sentencia por sentencia, que cada linea de codigo
mostrada existe en el archivo y en el mismo orden (solo cambian la sangria, los saltos de linea
y los comentarios, que son explicativos).
"""
import hashlib

import os
import re
import sys


import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle
from pygments.lexers import PythonLexer
from pygments.token import Comment, Keyword, Name, Number, Operator, String

AQUI = os.path.dirname(os.path.abspath(__file__))
PAQUETE_DEF = os.path.normpath(os.path.join(AQUI, "..")) if os.path.exists(
    os.path.join(AQUI, "..", "modelo_corelap_BIOCRETO.py")) else os.path.normpath(
    os.path.join(AQUI, "..", "..", "salida_BIOCRETO"))  # dentro del paquete: la carpeta superior
MODELO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(PAQUETE_DEF, "modelo_corelap_BIOCRETO.py")
SALIDA = os.path.join(AQUI, "figuras")
os.makedirs(SALIDA, exist_ok=True)

plt.rcParams.update({"font.family": "DejaVu Sans", "pdf.fonttype": 42, "svg.fonttype": "path",
                     "axes.linewidth": 0.6})
SANS, MONO = "DejaVu Sans", "DejaVu Sans Mono"
CM = 1 / 2.54
W = 8.4                                       # ancho de columna del articulo (cm)
TXT, TXT2 = "#1a1a1a", "#52514e"
AZUL_OSC, AZUL, AZUL_CLARO = "#1c2b4a", "#2a78d6", "#eef4fc"
GRIS_CAJA = "#f3f4f8"
FUNC = "#b04a00"                              # nombre de funcion del programa (igual en ambas figuras)
PT_CM = 2.54 / 72                             # cm por punto tipografico


def guardar(fig, nombre):
    for ext, kw in (("png", dict(dpi=600)), ("pdf", {}), ("svg", {})):
        fig.savefig(os.path.join(SALIDA, f"{nombre}.{ext}"), **kw)
    plt.close(fig)


def lienzo(alto):
    fig = plt.figure(figsize=(W * CM, alto * CM))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(alto, 0)                      # y hacia abajo, en cm
    ax.axis("off")
    return fig, ax


# =============================================================================
# Figura P1. Diagrama de flujo del programa
# =============================================================================
class Comprobador:
    """Registra cada texto con su caja y verifica al final que no se salga de ella."""

    def __init__(self, fig, ax):
        self.fig, self.ax, self.pares = fig, ax, []

    def add(self, t, caja, holgura=0.06):
        self.pares.append((t, caja, holgura))

    def verificar(self):
        r = self.fig.canvas.get_renderer()
        inv = self.ax.transData.inverted()
        for t, (x0, y0, x1, y1), h in self.pares:
            bb = t.get_window_extent(r)
            (a0, b0), (a1, b1) = inv.transform([[bb.x0, bb.y0], [bb.x1, bb.y1]])
            ya, yb = sorted((b0, b1))
            assert a0 >= x0 + h - 1e-9 and a1 <= x1 - h + 1e-9 and ya >= y0 + 0.02 and yb <= y1 - 0.02, \
                f"texto fuera de su caja: {t.get_text()!r} {a0:.2f}-{a1:.2f} en {x0:.2f}-{x1:.2f}"


def caja(ax, x0, y0, x1, y1, fc=GRIS_CAJA, ec=AZUL_OSC, lw=0.7, r=0.07, ls="-", z=2):
    ax.add_patch(FancyBboxPatch((x0, y0), x1 - x0, y1 - y0, boxstyle=f"round,pad=0,rounding_size={r}",
                                fc=fc, ec=ec, lw=lw, ls=ls, zorder=z))
    return (x0, y0, x1, y1)


def flecha(ax, pts, z=3):
    """Polilinea con punta al final (pts en cm)."""
    for (a, b), (c, d) in zip(pts[:-2], pts[1:-1]):
        ax.plot([a, c], [b, d], color=TXT2, lw=0.75, solid_capstyle="butt", zorder=z)
    ax.add_patch(FancyArrowPatch(pts[-2], pts[-1], arrowstyle="-|>,head_length=2.6,head_width=1.5",
                                 color=TXT2, lw=0.75, shrinkA=0, shrinkB=0, zorder=z))


def segmentos(ax, x, y, segs, ha="left"):
    """Una linea con tramos de distinta fuente: segs = [(texto, familia, tam, peso, color, estilo)]."""
    r = ax.figure.canvas.get_renderer()
    inv = ax.transData.inverted()
    arts, ancho = [], 0.0
    for txt, fam, tam, peso, col, est in segs:
        t = ax.text(0, y, txt, family=fam, size=tam, weight=peso, color=col, style=est,
                    ha="left", va="center", zorder=6)
        bb = t.get_window_extent(r)
        w = abs(inv.transform([[bb.x1, 0]])[0][0] - inv.transform([[bb.x0, 0]])[0][0])
        arts.append((t, w))
        ancho += w
    x0 = x - ancho / 2 if ha == "center" else x
    for t, w in arts:
        t.set_x(x0)
        x0 += w
    return [t for t, _ in arts]


def sans(txt, tam=6.5, peso="normal", col=TXT, est="normal"):
    return (txt, SANS, tam, peso, col, est)


def mono(txt, tam=6.3, peso="bold", col=FUNC):
    return (txt, MONO, tam, peso, col, "normal")


def figura_flujo():
    H = 9.05
    fig, ax = lienzo(H)
    chk = Comprobador(fig, ax)
    X0, X1 = 0.04, W - 0.04
    LH = 0.255                                # interlineado (cm) para 6.5 pt

    def lineas(xc, yc, filas, cj, ha="center"):
        n = len(filas)
        for k, segs in enumerate(filas):
            yy = yc + (k - (n - 1) / 2) * LH
            for t in segmentos(ax, xc, yy, segs, ha=ha):
                chk.add(t, cj)

    # --- A. Entradas
    A = caja(ax, X0, 0.04, X1, 0.90)
    lineas(W / 2, 0.47, [[sans("Entradas: ", peso="bold"), mono("parametros_BIOCRETO.json", col=TXT)],
                         [sans("ocho áreas y participaciones, matriz relacional M0,")],
                         [sans("contorno y acceso, intensidades $\\mathrm{T}_{ij}$, escalas y pesos")]], A)
    # --- B. Reticula y estado de partida
    yb0, yb1 = 1.15, 1.83
    B1 = caja(ax, X0, yb0, 3.95, yb1)
    B2 = caja(ax, 4.45, yb0, X1, yb1)
    lineas((X0 + 3.95) / 2, (yb0 + yb1) / 2, [[mono("Reticula(h=2.5)")], [sans("1302 celdas de 2.5 u.r.")]], B1)
    lineas((4.45 + X1) / 2, (yb0 + yb1) / 2, [[mono("reconstruir_partida()")],
                                               [sans("estado de partida P0")]], B2)
    flecha(ax, [((X0 + 3.95) / 2, 0.90), ((X0 + 3.95) / 2, yb0)])
    flecha(ax, [(3.95, (yb0 + yb1) / 2), (4.45, (yb0 + yb1) / 2)])

    # --- C. Bucle de CORELAP
    yf0, yf1 = 2.08, 6.98
    F = caja(ax, X0, yf0, X1, yf1, fc=AZUL_CLARO, ec=AZUL, lw=0.8, r=0.10, z=1)
    flecha(ax, [((4.45 + X1) / 2, yb1), ((4.45 + X1) / 2, yf0)])
    for t in segmentos(ax, 0.20, yf0 + 0.22, [mono("corelap()", tam=6.6),
                                              sans("  seis variantes: C1, C2 y C3; desempate a o b", tam=6.3,
                                                   col=TXT2)]):
        chk.add(t, F)
    sx0, sx1 = 0.24, 6.86                     # cajas de los pasos
    xc = (sx0 + sx1) / 2
    pasos = [
        (2.52, 3.12, "1", [[sans("Selección: ", peso="bold"), sans("primero, la de mayor TCR; después,")],
                           [sans("relación A, E, I, O, U o X con las ya colocadas")]]),
        (3.32, 3.92, "2", [[sans("Colocación: ", peso="bold"), sans("cada celda libre contigua es")],
                           [sans("semilla; "), mono("crecer()"), sans(" forma la huella del área")]]),
        (4.12, 4.72, "3", [[sans("Validez: ", peso="bold"), sans("el espacio libre sigue conexo;")],
                           [sans("en C2 y C3, acceso reservado, H5 y H6")]]),
        (4.92, 5.52, "4", [[sans("Puntaje PR: ", peso="bold"), sans("gana el mayor (desempates:")],
                           [sans("frontera, perímetro, semilla); se fija la huella")]]),
    ]
    for y0, y1, num, filas in pasos:
        cj = caja(ax, sx0, y0, sx1, y1, fc="white", ec=AZUL, lw=0.7)
        ax.add_patch(Circle((sx0 + 0.25, (y0 + y1) / 2), 0.135, fc=AZUL, ec="none", zorder=5))
        ax.text(sx0 + 0.25, (y0 + y1) / 2, num, ha="center", va="center", size=6.4, weight="bold",
                color="white", zorder=6)
        lineas(sx0 + 0.50, (y0 + y1) / 2, filas, cj, ha="left")
    for (_, y1, _, _), (y0, _, _, _) in zip(pasos[:-1], pasos[1:]):
        flecha(ax, [(xc, y1), (xc, y0)])
    # rombo de decision
    yd, dw, dh = 5.98, 2.70, 0.56
    ax.add_patch(Polygon([(xc - dw / 2, yd), (xc, yd - dh / 2), (xc + dw / 2, yd), (xc, yd + dh / 2)],
                         closed=True, fc="white", ec=AZUL_OSC, lw=0.7, zorder=2))
    t = ax.text(xc, yd, "¿quedan áreas?", ha="center", va="center", size=6.4, color=TXT, zorder=6)
    chk.add(t, (xc - dw / 4, yd - dh / 2, xc + dw / 4, yd + dh / 2), holgura=-0.25)
    flecha(ax, [(xc, pasos[-1][1]), (xc, yd - dh / 2)])
    xl = 7.42                                  # carril del bucle
    flecha(ax, [(xc + dw / 2, yd), (xl, yd), (xl, (pasos[0][0] + pasos[0][1]) / 2),
                (sx1, (pasos[0][0] + pasos[0][1]) / 2)])
    ax.text(xc + dw / 2 + 0.10, yd - 0.12, "sí", ha="left", va="bottom", size=6.3, color=TXT2, zorder=6)
    ax.text(xl + 0.10, 4.2, "siguiente área", ha="left", va="center", size=6.0, color=TXT2, rotation=90,
            zorder=6)
    y5a, y5b = 6.44, 6.84
    C5 = caja(ax, sx0, y5a, sx1, y5b, fc="white", ec=AZUL, lw=0.7)
    lineas(xc, (y5a + y5b) / 2, [[sans("C2 y C3: el espacio libre restante pasa al área 7")]], C5)
    flecha(ax, [(xc, yd + dh / 2), (xc, y5a)])
    ax.text(xc + 0.10, yd + dh / 2 + 0.01, "no", ha="left", va="top", size=6.3, color=TXT2, zorder=6)

    # --- G. Rutas, restricciones y evaluacion
    yg0, yg1 = 7.24, 8.06
    anchos = [2.15, 2.45]
    anchos.append(X1 - X0 - sum(anchos) - 2 * 0.30)
    G, gx0 = [], X0
    for gw, filas in zip(anchos, [
        [[mono("rutas()")], [sans("caminos mínimos")], [sans("(Dijkstra)")]],
        [[mono("restricciones()")], [sans("H1 a H9:")], [sans("¿factible?")]],
        [[mono("evaluar()"), sans(" IDL*, A y X")], [mono("metricas_espaciales()", tam=5.9)],
         [sans("carga–distancia, L7")]],
    ]):
        cj = caja(ax, gx0, yg0, gx0 + gw, yg1)
        lineas(gx0 + gw / 2, (yg0 + yg1) / 2, filas, cj)
        G.append(cj)
        gx0 += gw + 0.30
    for a, b in zip(G[:-1], G[1:]):
        flecha(ax, [(a[2], (yg0 + yg1) / 2), (b[0], (yg0 + yg1) / 2)])
    gx = (G[0][0] + G[0][2]) / 2
    flecha(ax, [(gx, y5b), (gx, yg0)])
    ax.text(gx + 0.10, (yf1 + yg0) / 2, "P0 y cada variante", ha="left", va="center", size=6.0, color=TXT2,
            style="italic", zorder=6)

    # --- H. Salidas
    yh0, yh1 = 8.36, H - 0.04
    Hc = caja(ax, X0, yh0, X1, yh1)
    gx3 = (G[2][0] + G[2][2]) / 2
    flecha(ax, [(gx3, yg1), (gx3, yh0)])
    lineas(W / 2, (yh0 + yh1) / 2, [[sans("Salidas: ", peso="bold"), mono("resultados/", col=TXT),
                                     sans(" (CSV y JSON), registro y figuras")],
                                    [sans("sensibilidad: 28 reconstrucciones y 180 escenarios", col=TXT2)]], Hc)
    chk.verificar()
    guardar(fig, "figP1_diagrama_flujo_programa")


# =============================================================================
# Figura P2. Extracto de corelap() con numeros de linea reales
# =============================================================================
# Sangria de dos espacios; cuerpo del bucle `while pendientes:` (lineas 399-467 del archivo).
EXTRACTO = '''\
if not colocadas:        # (1) SELECCIÓN: mayor TCR
  sig = max(pendientes, key=clave_desempate)
else:
  sig, motivo = None, None
  for nivel in NIVELES:  # A, E, I, O, U, X
    for p in colocadas:  # orden de entrada
      cand = [a for a in pendientes
              if M[(p, a)] == nivel]
      if cand:
        sig = max(cand, key=clave_desempate)
        break
    if sig is not None:
      break
for s in semillas:               # (2) COLOCACIÓN
  reg = crecer(R, [s], n, libre_crec)
  if reg is None:
    continue
  rest = libre.copy()
  rest[reg] = False
  if not un_componente(R, rest): # (3) VALIDEZ
    continue                     # libre no conexo
  lab2 = lab.copy()
  lab2[reg] = sig
  if residual:                   # C2 y C3: el libre
    lab2[lab2 == 0] = 7          # cuenta como área 7
  F = fronteras(R, lab2)         # aristas comunes
  ...                            # C2 y C3: H5 y H6
  prb = sum(pesos[M[(sig, b)]] for b in vecinos
            if F[sig, b] > 0)    # (4) PUNTAJE PR
  prf = sum(pesos[M[(sig, b)]] * F[sig, b]
            for b in vecinos)    # frontera ponderada
  per = perimetro(R, set(reg))
  k = (prb, prf, -per, -s)       # PR y desempates
  if mejor_k is None or k > mejor_k:
    mejor_k, mejor = k, reg
lab[mejor] = sig                 # se fija la huella
'''
LINEA_BUCLE = "while pendientes:"
SANGRIA_BUCLE = 8                     # sangria original del cuerpo del bucle
FUNCIONES = {"crecer", "un_componente", "fronteras", "perimetro"}


def _sin_comentario(linea):
    """Quita el comentario final (un '#' fuera de comillas)."""
    comilla = None
    for i, ch in enumerate(linea):
        if comilla:
            comilla = None if ch == comilla else comilla
        elif ch in "'\"":
            comilla = ch
        elif ch == "#":
            return linea[:i].rstrip()
    return linea.rstrip()


def mapear_lineas(extracto, fuente):
    """Numero de linea del archivo para cada linea del extracto (None en continuaciones y en '...').

    Comprueba que cada sentencia mostrada exista, en orden, dentro del bucle de corelap(), y que la
    sangria del extracto sea la original reducida a dos espacios por nivel."""
    orig = fuente.splitlines()
    ini = next(i for i, l in enumerate(orig) if l.strip() == LINEA_BUCLE and l.startswith("    w"))
    fin = next(i for i in range(ini + 1, len(orig)) if orig[i].strip() and
               len(orig[i]) - len(orig[i].lstrip()) <= 4)
    norm = lambda s: re.sub(r"\s+", "", s)
    disp = extracto.rstrip("\n").splitlines()
    numeros, ptr, k = [None] * len(disp), ini + 1, 0
    omitidas = []
    while k < len(disp):
        codigo = _sin_comentario(disp[k])
        if codigo.strip() == "...":
            numeros[k] = "…"
            k += 1
            continue
        primera, sangria = k, len(codigo) - len(codigo.lstrip())
        sent = codigo
        while sent.count("(") + sent.count("[") > sent.count(")") + sent.count("]"):
            k += 1
            sent += " " + _sin_comentario(disp[k]).strip()
        objetivo = norm(sent)
        j = next((j for j in range(ptr, fin) if norm(orig[j]) == objetivo), None)
        assert j is not None, f"la linea del extracto no esta en el archivo (o no en orden): {sent!r}"
        so = len(orig[j]) - len(orig[j].lstrip())
        assert (so - SANGRIA_BUCLE) == 2 * sangria, f"sangria distinta en la linea {j + 1}"
        omitidas += [x + 1 for x in range(ptr, j) if orig[x].strip()]
        numeros[primera] = str(j + 1)
        ptr = j + 1
        k += 1
    return disp, numeros, (ini + 1, fin), omitidas


def color_token(tt, valor):
    if tt in Comment:
        return "#6e6d68", "normal", "italic"
    if tt in Keyword or tt in Operator.Word:
        return "#1f3c88", "bold", "normal"
    if tt in Name.Builtin:
        return "#7a3e9d", "normal", "normal"
    if tt in Name and valor in FUNCIONES:
        return FUNC, "bold", "normal"
    if tt in Number:
        return "#0a7d5a", "normal", "normal"
    if tt in String:
        return "#1a7f37", "normal", "normal"
    return TXT, "normal", "normal"


def figura_codigo():
    with open(MODELO, encoding="utf-8") as fh:
        fuente = fh.read()
    disp, numeros, (l_ini, l_fin), omitidas = mapear_lineas(EXTRACTO, fuente)
    mostradas = [int(x) for x in numeros if x and x.isdigit()]
    TAM, TAM_N = 6.4, 5.6
    paso = TAM * 1.22 * PT_CM                  # interlineado en cm
    cw = TAM * 1233 / 2048 * PT_CM             # avance de DejaVu Sans Mono
    barra, pad_sup, pad_inf = 0.50, 0.13, 0.12
    H = barra + pad_sup + len(disp) * paso + pad_inf + 0.02
    fig, ax = lienzo(H)
    x_gut, x_cod = 0.70, 0.84
    ancho_max = max(len(l) for l in disp)
    assert x_cod + ancho_max * cw <= W - 0.06, f"linea demasiado larga: {ancho_max} caracteres"
    # marco, barra de titulo y canal de numeros
    ax.add_patch(Rectangle((0.01, 0.01), W - 0.02, H - 0.02, fc="#f8f8f6", ec="#bdbcb6", lw=0.6, zorder=0))
    ax.add_patch(Rectangle((0.01, 0.01), W - 0.02, barra, fc=AZUL_OSC, ec="none", zorder=1))
    ax.add_patch(Rectangle((0.01, 0.01 + barra), x_gut + 0.07, H - barra - 0.02, fc="#ecebe6", ec="none",
                           zorder=1))
    yb = 0.01 + barra / 2
    ax.text(0.16, yb, "modelo_corelap_BIOCRETO.py", family=MONO, size=6.3, color="white", va="center",
            ha="left", zorder=3)
    ax.text(W - 0.16, yb, f"corelap() · líneas {mostradas[0]}–{mostradas[-1]}", family=MONO, size=5.9,
            color="#c9d3e6", va="center", ha="right", zorder=3)
    y = 0.01 + barra + pad_sup + paso / 2
    lexer = PythonLexer()
    for linea, num in zip(disp, numeros):
        if num:
            ax.text(x_gut, y, num, family=MONO, size=TAM_N, color="#8d8b84", ha="right", va="center", zorder=3)
        col = 0
        for tt, valor in lexer.get_tokens(linea):
            valor = valor.rstrip("\n")
            if not valor:
                continue
            if valor.strip():
                c, peso, est = color_token(tt, valor)
                ax.text(x_cod + col * cw, y, valor, family=MONO, size=TAM, color=c, weight=peso, style=est,
                        ha="left", va="center", zorder=3)
            col += len(valor)
        y += paso
    guardar(fig, "figP2_codigo_corelap")
    return dict(lineas_mostradas=len(disp), rango=(l_ini, l_fin), numeros=numeros, omitidas=omitidas,
                alto_cm=round(H, 2))


if __name__ == "__main__":
    with open(MODELO, "rb") as fh:
        print("modelo:", os.path.abspath(MODELO), hashlib.md5(fh.read()).hexdigest())
    figura_flujo()
    info = figura_codigo()
    print("extracto verificado:", info["lineas_mostradas"], "lineas; bucle en lineas", info["rango"],
          "; alto", info["alto_cm"], "cm")
    print("lineas del bucle omitidas:", info["omitidas"])
