# -*- coding: utf-8 -*-
"""
Figure 4 of the article: LPI* versus vehicle load-distance, with the Pareto front.

Run it after global_analysis/a3_population_analysis.py:  python figure_pareto.py
"""
import json
import os

import matplotlib.patheffects as pe
import matplotlib.pyplot as plt
import pandas as pd

from figure_style import ROOT, save

OUT = os.path.join(ROOT, "global_analysis", "results")

plt.rcParams.update({"font.size": 9.8, "axes.edgecolor": "#52514e",
                     "axes.labelcolor": "#0b0b0b", "xtick.color": "#52514e", "ytick.color": "#52514e",
                     "axes.spines.top": False, "axes.spines.right": False})
TXT, TXT2, GRID = "#0b0b0b", "#52514e", "#d9d8d4"
BLUE, ORANGE, GREEN, PURPLE, GRAY = "#2a78d6", "#eb6834", "#1baf7a", "#6250d6", "#8c8b86"
W, H = 348.74 / 72, 241.98 / 72      # figure size (in)
HALO = [pe.withStroke(linewidth=1.2, foreground="white")]
MARKER = {"P0": (GRAY, "o"), "C1a": ("#eda100", "D"), "C2a": (GREEN, "s"), "C2b": (BLUE, "^"),
          "C3": (PURPLE, "v"), "C2e": (ORANGE, "*")}


def draw_pareto(U, alt, star_row):
    fig, ax = plt.subplots(figsize=(W, H))
    fig.subplots_adjust(left=0.1153, right=0.9794, bottom=0.1455, top=0.9702)
    ax.scatter(U.LD_veh_DU, U.LPI_norm, s=4, color="#b9b8b2", lw=0,
               label=f"Distinct feasible layouts (n = {len(U)})")
    f = U[U.pareto_LPI_LDveh].sort_values("LD_veh_DU")
    ax.step(f.LD_veh_DU, f.LPI_norm, where="post", color=TXT2, lw=1.1, label="Pareto front (LPI*, LDveh)")
    for c in ["P0", "C2a", "C2b", "C3"]:
        col, m = MARKER[c]
        ax.plot(alt.loc[c, "LD_veh_DU"], alt.loc[c, "LPI_norm"], m, ms=8, mfc=col, mec="white", mew=1.2, zorder=5)
        ax.annotate(c, (alt.loc[c, "LD_veh_DU"], alt.loc[c, "LPI_norm"]), xytext=(6, -3), textcoords="offset points",
                    fontsize=10, color=TXT, path_effects=HALO)
    col, m = MARKER["C2e"]
    ax.plot(star_row["LD_veh_DU"], star_row["LPI_norm"], m, ms=11, mfc=col, mec="white", mew=1.0, zorder=6)
    ax.annotate("C2e", (star_row["LD_veh_DU"], star_row["LPI_norm"]), xytext=(-8, 0), textcoords="offset points",
                fontsize=10, ha="right", va="center", color=TXT, path_effects=HALO)
    ax.set_xlabel("Vehicle load–distance LDveh, D-U (moves·r.u.; lower is better)", fontsize=10.4)
    ax.set_ylabel("LPI* (0–1; higher is better)", fontsize=10.4)
    ax.grid(color=GRID, lw=0.5)
    ax.legend(frameon=False, fontsize=9.4, loc="upper right", markerscale=3, labelspacing=0.35,
              handlelength=1.5, handletextpad=0.6, borderaxespad=0.3)
    save(fig, "fig04_pareto")


def main():
    alt = pd.read_csv(OUT + "/a3_alternatives_metrics.csv", index_col=0)
    U = pd.read_csv(OUT + "/a3_feasible_union.csv")
    c2e = json.load(open(OUT + "/a3_summary.json"))["pareto"]["C2e"]
    draw_pareto(U, alt, c2e)


if __name__ == "__main__":
    main()
