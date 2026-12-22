# -*- coding: utf-8 -*-
"""
Key indicators of BIOCRETO: current layout (P0) versus the proposal (C2b). Figure 3 of the article.

Generates, from the results already computed by the model (it does not run
CORELAP again or recompute the indicators):
  - results/table_key_indicators.csv            (values with their source file)
  - figures/fig03_key_indicators.{svg,pdf,png}  (page width, 17 cm)

Usage:  python figure_key_indicators.py
"""
import csv
import json
import os

import matplotlib.pyplot as plt
import matplotlib.ticker
import matplotlib.transforms as mtransforms
from matplotlib.patches import Patch
import numpy as np

from figure_style import FIG, RES, ROOT, save

REF = os.path.join(ROOT, "global_analysis", "results")
CURRENT, PROPOSED = "P0", "C2b"


# ---------------------------------------------------------------------------
# 1. Reading of the model results
# ---------------------------------------------------------------------------
def read_csv(path, key):
    with open(path, encoding="utf-8") as f:
        return {row[key]: row for row in csv.DictReader(f)}


res = read_csv(os.path.join(ROOT, "results_BIOCRETO.csv"), "configuration")
P = json.load(open(os.path.join(ROOT, "parameters_BIOCRETO.json"), encoding="utf-8"))
G = json.load(open(os.path.join(RES, "geometry_and_layouts.json"), encoding="utf-8"))
sens_ev = read_csv(os.path.join(RES, "evaluation_sensitivity_summary.csv"), "configuration")
sens_co = read_csv(os.path.join(RES, "construction_sensitivity_summary.csv"), "configuration")
glob = read_csv(os.path.join(REF, "a4_rank_acceptability.csv"), "")
glob_res = json.load(open(os.path.join(REF, "a4_summary.json"), encoding="utf-8"))
with open(os.path.join(REF, "a3_percentiles.csv"), encoding="utf-8") as f:
    pct = {(r["configuration"], r["population"], r["metric"]): r for r in csv.DictReader(f)}


def v(conf, col):
    return float(res[conf][col])


def i(conf, col):
    return int(round(float(res[conf][col])))


# Consistency checks: the values read are rebuilt from their definitions
alpha = P["base_evaluation"]["alpha"]
flow = P["flows_per_order"][P["base_evaluation"]["intensity"]]          # F-DU
for c in (CURRENT, PROPOSED):
    F = np.array(G["shared_edges"][c])
    adjacent = {k: F[int(k[0]), int(k[2])] >= P["geometry"]["adjacency_min_edges"] for k in flow}
    ifo = 100 * sum(t for k, t in flow.items() if adjacent[k]) / sum(flow.values())
    assert abs(ifo - v(c, "Ifo")) < 1e-4, (c, ifo)
    ld = 3 * v(c, "d_entrance_3") + 14 * v(c, "d_loader_1_2")
    assert abs(ld - v(c, "LD_veh_DU")) < 1e-4, (c, ld)
    lpi = (alpha * v(c, "Ifo") + (1 - alpha) * v(c, "Ifs_norm")) / 100
    assert abs(lpi - v(c, "LPI_norm")) < 1e-5, (c, lpi)
    assert res[c]["feasible"] == "True"


# ---------------------------------------------------------------------------
# 2. Table
# ---------------------------------------------------------------------------
MINUS = "−"


def num(x, d=2):
    s = f"{x:,.{d}f}" if abs(x) >= 10000 else f"{x:.{d}f}"   # thousands separator only from 5 digits, as in the article
    s = s.replace(",", "\u00a0")
    return s.replace("-", MINUS)


def signed(x, d=2, suffix=""):
    s = f"{abs(x):.{d}f}{suffix}"
    return ("+" if x > 0 else MINUS if x < 0 else "") + s


def rel(a, b):
    return signed(100 * (b - a) / a, 1, "%")


def of(a, b):
    return f"{a} of {b}"


R_RES = "results_BIOCRETO.csv"
rows = []   # (group, indicator, current, proposed, change, source)


def row(group, ind, act, prop, change, source):
    rows.append(dict(group=group, indicator=ind, current=act, proposed=prop, change=change, source=source))


g = "Material flow"
a, b = v(CURRENT, "Ifo"), v(PROPOSED, "Ifo")
row(g, "Flow between contiguous areas, Ifo (%)", num(a), num(b), signed(b - a, 2, "\u00a0pp"), R_RES + ": Ifo")
a, b = v(CURRENT, "d_loader_1_2"), v(PROPOSED, "d_loader_1_2")
row(g, "Loader travel stockpile–hoppers, d(1, 2) (r.u.)", num(a), num(b), rel(a, b), R_RES + ": d_loader_1_2")
a, b = v(CURRENT, "d_entrance_3"), v(PROPOSED, "d_entrance_3")
row(g, "Mixer travel entrance–loading area, d(entrance, 3) (r.u.)", num(a), num(b), rel(a, b), R_RES + ": d_entrance_3")
a, b = v(CURRENT, "LD_veh_DU"), v(PROPOSED, "LD_veh_DU")
row(g, "Vehicle load–distance, LDveh D-U (moves·r.u.)", num(a), num(b), rel(a, b), R_RES + ": LD_veh_DU")
a, b = v(CURRENT, "LD_veh_DA"), v(PROPOSED, "LD_veh_DA")
row(g, "Vehicle load–distance, LDveh D-A (moves·r.u.)", num(a), num(b), rel(a, b), R_RES + ": LD_veh_DA")

g = "Closeness relationships and overall index"
a, b = i(CURRENT, "A_satisfied"), i(PROPOSED, "A_satisfied")
row(g, "A relationships satisfied", of(a, i(CURRENT, "A_total")), of(b, i(PROPOSED, "A_total")), signed(b - a, 0), R_RES + ": A_satisfied")
a, b = i(CURRENT, "X_present"), i(PROPOSED, "X_present")
row(g, "X relationships present", of(a, i(CURRENT, "X_total")), of(b, i(PROPOSED, "X_total")), signed(b - a, 0), R_RES + ": X_present")
a, b = v(CURRENT, "Ifs_norm"), v(PROPOSED, "Ifs_norm")
row(g, "Closeness index, Ifs* (%)", num(a), num(b), signed(b - a, 2, "\u00a0pp"), R_RES + ": Ifs_norm")
a, b = v(CURRENT, "LPI_norm"), v(PROPOSED, "LPI_norm")
row(g, "LPI* (0–1; α = 0.5)", num(a, 3), num(b, 3), signed(b - a, 3), R_RES + ": LPI_norm")

g = "Pedestrian circulation and evacuation"
a, b = v(CURRENT, "LD_ped"), v(PROPOSED, "LD_ped")
row(g, "Pedestrian load–distance, LDped (moves·r.u.)", num(a), num(b), rel(a, b), R_RES + ": LD_ped")
a, b = v(CURRENT, "L7_ped"), v(PROPOSED, "L7_ped")
row(g, "Pedestrian travel within the yard, L7 (moves·r.u.)", num(a), num(b), rel(a, b), R_RES + ": L7_ped")
a, b = i(CURRENT, "evac_routes_crossing_7"), i(PROPOSED, "evac_routes_crossing_7")
row(g, "Evacuation routes that cross the yard", of(a, i(CURRENT, "evac_routes_total")), of(b, i(PROPOSED, "evac_routes_total")),
    signed(b - a, 0), R_RES + ": evac_routes_crossing_7")
a, b = v(CURRENT, "d_8_entrance"), v(PROPOSED, "d_8_entrance")
row(g, "Distance from the assembly point to the entrance (r.u.)", num(a), num(b), rel(a, b), R_RES + ": d_8_entrance")

g = "Feasibility and robustness"
hk = [k for k in res[CURRENT] if k.startswith("H")]
na = sum(res[CURRENT][k] == "True" for k in hk)
nb = sum(res[PROPOSED][k] == "True" for k in hk)
row(g, "Constraints H1–H9 satisfied", of(na, len(hk)), of(nb, len(hk)), "no change" if na == nb else signed(nb - na, 0),
    R_RES + ": H1-H9")
pa = float(pct[(CURRENT, "RAND_RES", "LPI*")]["percentile"])
pb = float(pct[(PROPOSED, "RAND_RES", "LPI*")]["percentile"])
n_random = int(pct[(CURRENT, "RAND_RES", "LPI*")]["n"])
row(g, f"Percentile of LPI* among {n_random} random feasible layouts",
    num(pa, 1), num(pb, 1), signed(pb - pa, 1), "global_analysis/results/a3_percentiles.csv (RAND_RES)")
n_ev = int(sens_ev[PROPOSED]["scenarios"])
k_ev = round(float(sens_ev[PROPOSED]["fraction_LPInorm_above_P0"]) * n_ev)
n_co = int(sens_co[PROPOSED]["n_configurations"])
k_co = round(float(sens_co[PROPOSED]["fraction_LPInorm_above_P0"]) * int(sens_co[PROPOSED]["n_feasible"]))
n_gl = int(glob_res["N_sample"])
k_gl = round(float(glob[PROPOSED]["P_above_P0"]) * n_gl)
f_gl = lambda x: f"{x:,}".replace(",", "\u00a0")
all_ok = (k_ev == n_ev) and (k_co == n_co) and (k_gl == n_gl)
row(g, f"Sensitivity scenarios with LPI* higher than in P0 ({n_ev}; {n_co}; {f_gl(n_gl)})", "—",
    "100%" if all_ok else f"{k_ev}/{n_ev}; {k_co}/{n_co}; {f_gl(k_gl)}/{f_gl(n_gl)}", "—",
    "results/evaluation_sensitivity_summary.csv; results/construction_sensitivity_summary.csv; global_analysis/results/a4_rank_acceptability.csv")

with open(os.path.join(RES, "table_key_indicators.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["group", "indicator", "current", "proposed", "change", "source"])
    w.writeheader()
    for r in rows:
        w.writerow({k: (r[k].replace("\u00a0", " ") if isinstance(r[k], str) else r[k]) for k in r})


# ---------------------------------------------------------------------------
# 3. Figure
# ---------------------------------------------------------------------------
plt.rcParams.update({"font.size": 7.8, "axes.edgecolor": "#52514e",
                     "axes.linewidth": 0.6,
                     "xtick.color": "#52514e", "ytick.color": "#0b0b0b",
                     "xtick.major.width": 0.6, "ytick.major.size": 0, "xtick.major.size": 2.5})
TXT, TXT2, GRID, BACKGROUND = "#0b0b0b", "#52514e", "#d9d8d4", "#ffffff"
C1, C2 = "#2a78d6", "#eb6834"          # same series as the figures of the article
ROWS = [PROPOSED, CURRENT]             # from bottom to top: P0 on top
LABEL = {CURRENT: "Current (P0)", PROPOSED: "Proposed (C2b)"}


def panels():
    d = {}
    # (a) material flow: vehicle load-distance by flow (D-U)
    t12, t3 = 14, 3   # moves per order of the loader and of the mixer (F-DU, Table 2)
    d["a"] = dict(
        title="(a) Material flow\nLDveh per order, D-U (moves·r.u.)",
        seg={c: [t12 * v(c, "d_loader_1_2"), t3 * v(c, "d_entrance_3")] for c in ROWS},
        names=[f"Loader, stockpile→hoppers ({t12} moves)", f"Mixer, site gate↔loading ({t3} moves)"],
        total=lambda c: v(c, "LD_veh_DU"), fmt=lambda x: f"{x:.0f}", xmax=None, threshold=None,
        change=lambda: rel(v(CURRENT, "LD_veh_DU"), v(PROPOSED, "LD_veh_DU")))
    # (b) LPI* and its composition
    d["b"] = dict(
        title=f"(b) Layout performance index LPI*\nα·$I_{{fo}}$ + (1 − α)·$I_{{fs}}$*, α = {alpha:g}",
        seg={c: [alpha * v(c, "Ifo") / 100, (1 - alpha) * v(c, "Ifs_norm") / 100] for c in ROWS},
        names=["Flow, α·$I_{fo}$", "Closeness, (1 − α)·$I_{fs}$*"],
        total=lambda c: v(c, "LPI_norm"), fmt=lambda x: f"{x:.3f}", xmax=1.0, threshold=None, slack=1.50,
        change=lambda: signed(v(PROPOSED, "LPI_norm") - v(CURRENT, "LPI_norm"), 3))
    # (c) pedestrian circulation: part of the travel that crosses the vehicle yard
    d["c"] = dict(
        title="(c) Pedestrian circulation\nLDped per order (moves·r.u.)",
        seg={c: [v(c, "LD_ped") - v(c, "L7_ped"), v(c, "L7_ped")] for c in ROWS},
        names=["Outside the yard", "Inside the yard, L7"],
        total=lambda c: v(c, "LD_ped"), fmt=lambda x: f"{x:.0f}", xmax=None, threshold=None,
        change=lambda: rel(v(CURRENT, "LD_ped"), v(PROPOSED, "LD_ped")))
    return d


def draw(ax, p, y_labels=True, height=0.56):
    xmax = p["xmax"] or 1.0 * max(p["total"](c) for c in ROWS)
    ax.set_xlim(0, xmax * p.get("slack", 1.55))
    if p["xmax"]:
        ticks = np.linspace(0, p["xmax"], 6)
    else:
        ticks = [t for t in matplotlib.ticker.MaxNLocator(4).tick_values(0, xmax) if t <= xmax * 1.10]
    ax.set_xticks(ticks)
    ax.spines["bottom"].set_bounds(0, ticks[-1])
    ax.set_ylim(-0.6, 1.6)
    for y, c in enumerate(ROWS):
        x0 = 0.0
        for k, w in enumerate(p["seg"][c]):
            if w <= 0:
                continue
            ax.barh(y, w, left=x0, height=height, color=(C1, C2)[k], edgecolor=BACKGROUND, linewidth=1.0, zorder=3)
            x0 += w
        tot = p["total"](c)
        txt = p["fmt"](tot) + (f"  ({p['change']()})" if c == PROPOSED else "")
        ax.text(tot + 0.015 * xmax, y, txt, va="center", ha="left", color=TXT, fontsize=7.8, zorder=4)
    if p["threshold"] is not None:
        ax.axvline(p["threshold"], color=TXT2, lw=0.7, ls=(0, (3, 2)), zorder=2)
        ax.text(p["threshold"] + 0.02, 1.45, f"threshold {p['threshold']:g}", ha="left", va="center", color=TXT2, fontsize=6.5)
    ax.set_yticks(range(len(ROWS)))
    ax.set_yticklabels([LABEL[c] for c in ROWS] if y_labels else [], fontsize=8)
    ax.xaxis.grid(True, color=GRID, lw=0.5, zorder=0)
    ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(axis="x", labelsize=7.3)
    ax.set_title(p["title"], loc="left", fontsize=8.2, color=TXT, pad=4)
    ax.legend(handles=[Patch(facecolor=C1, label=p["names"][0]), Patch(facecolor=C2, label=p["names"][1])],
              loc="upper left", bbox_to_anchor=(0, 0), ncol=1, frameon=False, fontsize=7.2,
              bbox_transform=mtransforms.offset_copy(ax.transAxes, fig=ax.figure, x=0, y=-15, units="points"),
              handlelength=1.1, handleheight=0.9, borderaxespad=0, labelspacing=0.3)


pp = panels()

# Page width: three panels in one row
fig, axs = plt.subplots(1, 3, figsize=(501.54 / 72, 138.45 / 72), gridspec_kw=dict(wspace=0.13))
for k, ax in zip("abc", axs):
    draw(ax, pp[k], y_labels=(k == "a"))
fig.subplots_adjust(left=0.1401, right=0.9856, top=0.7968, bottom=0.3104)
save(fig, "fig03_key_indicators")

print("Table written to", RES, "and figure to", FIG)
for r in rows:
    print(f"  {r['indicator']:<75} {r['current']:>12} {r['proposed']:>26} {r['change']:>12}")
