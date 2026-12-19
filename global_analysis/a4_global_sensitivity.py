# -*- coding: utf-8 -*-
"""
A4. Global sensitivity and uncertainty of the evaluation (fixed layouts of the article).

Replaces the grid of 180 combinations with a continuous sampling of all the evaluation
parameters at once and estimates:
  (a) probability that each alternative exceeds P0 and rank probabilities (SMAA, rank
      acceptability indices; Lahdelma and Salminen, 2001);
  (b) first-order and total Sobol indices (estimators of Saltelli 2010 and Jansen 1999)
      by factor groups, for the improvement DeltaLPI* = LPI*(C2b) - LPI*(P0) and for the
      difference LPI*(C2b) - LPI*(C3);
  (c) agreement of the ranking in the original grid of 180 scenarios (Kendall's W).

Factors (groups) and assumed distributions (simulation assumptions, not plant data):
  G1 alpha         ~ U(0.10, 0.90)
  G2 R scale       : r_O, r_I, r_E, r_A = four ordered U(0,1) (O <= I <= E <= A), U = 0,
                     r_X ~ -U(0.2, 2) * r_A   (penalty between 0.2 and 2 times the weight of A).
                     Ifs* is invariant to scale, so relative weights are enough.
  G3 intensities   : T12 ~ U(2, 14) (between the D-A and D-U readings of the loader); the other five
                     pairs of Table 2 multiplied by a lognormal(0, 0.5) factor;
                     supply 1-7 and 2-7 ~ U(0, 2) each.
  G4 matrix        : p ~ U(0, 0.30); each non-X pair moves up or down one level (A..U) with probability p;
                     each X pair becomes U with probability p (perturbation of hypothesis M0).
  G5 adjacency     : k_min = 1 or 2 shared edges (equally likely).
Usage: python a4_global_sensitivity.py   (less than 1 min)
"""
import json

import numpy as np
import pandas as pd

import core as co
from core import mb

PAIRS = co.PAIRS
LEV = ["A", "E", "I", "O", "U", "X"]
CONF = ["P0", "C1a", "C2a", "C2b", "C3"]
GROUPS = {"alpha": 1, "R": 5, "T": 8, "M": 1 + 2 * 28, "adjacency": 1}
GROUP_NAME = {"alpha": "Alpha weighting", "R": "Qualitative R scale", "T": "Intensities T",
              "M": "Perturbation of matrix M0", "adjacency": "Adjacency rule"}
T_BASE = {(1, 2): 14, (2, 3): 1, (3, 7): 3, (2, 5): 1, (3, 5): 1, (3, 4): 2}


def shared_edges():
    R, obj, d = co.base_layouts()
    return {k: mb.shared_edges(R, lab) for k, lab in d.items()}


def adjacencies(F):
    """X[c][k] -> 0/1 vector over the 28 pairs, for k_min = 1 and 2."""
    return {c: {k: np.array([int(F[c][i, j] >= k) for i, j in PAIRS]) for k in (1, 2)} for c in CONF}


M0_LEV = np.array([LEV.index(mb.matrix("M0")[p]) for p in PAIRS])


def evaluate(U, X):
    """U: (N, d) matrix of uniforms in [0,1). Returns LPI* (N, 5) for the five configurations."""
    N = U.shape[0]
    c = 0
    alpha = 0.10 + 0.80 * U[:, c]; c += 1
    r = np.sort(U[:, c:c + 4], axis=1); c += 4             # r_O <= r_I <= r_E <= r_A
    rA = np.maximum(r[:, 3], 1e-9)
    rX = -(0.2 + 1.8 * U[:, c]) * rA                         # fifth column of group R
    c += 1
    weight = np.zeros((N, 6))
    weight[:, 0], weight[:, 1], weight[:, 2], weight[:, 3], weight[:, 4], weight[:, 5] = r[:, 3], r[:, 2], r[:, 1], r[:, 0], 0, rX
    # intensities
    T = np.zeros((N, 28))
    T[:, PAIRS.index((1, 2))] = 2 + 12 * U[:, c]; c += 1
    from scipy.stats import norm
    for p in [(2, 3), (3, 7), (2, 5), (3, 5), (3, 4)]:
        T[:, PAIRS.index(p)] = T_BASE[p] * np.exp(0.5 * norm.ppf(np.clip(U[:, c], 1e-12, 1 - 1e-12))); c += 1
    T[:, PAIRS.index((1, 7))] = 2 * U[:, c]; c += 1
    T[:, PAIRS.index((2, 7))] = 2 * U[:, c]; c += 1
    # perturbed matrix
    p = 0.30 * U[:, c]; c += 1
    jumps = U[:, c:c + 28] < p[:, None]; c += 28
    up = U[:, c:c + 28] < 0.5; c += 28
    lev = np.tile(M0_LEV, (N, 1))
    isX = lev == 5
    move = np.where(up, -1, 1)
    new_lev = np.clip(lev + move, 0, 4)
    lev = np.where(jumps & ~isX, new_lev, lev)
    lev = np.where(jumps & isX, 4, lev)
    Rw = np.take_along_axis(weight, lev, axis=1)                # (N, 28)
    k = np.where(U[:, c] < 0.5, 1, 2); c += 1
    Smax = np.where(Rw > 0, Rw, 0).sum(1)
    Smin = np.where(Rw < 0, Rw, 0).sum(1)
    out = np.zeros((N, len(CONF)))
    for j, conf in enumerate(CONF):
        Xc = np.where(k[:, None] == 1, X[conf][1][None, :], X[conf][2][None, :])
        Ifo = (T * Xc).sum(1) / T.sum(1)
        S = (Rw * Xc).sum(1)
        Ifs = np.where(Smax - Smin > 0, (S - Smin) / np.maximum(Smax - Smin, 1e-12), 0.5)
        out[:, j] = alpha * Ifo + (1 - alpha) * Ifs
    return out


def group_columns():
    cols, c = {}, 0
    for g, n in GROUPS.items():
        cols[g] = list(range(c, c + n))
        c += n
    return cols, c


def sobol(X, N=2 ** 15, seed=co.GLOBAL_SEED):
    cols, d = group_columns()
    rng = np.random.default_rng(seed)
    A = rng.random((N, d))
    B = rng.random((N, d))
    yA, yB = evaluate(A, X), evaluate(B, X)
    outputs = {"DeltaLPI_C2b_P0": lambda y: y[:, 3] - y[:, 0],
               "DeltaLPI_C3_P0": lambda y: y[:, 4] - y[:, 0],
               "DeltaLPI_C2b_C3": lambda y: y[:, 3] - y[:, 4]}
    rows = []
    fA = {k: f(yA) for k, f in outputs.items()}
    fB = {k: f(yB) for k, f in outputs.items()}
    for g, cg in cols.items():
        AB = A.copy()
        AB[:, cg] = B[:, cg]
        yAB = evaluate(AB, X)
        for k, f in outputs.items():
            a, b, ab = fA[k], fB[k], f(yAB)
            V = np.var(np.r_[a, b])
            S1 = np.mean(b * (ab - a)) / V                       # Saltelli et al. (2010)
            ST = 0.5 * np.mean((a - ab) ** 2) / V                # Jansen (1999)
            rows.append(dict(output=k, group=g, name=GROUP_NAME[g], S1=S1, ST=ST))
    # bootstrap intervals (2.5-97.5 percentile) of the indices
    df = pd.DataFrame(rows)
    return df, yA


def bootstrap_sobol(X, N=2 ** 15, B=200, seed=co.GLOBAL_SEED):
    cols, d = group_columns()
    rng = np.random.default_rng(seed)
    A = rng.random((N, d)); Bm = rng.random((N, d))
    yA, yB = evaluate(A, X), evaluate(Bm, X)
    f = lambda y: y[:, 3] - y[:, 0]
    res = []
    yABs = {}
    for g, cg in cols.items():
        AB = A.copy(); AB[:, cg] = Bm[:, cg]
        yABs[g] = f(evaluate(AB, X))
    a, b = f(yA), f(yB)
    for _ in range(B):
        i = rng.integers(0, N, N)
        V = np.var(np.r_[a[i], b[i]])
        for g in cols:
            ab = yABs[g][i]
            res.append(dict(group=g, S1=np.mean(b[i] * (ab - a[i])) / V, ST=0.5 * np.mean((a[i] - ab) ** 2) / V))
    r = pd.DataFrame(res).groupby("group").quantile([0.025, 0.975]).unstack()
    r.columns = [f"{a}_{'p2.5' if b == 0.025 else 'p97.5'}" for a, b in r.columns]
    return r


def kendall_W(ranks):
    """Kendall's W for an (m judges/scenarios x n objects) matrix of ranks (no ties)."""
    m, n = ranks.shape
    Rj = ranks.sum(0)
    S = ((Rj - Rj.mean()) ** 2).sum()
    return 12 * S / (m ** 2 * (n ** 3 - n))


def main():
    F = shared_edges()
    X = adjacencies(F)
    df_s, y = sobol(X)
    ci = bootstrap_sobol(X)
    df_s.to_csv(co.OUT + "/a4_sobol.csv", index=False)
    ci.to_csv(co.OUT + "/a4_sobol_CI_C2b_P0.csv")
    # SMAA: rank acceptability over sample A (N = 32768)
    rank_A = (-y).argsort(1).argsort(1) + 1                     # 1 = highest LPI*
    acceptability = pd.DataFrame({c: [(rank_A[:, j] == r).mean() for r in range(1, 6)] for j, c in enumerate(CONF)},
                                 index=[f"rank_{r}" for r in range(1, 6)]).T
    acceptability["P_above_P0"] = [np.nan] + [(y[:, j] > y[:, 0]).mean() for j in range(1, 5)]
    acceptability["LPI_p05"] = np.percentile(y, 5, axis=0)
    acceptability["LPI_median"] = np.percentile(y, 50, axis=0)
    acceptability["LPI_p95"] = np.percentile(y, 95, axis=0)
    d = y[:, 1:] - y[:, [0]]
    acceptability["Delta_p05"] = [np.nan] + list(np.percentile(d, 5, axis=0))
    acceptability["Delta_median"] = [np.nan] + list(np.percentile(d, 50, axis=0))
    acceptability["Delta_min"] = [np.nan] + list(d.min(0))
    acceptability.to_csv(co.OUT + "/a4_rank_acceptability.csv")
    np.save(co.OUT + "/a4_LPI_sample.npy", y.astype(np.float32))
    # Kendall's W in the grid of 180 scenarios of the article (LPI*)
    e = pd.read_csv(co.HERE + "/../results/evaluation_sensitivity.csv")
    e = e[e.configuration.isin(["P0", "C1a", "C2a", "C2b", "C3a"])]
    k = ["alpha", "R", "intensity", "matrix", "adjacency_min_edges"]
    piv = e.pivot_table(index=k, columns="configuration", values="LPI_norm")[["P0", "C1a", "C2a", "C2b", "C3a"]]
    rk = piv.rank(axis=1, ascending=False, method="average").values
    W = kendall_W(rk)
    # continuous sample: W over 32768 scenarios
    W_mc = kendall_W(rank_A.astype(float))
    res = dict(N_sample=int(len(y)), Kendall_W_grid_180=W, Kendall_W_continuous_sample=W_mc,
               modal_order=list(pd.Series([tuple(np.array(CONF)[np.argsort(r)]) for r in rank_A]).value_counts().head(3).index.map(" > ".join)),
               frac_base_order=float(np.mean([tuple(np.array(CONF)[np.argsort(r)]) == ("C2b", "C2a", "C1a", "C3", "P0") for r in rank_A])))
    with open(co.OUT + "/a4_summary.json", "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1, ensure_ascii=False)
    print(acceptability.round(3).to_string())
    print(df_s.round(3).to_string())
    print(ci.round(3).to_string())
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
