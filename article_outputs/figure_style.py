"""Shared settings of the article figures: package folders, fonts and export (SVG, PDF and 600-dpi PNG)."""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES, FIG = os.path.join(ROOT, "results"), os.path.join(ROOT, "figures")
os.makedirs(FIG, exist_ok=True)

_installed = {f.name for f in font_manager.fontManager.ttflist}
SANS = next(f for f in ("Arial", "Liberation Sans", "DejaVu Sans") if f in _installed)
MONO = next(f for f in ("Consolas", "DejaVu Sans Mono") if f in _installed)
plt.rcParams.update({"font.family": SANS, "figure.dpi": 600, "pdf.fonttype": 42, "svg.fonttype": "path",
                     "mathtext.fontset": "custom", "mathtext.rm": SANS, "mathtext.it": f"{SANS}:italic"})


def save(fig, name):
    for ext in ("svg", "pdf", "png"):
        fig.savefig(os.path.join(FIG, f"{name}.{ext}"), dpi=600)
    plt.close(fig)
