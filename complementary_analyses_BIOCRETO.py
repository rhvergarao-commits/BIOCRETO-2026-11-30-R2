# -*- coding: utf-8 -*-
"""Sensitivity to the definitions of the model.
Run after corelap_model_BIOCRETO.py:  python complementary_analyses_BIOCRETO.py
Writes results/complementary_*.csv and results/complementary_summary.json.

  A. Vehicle transfer point: centroid (base) versus nearest edge (shortest route between
     any cell of 1 and any cell of 2, and from the entrance to the nearest cell of 3), in the base scenario
     and in the 28 reconstructions.
  B. Adjacency rule with tolerance: two areas are adjacent if some pair of cells has its centers
     at a distance <= tolerance (2.5 r.u. = shared edge; 3.6 r.u. includes corner contact).
  C. Pedestrian penalty of area 7 (1, 1.5, 2, 3 and 5).
  D. Time intensity of the loader with activity 8 included (TM 1-2 = 1680 s in T-U and 240 s in T-A).
  E. Semantic mapping of the R scale (A 10, E 7.5, I 5, O 2, U 0, X -10) in the 60 combinations of
     alpha, intensity, matrix and adjacency rule.
  F. Placement scale in powers of 4 (A 64, E 16, I 4, O 1, U 0, X -1024) in the base geometry.
It does not change any result of the base scenario of the article.
"""
import itertools, json, math, os
import numpy as np, pandas as pd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra as sp_dijkstra
from scipy.spatial import cKDTree
import corelap_model_BIOCRETO as M

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")
P = M.P
CONF = ["P0", "C1a", "C2a", "C2b", "C3a"]
PAIRS = [(i, j) for i in M.AREAS for j in M.AREAS if i < j]
BASE = dict(alpha=0.5, R="PG10", intensity="F-DU", matrix="M0", k=1)


def graph(R, perm):
    u, v, w = [], [], []
    for c in range(R.n):
        if not perm[c]:
            continue
        for d in R.nb4[c]:
            if perm[d] and c < d:
                u.append(c); v.append(d); w.append(R.h)
        for d, o1, o2 in R.nb8[c]:
            if perm[d] and perm[o1] and perm[o2] and c < d:
                u.append(c); v.append(d); w.append(R.h * math.sqrt(2))
    return coo_matrix((w, (u, v)), shape=(R.n, R.n))


def nearest_edge(R, lab):
    acc = R.nearest_cell(P["geometry"]["entrance_rel"])
    p12 = np.isin(lab, [1, 2, 3, 7]); p12[acc] = True
    p3 = np.isin(lab, [3, 7]); p3[acc] = True
    d12 = sp_dijkstra(graph(R, p12), directed=False, indices=np.where(lab == 1)[0], min_only=True)
    d3 = sp_dijkstra(graph(R, p3), directed=False, indices=[acc], min_only=True)
    return float(d12[lab == 2].min()), float(d3[lab == 3].min())


def contacts_within(R, lab, tol):
    F = np.zeros((9, 9), dtype=int)
    for i, j in PAIRS:
        a, b = R.xy[lab == i], R.xy[lab == j]
        d, _ = cKDTree(b).query(a, k=1, distance_upper_bound=tol + 1e-9)
        F[i, j] = F[j, i] = int(np.isfinite(d).sum() > 0)
    return F


def ev(F, mat="M0", R="PG10", it="F-DU", alpha=0.5, k=1, R_scale=None, intensities=None):
    return M.evaluate(F, None, M.matrix(mat), R_scale or P["scales"]["R_LPI"][R], intensities or P["flows_per_order"][it], alpha, k)


def main():
    out = {}
    # ---------------- A. transfer point in the 28 reconstructions
    rows = []
    for hh, geo, pr, mt in itertools.product([2.5, 3.0, 2.0], ["G-base", "G-yard", "G-stockpile"], ["exp5", "lin4"], ["M0", "MR"]):
        if hh == 2.0 and geo != "G-base":
            continue
        R, obj, rr = M.run_configuration(hh, geo, pr, mt, 1)
        for k in CONF + ["C1b"]:
            v = rr[k]
            if v["lab"] is None or not v["feasible"]:
                continue
            f12, f3 = nearest_edge(R, v["lab"])
            e = v["spatial"]
            rows.append(dict(cell_side=hh, geometry=geo, PR=pr, construction_matrix=mt, configuration=k,
                             d12_centroid=e["d_loader_1_2"], d3_centroid=e["d_entrance_3"], d12_nearest=f12, d3_nearest=f3,
                             LDveh_DU_centroid=e["LD_veh_DU"], LDveh_DA_centroid=e["LD_veh_DA"],
                             LDveh_DU_nearest=3 * f3 + 14 * f12, LDveh_DA_nearest=3 * f3 + 2 * f12))
        if (hh, geo, pr, mt) == (2.5, "G-base", "exp5", "M0"):
            Rb, rrb = R, rr
    A = pd.DataFrame(rows)
    A.to_csv(os.path.join(RES, "complementary_transfer_point.csv"), index=False)
    key = ["cell_side", "geometry", "PR", "construction_matrix"]
    p0 = A[A.configuration == "P0"].set_index(key)
    resA = {}
    for c in ["C1a", "C2a", "C2b", "C3a"]:
        g = A[A.configuration == c].set_index(key)
        b = p0.loc[g.index]
        r = {}
        for col in ["LDveh_DU_centroid", "LDveh_DA_centroid", "LDveh_DU_nearest", "LDveh_DA_nearest"]:
            x = 100 * (g[col] / b[col] - 1)
            r[col] = dict(n=int(len(x)), median=round(float(x.median()), 1), min=round(float(x.min()), 1),
                          max=round(float(x.max()), 1), reduce=int((x < 0).sum()))
        resA[c] = r
    bA = A[(A.cell_side == 2.5) & (A.geometry == "G-base") & (A.PR == "exp5") & (A.construction_matrix == "M0")].set_index("configuration")
    resA["base"] = {c: {k: round(float(bA.loc[c, k]), 2) for k in bA.columns if k not in key} for c in bA.index}
    for c in bA.index:
        for col in ["LDveh_DU_centroid", "LDveh_DA_centroid", "LDveh_DU_nearest", "LDveh_DA_nearest"]:
            resA["base"][c]["change_" + col] = round(100 * (bA.loc[c, col] / bA.loc["P0", col] - 1), 1)
    out["A_transfer_point"] = resA
    # ---------------- B. adjacency tolerance (base scenario)
    rowsB = []
    for tol in [2.5, 3.6, 5.0, 7.5, 10.0]:
        for c in CONF:
            F = contacts_within(Rb, rrb[c]["lab"], tol)
            e = ev(F)
            rowsB.append(dict(tolerance_ru=tol, configuration=c, LPI_norm=round(e["LPI_norm"], 4), LPI_orig=round(e["LPI_orig"], 4),
                             A_satisfied=e["A_satisfied"], X_present=e["X_present"],
                             adjacent_pairs=int(sum(F[i, j] for i, j in PAIRS))))
    B = pd.DataFrame(rowsB); B.to_csv(os.path.join(RES, "complementary_adjacency_tolerance.csv"), index=False)
    out["B_adjacency_tolerance"] = {f"{t}": {r.configuration: [r.LPI_norm, r.A_satisfied, r.X_present] for r in B[B.tolerance_ru == t].itertuples()}
                                    for t in B.tolerance_ru.unique()}
    # ---------------- C. pedestrian penalty
    rowsC = []
    orig = P["routes"]["pedestrian_penalty_in_area7"]
    for pen in [1.0, 1.5, 2.0, 3.0, 5.0]:
        P["routes"]["pedestrian_penalty_in_area7"] = pen
        for c in CONF:
            e = M.spatial_metrics(M.routes(Rb, rrb[c]["lab"]))
            rowsC.append(dict(penalty=pen, configuration=c, LD_ped=round(e["LD_ped"], 2), L7_ped=round(e["L7_ped"], 2),
                             entries7=e["crossings_ped"], evac_crossing7=e["evac_routes_crossing_7"]))
    P["routes"]["pedestrian_penalty_in_area7"] = orig
    C = pd.DataFrame(rowsC); C.to_csv(os.path.join(RES, "complementary_pedestrian_penalty.csv"), index=False)
    out["C_pedestrian_penalty"] = {c: {"L7_min": float(C[C.configuration == c].L7_ped.min()), "L7_max": float(C[C.configuration == c].L7_ped.max()),
                                       "entries": sorted(set(C[C.configuration == c].entries7))} for c in CONF}
    # ---------------- D, E. intensity with activity 8 and semantic scale
    Rsem = {"A": 10, "E": 7.5, "I": 5, "O": 2, "U": 0, "X": -10}
    rowsD, rowsE = [], []
    for c in CONF:
        F = rrb[c]["F"]
        for name, base_it, v12 in (("TM-TU", "TM-TU", 1680), ("TM-TA", "TM-TA", 240)):
            it = dict(P["flows_per_order"][base_it]); it["1-2"] = v12
            rowsD.append(dict(configuration=c, intensity=name, LPI_norm_without_act8=round(ev(F, it=base_it)["LPI_norm"], 4),
                             LPI_norm_with_act8=round(ev(F, intensities=it)["LPI_norm"], 4)))
        for al, it, mt, k in itertools.product([0.25, 0.5, 0.75], ["F-DU", "F-DA", "TM-TU", "TM-TA", "F-DU-S"], ["M0", "MR"], [1, 2]):
            e = ev(F, mat=mt, it=it, alpha=al, k=k, R_scale=Rsem)
            rowsE.append(dict(configuration=c, alpha=al, intensity=it, matrix=mt, k=k, LPI_norm=e["LPI_norm"], LPI_orig=e["LPI_orig"]))
    D = pd.DataFrame(rowsD); D.to_csv(os.path.join(RES, "complementary_activity8_intensity.csv"), index=False)
    E_ = pd.DataFrame(rowsE); E_.to_csv(os.path.join(RES, "complementary_semantic_scale.csv"), index=False)
    out["D_activity8_intensity"] = {f"{r.configuration} {r.intensity}": [r.LPI_norm_without_act8, r.LPI_norm_with_act8] for r in D.itertuples()}
    piv = E_.pivot_table(index=["alpha", "intensity", "matrix", "k"], columns="configuration", values="LPI_norm")
    base_sem = piv.loc[(0.5, "F-DU", "M0", 1)]
    base_order = list(base_sem.sort_values(ascending=False).index)
    out["E_semantic_scale"] = dict(
        combinations=int(len(piv)),
        base_LPI_norm={c: round(float(base_sem[c]), 3) for c in CONF},
        base_LPI_orig={c: round(float(E_[(E_.configuration == c) & (E_.alpha == 0.5) & (E_.intensity == "F-DU") & (E_.matrix == "M0") & (E_.k == 1)].LPI_orig.iloc[0]), 3) for c in CONF},
        base_order=base_order,
        alternatives_above_P0=int(sum((piv[["C1a", "C2a", "C2b", "C3a"]].gt(piv["P0"], axis=0)).all(axis=1))),
        C2b_first=int((piv.idxmax(axis=1) == "C2b").sum()),
        P0_last=int((piv.idxmin(axis=1) == "P0").sum()))
    # ---------------- F. placement scale in powers of 4
    P["scales"]["PR_placement"]["pow4"] = {"A": 64, "E": 16, "I": 4, "O": 1, "U": 0, "X": -1024}
    R4, obj4, rr4 = M.run_configuration(2.5, "G-base", "pow4", "M0", 1)
    resF = {}
    for c in ["C1a", "C1b", "C2a", "C2b", "C3a"]:
        v = rr4[c]
        d = dict(feasible=bool(v.get("feasible", False)))
        if v["lab"] is not None:
            d["cells_differing_from_exp5"] = int((v["lab"] != rrb[c]["lab"]).sum()) if rrb[c]["lab"] is not None else None
            if v.get("feasible"):
                e = ev(v["F"])
                d.update(LPI_norm=round(e["LPI_norm"], 3), A=e["A_satisfied"], X=e["X_present"])
        resF[c] = d
    out["F_PR_powers_of_4"] = resF
    with open(os.path.join(RES, "complementary_summary.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
