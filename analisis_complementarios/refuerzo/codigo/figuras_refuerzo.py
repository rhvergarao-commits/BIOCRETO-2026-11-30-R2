# -*- coding: utf-8 -*-
"""Figuras del refuerzo cuantitativo (mismo estilo que figuras_BIOCRETO.py). Uso: python figuras_refuerzo.py"""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import nucleo as nu

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.5, "axes.edgecolor": "#52514e",
                     "axes.labelcolor": "#0b0b0b", "xtick.color": "#52514e", "ytick.color": "#52514e",
                     "axes.spines.top": False, "axes.spines.right": False, "svg.fonttype": "none"})
TXT, TXT2, GRID = "#0b0b0b", "#52514e", "#d9d8d4"
AZUL, NAR, VERDE, MOR, GRIS = "#2a78d6", "#eb6834", "#1baf7a", "#6250d6", "#8c8b86"
MARCA = {"P0": (GRIS, "o"), "C1a": ("#eda100", "D"), "C2a": (VERDE, "s"), "C2b": (AZUL, "^"),
         "C3": (MOR, "v"), "C2e": (NAR, "*")}


def guardar(fig, nombre):
    for ext in ("svg", "pdf"):
        fig.savefig(f"{nu.FIG}/{nombre}.{ext}", bbox_inches="tight")
    fig.savefig(f"{nu.FIG}/{nombre}.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def ecdf(ax, v, **kw):
    v = np.sort(v)
    ax.step(v, np.arange(1, len(v) + 1) / len(v), where="post", **kw)


def fig_R1(df, alt, star):
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 2.9), sharey=True)
    paneles = [("(a) Área 7 residual (familia C2)", "ENUM_RES", "AZAR_RES", ["P0", "C2a", "C2b", "C2e"]),
               ("(b) Núcleo 1-2-3 fijo (familia C3)", "ENUM_ANC", "AZAR_ANC", ["P0", "C3"])]
    for ax, (tit, fe, fa, confs) in zip(axs, paneles):
        a = df[(df.familia == fa) & df.factible].drop_duplicates("huella").IDL_norm
        e = df[(df.familia == fe) & df.factible].drop_duplicates("huella").IDL_norm
        ecdf(ax, a, color=GRIS, lw=1.6, label=f"Colocación aleatoria\n(n = {len(a)})")
        ecdf(ax, e, color=AZUL, lw=1.6, label=f"CORELAP, todos\nlos órdenes (n = {len(e)})")
        for n_, c in enumerate(confs):
            x = star if c == "C2e" else alt.loc[c, "IDL_norm"]
            col, m = MARCA[c]
            ax.axvline(x, color=col, lw=1, ls=(0, (3, 2)))
            ha = {"C2a": "right", "C2b": "right", "C2e": "left"}.get(c, "center")
            ax.text(x + {"right": -0.008, "left": 0.008}.get(ha, 0), 1.03, c, color=TXT, ha=ha, va="bottom",
                    fontsize=7.5)
        ax.set_title(tit, loc="left", fontsize=8.5, color=TXT, pad=12)
        ax.set_xlabel("IDL* (0-1), escenario base")
        ax.set_xlim(0, 1)
        ax.grid(axis="both", color=GRID, lw=0.5)
        lg = ax.legend(frameon=True, fontsize=6.8, loc="upper right" if fe == "ENUM_ANC" else "upper left",
                       bbox_to_anchor=(1.02, 0.80) if fe == "ENUM_ANC" else (0.01, 0.97), framealpha=1, edgecolor="none",
                       handlelength=1.1, handletextpad=0.5, borderaxespad=0.2, labelspacing=0.6)
    axs[0].set_ylabel("Proporción acumulada de distribuciones")
    guardar(fig, "figR1_poblacion_referencia_IDL")


def fig_R2(U, alt, star_row):
    fig, ax = plt.subplots(figsize=(5.4, 3.6))
    ax.scatter(U.LD_veh_DU, U.IDL_norm, s=4, color="#b9b8b2", lw=0,
               label=f"Distribuciones factibles y distintas (n = {len(U)})")
    f = U[U.pareto_IDL_LDveh].sort_values("LD_veh_DU")
    ax.step(f.LD_veh_DU, f.IDL_norm, where="post", color=TXT2, lw=1.1, label="Frontera de Pareto (IDL*, LDveh)")
    for c in ["P0", "C2a", "C2b", "C3"]:
        col, m = MARCA[c]
        ax.plot(alt.loc[c, "LD_veh_DU"], alt.loc[c, "IDL_norm"], m, ms=8, mfc=col, mec="white", mew=1.2, zorder=5)
        ax.annotate(c, (alt.loc[c, "LD_veh_DU"], alt.loc[c, "IDL_norm"]), xytext=(6, -3), textcoords="offset points",
                    fontsize=7.5, color=TXT)
    col, m = MARCA["C2e"]
    ax.plot(star_row["LD_veh_DU"], star_row["IDL_norm"], m, ms=11, mfc=col, mec="white", mew=1.0, zorder=6)
    ax.annotate("C2e", (star_row["LD_veh_DU"], star_row["IDL_norm"]), xytext=(-8, 0), textcoords="offset points",
                fontsize=7.5, ha="right", va="center")
    ax.set_xlabel("Carga–distancia vehicular LDveh, D-U (mov·u.r.; menor es mejor)")
    ax.set_ylabel("IDL* (0-1; mayor es mejor)")
    ax.grid(color=GRID, lw=0.5)
    ax.legend(frameon=False, fontsize=7, loc="upper right", markerscale=3)
    guardar(fig, "figR2_pareto_IDL_LDveh")


def fig_R3():
    s = pd.read_csv(nu.OUT + "/a4_sobol.csv")
    ci = pd.read_csv(nu.OUT + "/a4_sobol_IC_C2b_P0.csv", index_col=0)
    y = np.load(nu.OUT + "/a4_muestra_IDL.npy")
    fig, axs = plt.subplots(1, 2, figsize=(7.4, 2.9), gridspec_kw=dict(width_ratios=[1.25, 1]))
    ax = axs[0]
    orden = ["T", "R", "adyacencia", "alpha", "M"]
    etiquetas = ["Intensidades T", "Escala R", "Regla de adyacencia", "Ponderación α", "Perturbación de M0"]
    sal = [("DeltaIDL_C2b_P0", AZUL, "ΔIDL* C2b − P0"), ("DeltaIDL_C2b_C3", MOR, "ΔIDL* C2b − C3")]
    w = 0.38
    for k, (o, col, lab) in enumerate(sal):
        g = s[s.salida == o].set_index("grupo").loc[orden]
        yy = np.arange(len(orden)) + (k - 0.5) * w
        ax.barh(yy, g.ST, height=w * 0.9, color=col, alpha=0.35, lw=0, label=f"{lab}: índice total")
        ax.barh(yy, g.S1.clip(lower=0), height=w * 0.9, color=col, lw=0, label=f"{lab}: primer orden")
        if o == "DeltaIDL_C2b_P0":
            c = ci.loc[orden]
            ax.errorbar(g.ST, yy, xerr=[g.ST - c["ST_p2.5"],
                                        (c["ST_p97.5"] - g.ST)], fmt="none", ecolor=TXT, lw=0.7, capsize=1.5)
    ax.set_yticks(range(len(orden)), etiquetas)
    ax.invert_yaxis()
    ax.set_xlabel("Índice de Sobol (fracción de la varianza)")
    ax.set_title("(a) Contribución de cada grupo de supuestos", loc="left", fontsize=8.5)
    ax.grid(axis="x", color=GRID, lw=0.5)
    ax.legend(frameon=False, fontsize=6.8, loc="upper center", bbox_to_anchor=(0.4, -0.2), ncol=2)
    ax = axs[1]
    confs = ["C1a", "C2a", "C2b", "C3"]
    d = [y[:, j + 1] - y[:, 0] for j in range(4)]
    bp = ax.boxplot(d, whis=(1, 99), widths=0.55, showfliers=False, patch_artist=True,
                    medianprops=dict(color=TXT, lw=1.2))
    for patch, c in zip(bp["boxes"], confs):
        patch.set_facecolor(MARCA[c][0]); patch.set_alpha(0.55); patch.set_edgecolor(TXT2)
    ax.axhline(0, color=TXT2, lw=0.8)
    ax.set_xticks(range(1, 5), confs)
    ax.set_ylabel("IDL* alternativa − IDL* P0")
    ax.set_title("(b) Mejora sobre P0 (32 768 escenarios)", loc="left", fontsize=8.5)
    ax.grid(axis="y", color=GRID, lw=0.5)
    fig.tight_layout()
    guardar(fig, "figR3_sensibilidad_global")


def main():
    df = pd.read_csv(nu.OUT + "/a2_poblacion.csv")
    df["factible"] = df["factible"].fillna(False).astype(bool)
    alt = pd.read_csv(nu.OUT + "/a3_alternativas_metricas.csv", index_col=0)
    U = pd.read_csv(nu.OUT + "/a3_union_factible.csv")
    c2e = json.load(open(nu.OUT + "/a3_resumen.json"))["pareto"]["C2e"]
    fig_R1(df, alt, c2e["IDL_norm"])
    fig_R2(U, alt, c2e)
    fig_R3()


if __name__ == "__main__":
    main()
