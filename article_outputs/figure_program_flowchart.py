# -*- coding: utf-8 -*-
"""
Figure 1 of the article: flowchart of the Python program, with the CORELAP loop (column width, 8.4 cm).

Run:  python figure_program_flowchart.py
"""
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Polygon

from figure_style import MONO, SANS, save

CM = 1 / 2.54
W = 8.4                                       # column width of the article (cm)
TXT, TXT2 = "#1a1a1a", "#52514e"
DARK_BLUE, BLUE, LIGHT_BLUE = "#1c2b4a", "#2a78d6", "#eef4fc"
BOX_GRAY = "#f3f4f8"
FUNC = "#b04a00"                              # function names of the program


def new_canvas(height):
    fig = plt.figure(figsize=(W * CM, height * CM))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(height, 0)                      # y downward, in cm
    ax.axis("off")
    return fig, ax


# =============================================================================
# Flowchart of the program
# =============================================================================
class TextChecker:
    """Records each text with its box and warns at the end if it overflows."""

    def __init__(self, fig, ax):
        self.fig, self.ax, self.pairs = fig, ax, []

    def add(self, t, box, slack=0.06):
        self.pairs.append((t, box, slack))

    def verify(self):
        r = self.fig.canvas.get_renderer()
        inv = self.ax.transData.inverted()
        for t, (x0, y0, x1, y1), h in self.pairs:
            bb = t.get_window_extent(r)
            (a0, b0), (a1, b1) = inv.transform([[bb.x0, bb.y0], [bb.x1, bb.y1]])
            ya, yb = sorted((b0, b1))
            if a0 < x0 + h - 1e-9 or a1 > x1 - h + 1e-9 or ya < y0 + 0.02 or yb > y1 - 0.02:
                print(f"text outside its box: {t.get_text()!r} {a0:.2f}-{a1:.2f} in {x0:.2f}-{x1:.2f}")


def box(ax, x0, y0, x1, y1, fc=BOX_GRAY, ec=DARK_BLUE, lw=0.7, r=0.07, ls="-", z=2):
    ax.add_patch(FancyBboxPatch((x0, y0), x1 - x0, y1 - y0, boxstyle=f"round,pad=0,rounding_size={r}",
                                fc=fc, ec=ec, lw=lw, ls=ls, zorder=z))
    return (x0, y0, x1, y1)


def arrow(ax, pts, z=3):
    """Polyline with an arrowhead at the end (pts in cm)."""
    for (a, b), (c, d) in zip(pts[:-2], pts[1:-1]):
        ax.plot([a, c], [b, d], color=TXT2, lw=0.75, solid_capstyle="butt", zorder=z)
    ax.add_patch(FancyArrowPatch(pts[-2], pts[-1], arrowstyle="-|>,head_length=2.6,head_width=1.5",
                                 color=TXT2, lw=0.75, shrinkA=0, shrinkB=0, zorder=z))


def segments(ax, x, y, segs, ha="left"):
    """One line with segments in different fonts: segs = [(text, family, size, weight, color, style)]."""
    r = ax.figure.canvas.get_renderer()
    inv = ax.transData.inverted()
    artists, width = [], 0.0
    for txt, fam, size, weight, col, style in segs:
        t = ax.text(0, y, txt, family=fam, size=size, weight=weight, color=col, style=style,
                    ha="left", va="center", zorder=6)
        bb = t.get_window_extent(r)
        w = abs(inv.transform([[bb.x1, 0]])[0][0] - inv.transform([[bb.x0, 0]])[0][0])
        artists.append((t, w))
        width += w
    x0 = x - width / 2 if ha == "center" else x
    for t, w in artists:
        t.set_x(x0)
        x0 += w
    return [t for t, _ in artists]


def sans(txt, size=7.0, weight="normal", col=TXT, style="normal"):
    return (txt, SANS, size, weight, col, style)


def mono(txt, size=7.0, weight="bold", col=FUNC):
    return (txt, MONO, size, weight, col, "normal")


def draw_flowchart():
    H = 9.05
    fig, ax = new_canvas(H)
    chk = TextChecker(fig, ax)
    X0, X1 = 0.04, W - 0.04
    LH = 0.255                                # line spacing (cm)

    def put_lines(xc, yc, rows, bx, ha="center"):
        n = len(rows)
        for k, segs in enumerate(rows):
            yy = yc + (k - (n - 1) / 2) * LH
            for t in segments(ax, xc, yy, segs, ha=ha):
                chk.add(t, bx)

    # --- A. Inputs
    A = box(ax, X0, 0.04, X1, 0.90)
    put_lines(W / 2, 0.47, [[sans("Inputs: ", weight="bold"), mono("parameters_BIOCRETO.json", col=TXT)],
                            [sans("eight areas and shares, relationship matrix M0,")],
                            [sans("outline and site gate, intensities $\\mathrm{T}_{ij}$, scales, and weights")]], A)
    # --- B. Grid and baseline
    yb0, yb1 = 1.15, 1.83
    B1 = box(ax, X0, yb0, 3.95, yb1)
    B2 = box(ax, 4.45, yb0, X1, yb1)
    put_lines((X0 + 3.95) / 2, (yb0 + yb1) / 2, [[mono("Grid(h=2.5)")], [sans("1302 cells of 2.5 r.u.")]], B1)
    put_lines((4.45 + X1) / 2, (yb0 + yb1) / 2, [[mono("reconstruct_baseline()")],
                                               [sans("baseline layout P0")]], B2)
    arrow(ax, [((X0 + 3.95) / 2, 0.90), ((X0 + 3.95) / 2, yb0)])
    arrow(ax, [(3.95, (yb0 + yb1) / 2), (4.45, (yb0 + yb1) / 2)])

    # --- C. CORELAP loop
    yf0, yf1 = 2.08, 6.98
    F = box(ax, X0, yf0, X1, yf1, fc=LIGHT_BLUE, ec=BLUE, lw=0.8, r=0.10, z=1)
    arrow(ax, [((4.45 + X1) / 2, yb1), ((4.45 + X1) / 2, yf0)])
    for t in segments(ax, 0.20, yf0 + 0.22, [mono("corelap()"),
                                             sans("  six variants: C1, C2, and C3; tie-break a or b",
                                                  col=TXT2)]):
        chk.add(t, F)
    sx0, sx1 = 0.24, 6.86                     # step boxes
    xc = (sx0 + sx1) / 2
    steps = [
        (2.52, 3.12, "1", [[sans("Selection: ", weight="bold"), sans("highest TCR first; then, relationship")],
                           [sans("A, E, I, O, U, or X with the areas already placed")]]),
        (3.32, 3.92, "2", [[sans("Placement: ", weight="bold"), sans("each adjacent free cell is a")],
                           [sans("seed; "), mono("grow()"), sans(" grows the footprint of the area")]]),
        (4.12, 4.72, "3", [[sans("Validity: ", weight="bold"), sans("the free space stays connected;")],
                           [sans("in C2 and C3, site gate reserved, H5, and H6")]]),
        (4.92, 5.52, "4", [[sans("Placing rating (PR): ", weight="bold"), sans("highest wins (tie-breaks:")],
                           [sans("boundary, perimeter, seed); footprint is fixed")]]),
    ]
    for y0, y1, num, rows in steps:
        bx = box(ax, sx0, y0, sx1, y1, fc="white", ec=BLUE, lw=0.7)
        ax.add_patch(Circle((sx0 + 0.25, (y0 + y1) / 2), 0.135, fc=BLUE, ec="none", zorder=5))
        ax.text(sx0 + 0.25, (y0 + y1) / 2, num, ha="center", va="center", size=7.0, weight="bold",
                color="white", zorder=6)
        put_lines(sx0 + 0.50, (y0 + y1) / 2, rows, bx, ha="left")
    for (_, y1, _, _), (y0, _, _, _) in zip(steps[:-1], steps[1:]):
        arrow(ax, [(xc, y1), (xc, y0)])
    # decision diamond
    yd, dw, dh = 5.98, 2.70, 0.56
    ax.add_patch(Polygon([(xc - dw / 2, yd), (xc, yd - dh / 2), (xc + dw / 2, yd), (xc, yd + dh / 2)],
                         closed=True, fc="white", ec=DARK_BLUE, lw=0.7, zorder=2))
    t = ax.text(xc, yd, "areas left?", ha="center", va="center", size=7.0, color=TXT, zorder=6)
    chk.add(t, (xc - dw / 4, yd - dh / 2, xc + dw / 4, yd + dh / 2), slack=-0.25)
    arrow(ax, [(xc, steps[-1][1]), (xc, yd - dh / 2)])
    xl = 7.42                                  # lane of the loop
    arrow(ax, [(xc + dw / 2, yd), (xl, yd), (xl, (steps[0][0] + steps[0][1]) / 2),
               (sx1, (steps[0][0] + steps[0][1]) / 2)])
    ax.text(xc + dw / 2, yd - 0.12, "yes", ha="left", va="bottom", size=7.0, color=TXT2, zorder=6)
    ax.text(xl + 0.10, 4.2, "next area", ha="left", va="center", size=7.0, color=TXT2, rotation=90,
            zorder=6)
    y5a, y5b = 6.44, 6.84
    C5 = box(ax, sx0, y5a, sx1, y5b, fc="white", ec=BLUE, lw=0.7)
    put_lines(xc, (y5a + y5b) / 2, [[sans("C2 and C3: the remaining free space becomes area 7")]], C5)
    arrow(ax, [(xc, yd + dh / 2), (xc, y5a)])
    ax.text(xc + 0.16, yd + dh / 2 - 0.05, "no", ha="left", va="top", size=7.0, color=TXT2, zorder=6)

    # --- D. Routes, constraints and evaluation
    yg0, yg1 = 7.24, 8.06
    widths = [2.15, 2.30]
    widths.append(X1 - X0 - sum(widths) - 2 * 0.30)
    G, gx0 = [], X0
    for gw, rows in zip(widths, [
        [[mono("routes()")], [sans("shortest paths")], [sans("(Dijkstra)")]],
        [[mono("constraints()")], [sans("H1 to H9:")], [sans("feasible?")]],
        [[mono("evaluate()"), sans(" LPI*, A, and X")], [mono("spatial_metrics()")],
         [sans("load–distance, L7")]],
    ]):
        bx = box(ax, gx0, yg0, gx0 + gw, yg1)
        put_lines(gx0 + gw / 2, (yg0 + yg1) / 2, rows, bx)
        G.append(bx)
        gx0 += gw + 0.30
    for a, b in zip(G[:-1], G[1:]):
        arrow(ax, [(a[2], (yg0 + yg1) / 2), (b[0], (yg0 + yg1) / 2)])
    gx = (G[0][0] + G[0][2]) / 2
    arrow(ax, [(gx, y5b), (gx, yg0)])
    ax.text(gx + 0.10, (yf1 + yg0) / 2, "P0 and each variant", ha="left", va="center", size=6.6, color=TXT2,
            style="italic", zorder=6)

    # --- E. Outputs
    yh0, yh1 = 8.36, H - 0.04
    Hc = box(ax, X0, yh0, X1, yh1)
    gx3 = (G[2][0] + G[2][2]) / 2
    arrow(ax, [(gx3, yg1), (gx3, yh0)])
    put_lines(W / 2, (yh0 + yh1) / 2, [[sans("Outputs: ", weight="bold"), mono("results/", col=TXT),
                                        sans(" (CSV and JSON), log, and figures")],
                                       [sans("sensitivity: 28 reconstructions and 180 scenarios", col=TXT2)]], Hc)
    chk.verify()
    save(fig, "fig01_program_flowchart")


if __name__ == "__main__":
    draw_flowchart()
