# -*- coding: utf-8 -*-
"""
A5. Robustness of the best selection sequences found by enumeration.

The sequences of C2a, C2b and C2e (the one with the highest LPI* among those that dominate C2b in the Pareto analysis, a3) are applied
unchanged to the 28 sensitivity reconstructions of the article (cell side, area shares,
PR weights and construction matrix) and compared with the P0 of the same scenario, with the same
base evaluation of the article (M0, PG10, F-DU, alpha 0.5, adjacency >= 1 edge).
Usage: python a5_best_order_reconstructions.py 4-2-5-3-6-8-1   (selection order of C2e)
"""
import itertools
import multiprocessing as mp
import sys

import pandas as pd

import core as co
from core import mb


def scenarios():
    for hh, geo, pr, mt in itertools.product([2.5, 3.0, 2.0], ["G-base", "G-yard", "G-stockpile"],
                                             ["exp5", "lin4"], ["M0", "MR"]):
        if hh == 2.0 and geo != "G-base":
            continue
        yield hh, geo, pr, mt


def task(arg):
    (hh, geo, pr, mt), orders = arg
    R, obj, lab0 = co.base(hh, geo)
    M = mb.matrix(mt)
    rows = []
    labs = {"P0": lab0}
    for name, o in orders.items():
        labs[name] = co.build(R, obj, M, o, pr_scale=pr)
    for name, lab in labs.items():
        f = dict(cell_side=hh, geometry=geo, PR=pr, construction_matrix=mt, configuration=name)
        if lab is None:
            f["feasible"] = False
        else:
            i = co.indicators(R, lab, obj)
            f.update({k: i[k] for k in ("feasible", "LPI_norm", "A_satisfied", "X_present", "LD_veh_DU",
                                         "LDF_DU", "LD_ped", "L7_ped", "d_8_entrance")})
        rows.append(f)
    return rows


def main(order_star):
    orders = {"C2a": [2, 3, 1, 4, 5, 8, 6], "C2b": [3, 2, 1, 4, 5, 8, 6],
              "C2e": [int(x) for x in order_star.split("-")]}
    with mp.Pool(4) as pool:
        rows = sum(pool.map(task, [(e, orders) for e in scenarios()]), [])
    df = pd.DataFrame(rows)
    df.to_csv(co.OUT + "/a5_reconstructions.csv", index=False)
    k = ["cell_side", "geometry", "PR", "construction_matrix"]
    p0 = df[df.configuration == "P0"].set_index(k)
    res = []
    for c in orders:
        g = df[df.configuration == c].set_index(k)
        gf = g[g.feasible == True]
        b = p0.loc[gf.index]
        res.append(dict(configuration=c, n_feasible=len(gf), dLPI_min=(gf.LPI_norm - b.LPI_norm).min(),
                        dLPI_median=(gf.LPI_norm - b.LPI_norm).median(),
                        frac_LPI_above_P0=((gf.LPI_norm - b.LPI_norm) > 0).mean(),
                        LPI_median=gf.LPI_norm.median(),
                        X0=int((gf.X_present == 0).sum()), A3=int((gf.A_satisfied == 3).sum()),
                        median_dLDF_pct=(100 * (gf.LDF_DU - b.LDF_DU) / b.LDF_DU).median(),
                        frac_LDF_below=((gf.LDF_DU - b.LDF_DU) < 0).mean(),
                        median_dLDveh_pct=(100 * (gf.LD_veh_DU - b.LD_veh_DU) / b.LD_veh_DU).median(),
                        L7_zero=int((gf.L7_ped == 0).sum())))
    # paired comparison of C2e with C2b in each reconstruction
    a = df[df.configuration == "C2e"].set_index(k)
    bb = df[df.configuration == "C2b"].set_index(k)
    common = a.index[(a.feasible == True) & (bb.loc[a.index].feasible == True)]
    d = a.loc[common].LPI_norm - bb.loc[common].LPI_norm
    dl = 100 * (a.loc[common].LD_veh_DU - bb.loc[common].LD_veh_DU) / bb.loc[common].LD_veh_DU
    dp = 100 * (a.loc[common].LD_ped - bb.loc[common].LD_ped) / bb.loc[common].LD_ped
    res.append(dict(configuration="C2e - C2b (paired)", n_feasible=len(common), dLPI_min=d.min(),
                    dLPI_median=d.median(), frac_LPI_above_P0=(d > 0).mean(),
                    median_dLDveh_pct=dl.median(), frac_LDF_below=(dl < 0).mean(),
                    median_dLDF_pct=dp.median()))
    # note: in the paired row, frac_LPI_above_P0 = fraction with LPI*(C2e) > LPI*(C2b);
    # frac_LDF_below = fraction with LDveh(C2e) < LDveh(C2b); median_dLDF_pct = median change of LDped
    r = pd.DataFrame(res)
    r.to_csv(co.OUT + "/a5_summary.csv", index=False)
    print(r.round(3).to_string())


if __name__ == "__main__":
    main(sys.argv[1])
