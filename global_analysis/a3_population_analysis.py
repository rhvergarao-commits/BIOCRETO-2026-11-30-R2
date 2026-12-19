# -*- coding: utf-8 -*-
"""
A3. Analysis of the reference population: percentiles, effect size, value of the
CORELAP rules, best solution found, concordance with independent metrics and
Pareto front.

Input:  results/a2_population.csv (from a2_reference_population.py).
Usage:  python a3_population_analysis.py
"""
import json

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

import core as co

rng = np.random.default_rng(co.GLOBAL_SEED + 7)
METRICS = {  # name: (column, sense +1 = higher is better, -1 = lower is better)
    "LPI*": ("LPI_norm", +1), "Ifo": ("Ifo", +1), "Ifs*": ("Ifs_norm", +1),
    "LDveh centroid route": ("LD_veh_DU", -1), "LDveh facing edge": ("LDF_DU", -1),
    "LDped": ("LD_ped", -1), "TD centroids": ("TD", -1), "Dist. 8-entrance": ("d_8_entrance", -1),
}


def load():
    df = pd.read_csv(co.OUT + "/a2_population.csv")
    df["feasible"] = df["feasible"].fillna(False).astype(bool)
    return df


def alternatives():
    R, obj, d = co.base_layouts()
    rows = []
    for k, lab in d.items():
        i = co.indicators(R, lab, obj)
        i = {kk: vv for kk, vv in i.items() if not kk.startswith("_")}
        i["configuration"] = k
        rows.append(i)
    return pd.DataFrame(rows).set_index("configuration")


def cliff(a, b):
    """Cliff's delta P(a>b) - P(a<b) (descriptive, computational populations)."""
    a, b = np.asarray(a), np.asarray(b)
    if len(a) * len(b) > 4e7:
        a = rng.choice(a, 4000, replace=False) if len(a) > 4000 else a
        b = rng.choice(b, 4000, replace=False) if len(b) > 4000 else b
    gt = (a[:, None] > b[None, :]).mean()
    lt = (a[:, None] < b[None, :]).mean()
    return gt - lt


def boot_ci(f, a, b, B=1000):
    v = [f(rng.choice(a, len(a)), rng.choice(b, len(b))) for _ in range(B)]
    return np.percentile(v, [2.5, 97.5])


def pareto(F):
    """F: (n, m) with all objectives to be MINIMIZED. Returns the mask of non-dominated rows."""
    n = len(F)
    nd = np.ones(n, dtype=bool)
    for i in range(n):
        if not nd[i]:
            continue
        dom = np.all(F <= F[i], axis=1) & np.any(F < F[i], axis=1)
        if dom.any():
            nd[i] = False
    return nd


def main():
    df = load()
    alt = alternatives()
    res = {}
    # ---------- size of each population ----------
    sizes = []
    for fam, g in df.groupby("family"):
        gf = g[g.feasible]
        sizes.append(dict(family=fam, generated=len(g), n_built=int(g.built.sum()),
                          n_feasible=len(gf), distinct_feasible=gf.fingerprint.nunique(),
                          X0=int((gf.drop_duplicates("fingerprint").X_present == 0).sum()),
                          A3=int((gf.drop_duplicates("fingerprint").A_satisfied == 3).sum())))
    sizes = pd.DataFrame(sizes)
    sizes.to_csv(co.OUT + "/a3_population_sizes.csv", index=False)
    # ---------- percentiles ----------
    rows = []
    ref_fam = {"P0": ["RAND_RES", "ENUM_RES", "RAND_ANC", "ENUM_ANC", "SAMP_BLK"],
               "C1a": ["SAMP_BLK", "RAND_RES"], "C2a": ["ENUM_RES", "RAND_RES"],
               "C2b": ["ENUM_RES", "RAND_RES"], "C3": ["ENUM_ANC", "RAND_ANC"]}
    for conf, fams in ref_fam.items():
        for fam in fams:
            g = df[(df.family == fam) & df.feasible].drop_duplicates("fingerprint")
            for label, (col, sense) in METRICS.items():
                x = alt.loc[conf, col]
                v = g[col].dropna().values
                if len(v) < 2:
                    continue
                tie = np.isclose(v, x)
                worse = ((sense * v < sense * x) & ~tie).mean()          # fraction of the population worse than conf
                equal = tie.mean()
                rows.append(dict(configuration=conf, population=fam, n=len(v), metric=label, value=x,
                                 pop_mean=v.mean(), pop_p50=np.median(v), pop_min=v.min(), pop_max=v.max(),
                                 percentile=100 * (worse + 0.5 * equal),
                                 z=sense * (x - v.mean()) / v.std(ddof=1)))
    pct = pd.DataFrame(rows)
    pct.to_csv(co.OUT + "/a3_percentiles.csv", index=False)
    # ---------- value of the rules: CORELAP PR versus random placement ----------
    effects = []
    for fam_pr, fam_rnd in (("ENUM_RES", "RAND_RES"), ("ENUM_ANC", "RAND_ANC")):
        a = df[(df.family == fam_pr) & df.feasible]
        b = df[(df.family == fam_rnd) & df.feasible]
        for label, (col, sense) in METRICS.items():
            va, vb = sense * a[col].dropna().values, sense * b[col].dropna().values
            if len(va) < 2 or len(vb) < 2:
                continue
            d = cliff(va, vb)
            ci = boot_ci(cliff, va, vb, B=300)
            effects.append(dict(comparison=f"{fam_pr} vs {fam_rnd}", metric=label, mean_PR=sense * va.mean(),
                                mean_random=sense * vb.mean(), Cliff_delta=d, CI95_low=ci[0], CI95_high=ci[1]))
    effects = pd.DataFrame(effects)
    effects.to_csv(co.OUT + "/a3_rule_effect.csv", index=False)
    # ---------- CORELAP selection order within the 5040 orders ----------
    enum_rows = df[(df.family == "ENUM_RES")]
    enum_feas = enum_rows[enum_rows.feasible]
    order_res = dict(orders=len(enum_rows), feasible_orders=len(enum_feas), distinct_layouts=enum_feas.fingerprint.nunique(),
                     LPI_max=enum_feas.LPI_norm.max(), LPI_median=enum_feas.LPI_norm.median(),
                     orders_reaching_max=int(np.isclose(enum_feas.LPI_norm, enum_feas.LPI_norm.max()).sum()),
                     order_C2a="2-3-1-4-5-8-6", order_C2b="3-2-1-4-5-8-6",
                     C2b_is_max=bool(np.isclose(alt.loc["C2b", "LPI_norm"], enum_feas.LPI_norm.max())),
                     rank_C2b=int((enum_feas.drop_duplicates("fingerprint").LPI_norm > alt.loc["C2b", "LPI_norm"] + 1e-9).sum()) + 1,
                     layouts_X0_A3=int(((enum_feas.X_present == 0) & (enum_feas.A_satisfied == 3)).groupby(enum_feas.fingerprint).first().sum()))
    top = enum_feas.drop_duplicates("fingerprint").sort_values("LPI_norm", ascending=False).head(10)
    top[["order", "LPI_norm", "Ifo", "Ifs_norm", "A_satisfied", "X_present", "LD_veh_DU", "LDF_DU",
         "LD_ped", "L7_ped", "d_8_entrance", "fingerprint"]].to_csv(co.OUT + "/a3_enumeration_top10.csv", index=False)
    anc_rows = df[(df.family == "ENUM_ANC") & df.feasible]
    order_res["ANC_feasible_orders"] = len(anc_rows)
    order_res["ANC_distinct"] = anc_rows.fingerprint.nunique()
    order_res["ANC_LPI_max"] = anc_rows.LPI_norm.max()
    order_res["C3_is_max_ANC"] = bool(np.isclose(alt.loc["C3", "LPI_norm"], anc_rows.LPI_norm.max()))
    res["enumeration"] = order_res
    # ---------- concordance of LPI* with independent metrics (feasible null population) ----------
    conc = []
    for fam in ("RAND_RES", "ENUM_RES", "SAMP_BLK"):
        g = df[(df.family == fam) & df.feasible].drop_duplicates("fingerprint")
        for label in ("LDveh centroid route", "LDveh facing edge", "LDped", "TD centroids", "Dist. 8-entrance"):
            col = METRICS[label][0]
            r, _ = spearmanr(g.LPI_norm, g[col], nan_policy="omit")
            conc.append(dict(population=fam, n=len(g), metric=label, Spearman_rho_with_LPI=r))
    conc = pd.DataFrame(conc)
    conc.to_csv(co.OUT + "/a3_concordance.csv", index=False)
    # ---------- Pareto front ----------
    # Union of all distinct feasible layouts (same checks H1-H9).
    U = df[df.feasible].drop_duplicates("fingerprint").copy()
    objective_sets = {"main": ["LPI_norm", "LD_veh_DU", "LD_ped", "d_8_entrance"],
                      "nearest_edge": ["LPI_norm", "LDF_DU", "LD_ped", "d_8_entrance"],
                      "LPI_LDveh": ["LPI_norm", "LD_veh_DU"]}
    res["pareto"] = {"n_union": len(U)}
    for label, obj in objective_sets.items():
        sign = np.array([-1] + [1] * (len(obj) - 1))
        P = U[obj].values * sign
        nd = pareto(P)
        U["pareto_" + label] = nd
        dom = {}
        for k in ["P0", "C1a", "C2a", "C2b", "C3"]:
            row = alt.loc[k, obj].values * sign
            dom[k] = int((np.all(P <= row, axis=1) & np.any(P < row, axis=1)).sum())
        res["pareto"][label] = dict(objectives=obj, n_front=int(nd.sum()), dominated_by=dom)
    # layouts that dominate C2b in the main set
    obj = objective_sets["main"]
    sign = np.array([-1, 1, 1, 1])
    P = U[obj].values * sign
    row = alt.loc["C2b", obj].values * sign
    dom = U[np.all(P <= row, axis=1) & np.any(P < row, axis=1)].sort_values("LPI_norm", ascending=False)
    dom.to_csv(co.OUT + "/a3_dominating_C2b.csv", index=False)
    res["pareto"]["C2e"] = dict(order=dom.iloc[0].order, family=dom.iloc[0].family, fingerprint=dom.iloc[0].fingerprint,
                                **{c: float(dom.iloc[0][c]) for c in ["LPI_norm", "Ifo", "Ifs_norm", "A_satisfied",
                                   "X_present", "LD_veh_DU", "LDF_DU", "LD_ped", "L7_ped",
                                   "evac_routes_crossing_7", "d_8_entrance"]})
    U.to_csv(co.OUT + "/a3_feasible_union.csv", index=False)
    res["size"] = sizes.to_dict("records")
    alt.drop(columns=["adjacencies"]).to_csv(co.OUT + "/a3_alternatives_metrics.csv")
    with open(co.OUT + "/a3_summary.json", "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1, ensure_ascii=False, default=float)
    pd.set_option("display.width", 220)
    print(sizes.to_string())
    print(pct[pct.metric.isin(["LPI*", "LDveh facing edge", "LDped", "Dist. 8-entrance"])].round(3).to_string())
    print(effects.round(3).to_string())
    print(conc.round(3).to_string())
    print(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    main()
