# -*- coding: utf-8 -*-
"""
Common core of the reference-population and global sensitivity analyses (BIOCRETO S.A.C.).

Reuses the model WITHOUT CHANGES (corelap_model_BIOCRETO.py, in the parent folder) and adds:
  - build(): CORELAP with an imposed selection order and placement by PR or at random.
    With the CORELAP order and rule it reproduces C2a, C2b and C3 exactly (see verify()).
  - indicators(): all the indicators of the article plus two complementary metrics
    based on distances between centroids (independent of the adjacency rule).
Units: r.u. (relative units). Nothing is converted to meters.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import corelap_model_BIOCRETO as mb  # noqa: E402

OUT = os.path.join(HERE, "results")
os.makedirs(OUT, exist_ok=True)

AREAS = mb.AREAS
PAIRS = [(i, j) for i in AREAS for j in AREAS if i < j]
P = mb.P
GLOBAL_SEED = 20261117          # fixed seed of all samplings


def corelap_order(M, obj, tie_break, anchors=(), residual=True):
    """CORELAP selection order (same rule as the model)."""
    T = mb.tcr(M, P["scales"]["CR_TCR_Lee_Moore"])
    key = lambda a: (T[a], obj[a] if tie_break == "area" else 0, -a)
    chosen = list(sorted(anchors))
    pending = [a for a in AREAS if a not in chosen and not (residual and a == 7)]
    order = []
    while pending:
        if not chosen:
            s = max(pending, key=key)
        else:
            s = None
            for level in mb.LEVELS:
                for p in chosen:
                    cand = [a for a in pending if M[(p, a)] == level]
                    if cand:
                        s = max(cand, key=key)
                        break
                if s is not None:
                    break
        order.append(s)
        chosen.append(s)
        pending.remove(s)
    return order


def build(R, obj, M, order, pr_scale="exp5", anchors=(), mode7="residual", baseline=None,
          placement="PR", rng=None):
    """Block-by-block construction with the placement procedure of the model.

    order     : sequence of areas to place (without anchors; without area 7 if mode7='residual').
    placement : 'PR'     -> the valid placement with the highest rating is chosen (CORELAP rule);
                 'random' -> a valid placement is chosen at random (reference population).
    Returns the label vector, or None if some area has no valid placement.
    """
    acc = R.nearest_cell(P["geometry"]["entrance_rel"])
    residual = mode7 == "residual"
    weights = P["scales"]["PR_placement"][pr_scale]
    lab = np.zeros(R.n, dtype=int)
    placed = []
    for a in sorted(anchors):
        lab[baseline == a] = a
        placed.append(a)
    for nxt in order:
        n = obj[nxt]
        free = lab == 0
        growable = free.copy()
        if residual:
            growable[acc] = False
        if not placed:
            if placement == "PR":
                seeds = [R.nearest_cell(R.xy.mean(axis=0))]
            else:
                seeds = list(np.where(growable)[0])
        else:
            s = set()
            for c in np.where(lab > 0)[0]:
                for d in R.nb4[c]:
                    if growable[d]:
                        s.add(d)
            seeds = sorted(s)
        if placement == "random":
            seeds = list(rng.permutation(seeds))
        neighbors = placed + ([7] if residual else [])
        best, best_k = None, None
        for s in seeds:
            s = int(s)
            reg = mb.grow(R, [s], n, growable)
            if reg is None:
                continue
            rest = free.copy()
            rest[reg] = False
            if not mb.single_component(R, rest):
                continue
            lab2 = lab.copy()
            lab2[reg] = nxt
            if residual:
                lab2[lab2 == 0] = 7
            F = mb.shared_edges(R, lab2)
            if residual and any(F[a_, b_] < 1 for a_, b_ in mb.REQUIRED_CONTIGUITY
                                if nxt in (a_, b_) and (b_ if nxt == a_ else a_) in placed):
                continue
            if residual and any(F[x, 7] < 1 for x in mb.VEHICLE_SERVICE if x in placed + [nxt]):
                continue
            if placement == "random":
                best = reg
                break
            prb = sum(weights[M[(nxt, b)]] for b in neighbors if F[nxt, b] > 0)
            prf = sum(weights[M[(nxt, b)]] * F[nxt, b] for b in neighbors)
            k = (prb, prf, -mb.perimeter(R, set(reg)), -s)
            if best_k is None or k > best_k:
                best_k, best = k, reg
        if best is None:
            return None
        lab[best] = nxt
        placed.append(nxt)
    if residual:
        lab[lab == 0] = 7
    return lab


def vector_T(name="F-DU", extra=None):
    T = {p: 0.0 for p in PAIRS}
    src = dict(P["flows_per_order"][name])
    if extra:
        src.update(extra)
    for k, v in src.items():
        i, j = sorted(map(int, k.split("-")))
        T[(i, j)] += v
    return T


def centroids(R, lab):
    return {a: R.xy[lab == a].mean(axis=0) for a in AREAS}


def indicators(R, lab, obj, M=None, R_scale=None, intensities="F-DU", alpha=0.5, k_min=1, with_routes=True):
    """Indicators of the article + complementary metrics based on distances between centroids.

    RD  = sum_{i<j} R_ij d_ij   (relationship-distance score; lower is better; X pairs subtract)
    TD  = sum_{i<j} T_ij d_ij   (load-distance between centroids; lower is better)
    d_ij = Euclidean distance between area centroids, in r.u.
    """
    M = M or mb.matrix("M0")
    R_scale = R_scale or P["scales"]["R_LPI"]["PG10"]
    out = {}
    if with_routes:
        rt = mb.routes(R, lab)
        chk, F = mb.constraints(R, lab, obj, rt, k_min)
        out.update(chk)
        out.update({k: v for k, v in mb.spatial_metrics(rt).items()})
    else:
        rt, F = None, mb.shared_edges(R, lab)
    e = mb.evaluate(F, rt, M, R_scale, P["flows_per_order"][intensities], alpha, k_min)
    for k in ("Ifo", "Ifs_orig", "Ifs_norm", "LPI_orig", "LPI_norm", "A_satisfied", "X_present"):
        out[k] = e[k]
    cen = centroids(R, lab)
    T = vector_T(intensities)
    d = {p: float(np.hypot(*(cen[p[0]] - cen[p[1]]))) for p in PAIRS}
    out["RD"] = sum(R_scale[M[p]] * d[p] for p in PAIRS)
    out["TD"] = sum(T[p] * d[p] for p in PAIRS)
    # "facing-edge" distances: minimum Euclidean distance between cells (independent of the centroid)
    def dmin(a, b):
        A, B = R.xy[lab == a], R.xy[lab == b]
        return float(np.sqrt(((A[:, None, :] - B[None, :, :]) ** 2).sum(-1)).min())
    acc = R.xy[R.nearest_cell(P["geometry"]["entrance_rel"])]
    d13 = float(np.hypot(*(R.xy[lab == 3] - acc).T).min())
    out["dF_1_2"] = dmin(1, 2)
    out["dF_entrance_3"] = d13
    out["LDF_DU"] = 3 * d13 + 14 * out["dF_1_2"]      # facing-edge vehicle load-distance (Euclidean)
    out["shared_edges_5_7"] = int(F[5, 7])
    out["shared_edges_7_8"] = int(F[7, 8])
    out["adjacencies"] = "".join(str(int(F[p[0], p[1]] >= k_min)) for p in PAIRS)
    out["_F"] = F
    return out


_CACHE = {}


def base(h=2.5, geo="G-base"):
    """Grid, targets and baseline (cached per process)."""
    k = (h, geo)
    if k not in _CACHE:
        R = mb.Grid(h)
        shares = P["geometry"]["area_shares"][geo]
        obj = R.targets(shares)
        lab0, _ = mb.reconstruct_baseline(R, shares)
        _CACHE[k] = (R, obj, lab0)
    return _CACHE[k]


def base_layouts():
    """P0 and the alternatives of the article, regenerated with build() (checked against the model)."""
    R, obj, lab0 = base()
    M = mb.matrix("M0")
    d = {"P0": lab0}
    d["C1a"] = build(R, obj, M, corelap_order(M, obj, "id", residual=False), mode7="block")
    d["C2a"] = build(R, obj, M, corelap_order(M, obj, "id"))
    d["C2b"] = build(R, obj, M, corelap_order(M, obj, "area"))
    d["C3"] = build(R, obj, M, corelap_order(M, obj, "id", anchors=(1, 2, 3)), anchors=(1, 2, 3), baseline=lab0)
    return R, obj, d


def verify():
    """build() with the CORELAP order must match the model cell by cell."""
    R, obj, res = mb.run_configuration(2.5, "G-base", "exp5", "M0", 1)
    _, _, d = base_layouts()
    ok = {}
    for k, ref in (("P0", "P0"), ("C1a", "C1a"), ("C2a", "C2a"), ("C2b", "C2b"), ("C3", "C3a")):
        ok[k] = bool((d[k] == res[ref]["lab"]).all())
    return ok


if __name__ == "__main__":
    print(verify())
