# -*- coding: utf-8 -*-
"""
CORELAP model + conditional LPI for BIOCRETO S.A.C.

Run:      python corelap_model_BIOCRETO.py
Inputs:   parameters_BIOCRETO.json (same folder)
Outputs:  results/ (CSV, JSON, construction logs and checks)

All coordinates and distances are in relative units (r.u.) of the normalized
outline (maximum width = 100 r.u.). They are not meters.
"""
import heapq
import json
import math
import os
import sys
import itertools
import time

import numpy as np
from matplotlib.path import Path
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "results")
os.makedirs(OUT, exist_ok=True)

with open(os.path.join(HERE, "parameters_BIOCRETO.json"), encoding="utf-8") as fh:
    P = json.load(fh)

AREAS = list(range(1, 9))
AREA_NAME = {int(k): v for k, v in P["areas"].items() if not k.startswith("_")}

# ----------------------------------------------------------------------------
# 1. FPC: 40 transcribed records (original worksheet, B20:M59; Excel row = N + 19)
# ----------------------------------------------------------------------------
# (N, description, quantity, recorded distance [m] or None if not recorded,
#  recorded time [s], classification)
FPC = [
    (1, "Receipt of raw materials", 1, 12, 30, "O"),
    (2, "Inspection of raw materials", 1, 2, 60, "I"),
    (3, "Unloading of raw materials", 1, 23, 60, "O"),
    (4, "Storage of materials", 1, 2, 60, "S"),
    (5, "Instruction to the mixer operator to load", 1, 0, 5, "O"),
    (6, "Parking of the mixer in the loading area", 1, 25, 15, "T"),
    (7, "Instruction to the front-end loader operator to start", 1, 0, 5, "O"),
    (8, "Loading of aggregates with the loader bucket", 7, 18, 120, "O"),
    (9, "Travel of the loader to the loading area", 7, 18, 120, "T"),
    (10, "Emptying of the bucket into the hopper", 7, 0, 240, "O"),
    (11, "Start of the mixer drum rotation", 1, 5, 3, "O"),
    (12, "Discharge of water and admixture into the mixer drum", 1, 8, 150, "O"),
    (13, "Transfer of aggregates to the mixer drum", 1, 5, 300, "T"),
    (14, "Weight check of the raw materials", 1, 8, 60, "I"),
    (15, "Opening of the silo gate", 1, 0, 3, "O"),
    (16, "Discharge of the cement", 1, 0, 100, "O"),
    (17, "Closing of the silo gate", 1, 0, 3, "O"),
    (18, "Adjustment of the mix with water", 1, 0, 60, "O"),
    (19, "Walk of the plant assistant to the office", 1, 16, 20, "T"),
    (20, "Handover of the delivery note", 1, 0, 2, "O"),
    (21, "Return to production", 1, 14, 20, "T"),
    (22, "Handover of the delivery note to the mixer operator", 1, 0, 2, "O"),
    (23, "Walk of the quality staff with their tools", 1, 21, 30, "T"),
    (24, "Pouring of concrete into a wheelbarrow", 1, 1, 5, "O"),
    (25, "Consistency check, slump test", 1, 1, 60, "I"),
    (26, "Return of the quality staff to the laboratory", 1, 21, 30, "T"),
    (27, "Placement of the security seal on the mixer", 1, 2, 10, "O"),
    (28, "Signals to the operator to start the trip", 1, 0, 5, "O"),
    (29, "Trip to the construction site", 1, None, 1200, "T"),
    (30, "Parking at the pouring location", 1, 10, 60, "T"),
    (31, "Receipt of the load by the site supervisor", 1, 2, 20, "O"),
    (32, "Removal of the security seal", 1, 1, 5, "O"),
    (33, "Pouring of concrete into a wheelbarrow", 1, 1, 5, "O"),
    (34, "Consistency check, slump test", 1, 1, 60, "I"),
    (35, "Discharge order", 1, 4, 5, "O"),
    (36, "Discharge of the product", 1, 6, 300, "O"),
    (37, "Cleaning of the chute at the site", 1, 8, 20, "O"),
    (38, "Return to the plant", 1, None, 1200, "T"),
    (39, "Parking of the mixer in the wash bay", 1, 18, 20, "T"),
    (40, "Washing of the drum", 1, 8, 900, "O"),
]
REPEATED = (8, 9, 10)


def fpc_summary():
    """Sums of the FPC under the time (T-U/T-A) and distance (D-U/D-A) readings."""
    rows = []
    for n, desc, q, d, t, c in FPC:
        tu = t * q if n in REPEATED else t
        ta = t
        du = (d * q if (n in (8, 9) and d is not None) else d)
        da = d
        rows.append(dict(N=n, excel_row=n + 19, description=desc, quantity=q,
                         recorded_distance_m=d, recorded_time_s=t,
                         classification=c,
                         time_TU_s=tu, time_TA_s=ta,
                         distance_DU_m=du, distance_DA_m=da))
    def s(key, sel=lambda f: True):
        return sum(f[key] for f in rows if sel(f) and f[key] is not None)
    res = {
        "n_records": len(rows),
        "sum_of_quantities": s("quantity"),
        "sum_of_unweighted_distances_m": s("distance_DA_m"),
        "sum_of_distances_weighted_8_9_m": s("distance_DU_m"),
        "sum_of_times_TA_s": s("time_TA_s"),
        "sum_of_times_TU_s": s("time_TU_s"),
        "tasks_8_10_TU_s": s("time_TU_s", lambda f: f["N"] in REPEATED),
        "tasks_8_10_TA_s": s("time_TA_s", lambda f: f["N"] in REPEATED),
        "rec_1_28_TU_s": s("time_TU_s", lambda f: f["N"] <= 28),
        "rec_1_28_TA_s": s("time_TA_s", lambda f: f["N"] <= 28),
        "rec_1_28_DA_m": s("distance_DA_m", lambda f: f["N"] <= 28),
        "rec_1_28_DU_m": s("distance_DU_m", lambda f: f["N"] <= 28),
        "rec_29_38_known_m": s("distance_DA_m", lambda f: 29 <= f["N"] <= 38),
        "rec_29_38_s": s("time_TA_s", lambda f: 29 <= f["N"] <= 38),
        "rec_29_38_unrecorded_distances": sum(1 for f in rows if 29 <= f["N"] <= 38 and f["distance_DA_m"] is None),
        "rec_39_40_m": s("distance_DA_m", lambda f: f["N"] >= 39),
        "rec_39_40_s": s("time_TA_s", lambda f: f["N"] >= 39),
    }
    # count by class
    cnt = {}
    for f in rows:
        cnt[f["classification"]] = cnt.get(f["classification"], 0) + 1
    res["class_counts"] = cnt
    # sums by class (T-U and D-U)
    by_class = {}
    for c in "OTISD":
        by_class[c] = dict(
            n=sum(1 for f in rows if f["classification"] == c),
            TU_s=s("time_TU_s", lambda f, c=c: f["classification"] == c),
            TA_s=s("time_TA_s", lambda f, c=c: f["classification"] == c),
            DU_m=s("distance_DU_m", lambda f, c=c: f["classification"] == c),
            DA_m=s("distance_DA_m", lambda f, c=c: f["classification"] == c))
    res["by_class"] = by_class
    # share of recorded operations
    res["share_of_recorded_operations"] = by_class["O"]["n"] / len(rows)
    return rows, res


# ----------------------------------------------------------------------------
# 2. SLP: relationship matrix
# ----------------------------------------------------------------------------
def matrix(name):
    M = {}
    for k, v in P["initial_relationship_matrix_M0"]["pairs"].items():
        i, j = map(int, k.split("-"))
        M[(i, j)] = M[(j, i)] = v
    if name == "MR":
        for k, ch in P["technical_revision_MR"]["changes"].items():
            i, j = map(int, k.split("-"))
            assert M[(i, j)] == ch["from"]
            M[(i, j)] = M[(j, i)] = ch["to"]
    return M


def check_matrix(M):
    pairs = [(i, j) for i in AREAS for j in AREAS if i < j]
    assert len(pairs) == 28
    for i, j in pairs:
        assert M[(i, j)] == M[(j, i)]
    assert all((i, i) not in M for i in AREAS)
    cnt = {}
    for p in pairs:
        cnt[M[p]] = cnt.get(M[p], 0) + 1
    return cnt


def tcr(M, scale):
    return {i: sum(scale[M[(i, j)]] for j in AREAS if j != i) for i in AREAS}


# ----------------------------------------------------------------------------
# 3. Relative geometry on a grid
# ----------------------------------------------------------------------------
class Grid:
    def __init__(self, h):
        self.h = h
        poly = np.array(P["geometry"]["outline_rel"])
        self.poly = poly
        path = Path(np.vstack([poly, poly[:1]]))
        xs = np.arange(poly[:, 0].min() + h / 2, poly[:, 0].max(), h)
        ys = np.arange(poly[:, 1].min() + h / 2, poly[:, 1].max(), h)
        self.nx, self.ny = len(xs), len(ys)
        X, Y = np.meshgrid(xs, ys, indexing="ij")
        inside = path.contains_points(np.c_[X.ravel(), Y.ravel()]).reshape(X.shape)
        self.inside = inside
        self.ij = np.argwhere(inside)                        # (n,2) grid indices
        self.xy = np.c_[xs[self.ij[:, 0]], ys[self.ij[:, 1]]]
        self.n = len(self.ij)
        self.idx = -np.ones(inside.shape, dtype=int)
        self.idx[self.ij[:, 0], self.ij[:, 1]] = np.arange(self.n)
        nb4 = [[] for _ in range(self.n)]
        nb8 = [[] for _ in range(self.n)]
        for c, (a, b) in enumerate(self.ij):
            for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                a2, b2 = a + da, b + db
                if 0 <= a2 < self.nx and 0 <= b2 < self.ny and self.idx[a2, b2] >= 0:
                    nb4[c].append(int(self.idx[a2, b2]))
            for da, db in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                a2, b2 = a + da, b + db
                if 0 <= a2 < self.nx and 0 <= b2 < self.ny and self.idx[a2, b2] >= 0:
                    o1, o2 = self.idx[a2, b], self.idx[a, b2]
                    if o1 >= 0 and o2 >= 0:
                        nb8[c].append((int(self.idx[a2, b2]), int(o1), int(o2)))
        self.nb4 = nb4
        self.nb8 = nb8
        e = set()
        for c in range(self.n):
            for d in nb4[c]:
                if c < d:
                    e.add((c, d))
        self.edges = np.array(sorted(e))
        # polygon area (shoelace formula)
        x, y = poly[:, 0], poly[:, 1]
        self.polygon_area = 0.5 * abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))
        self.border = np.array([len(nb4[c]) < 4 for c in range(self.n)])

    def nearest_cell(self, p):
        d = np.hypot(self.xy[:, 0] - p[0], self.xy[:, 1] - p[1])
        return int(np.argmin(d))

    def targets(self, shares):
        """Number of cells per area with the largest-remainder method."""
        tot = sum(shares.values())
        quota = {a: self.n * shares[str(a)] / tot for a in AREAS}
        base = {a: int(math.floor(quota[a])) for a in AREAS}
        rest = self.n - sum(base.values())
        for a in sorted(AREAS, key=lambda a: (-(quota[a] - base[a]), a))[:rest]:
            base[a] += 1
        return base


def grow(R, seeds, n, free):
    """Contiguous region of the n free cells nearest (Euclidean) to the seeds."""
    sx = R.xy[seeds]
    def dist(c):
        return float(np.min(np.hypot(sx[:, 0] - R.xy[c, 0], sx[:, 1] - R.xy[c, 1])))
    region, vis, heap = [], set(), []
    for s in seeds:
        if not free[s]:
            return None
        heapq.heappush(heap, (0.0, s))
        vis.add(s)
    while heap and len(region) < n:
        _, c = heapq.heappop(heap)
        region.append(c)
        for d in R.nb4[c]:
            if d not in vis and free[d]:
                vis.add(d)
                heapq.heappush(heap, (dist(d), d))
    return region if len(region) == n else None


def single_component(R, mask):
    """True if the True cells of mask form a single 4-connected component (or none)."""
    g = np.zeros(R.inside.shape, dtype=bool)
    g[R.ij[mask, 0], R.ij[mask, 1]] = True
    _, k = ndimage.label(g)
    return k <= 1


def shared_edges(R, lab):
    """9x9 matrix of edges shared between areas."""
    F = np.zeros((9, 9), dtype=int)
    a, b = lab[R.edges[:, 0]], lab[R.edges[:, 1]]
    m = (a != b) & (a > 0) & (b > 0)
    np.add.at(F, (a[m], b[m]), 1)
    np.add.at(F, (b[m], a[m]), 1)
    return F


def perimeter(R, region_set):
    """Cell edges on the outline of the region (includes the polygon border)."""
    return sum(4 - sum(1 for d in R.nb4[c] if d in region_set) for c in region_set)


# ----------------------------------------------------------------------------
# 4. Reconstructed baseline (capacitated assignment to reference points)
# ----------------------------------------------------------------------------
def reconstruct_baseline(R, shares, references=None):
    """Capacitated assignment of cells to the eight areas (discrete power diagram).

    Minimizes the sum of squared Euclidean distances between each cell and the reference point
    of its area, with the number of cells of each area set by the relative shares.
    Area 7 uses reference points along the segment from the yard point to the entrance cell.
    """
    from scipy.optimize import linear_sum_assignment
    obj = R.targets(shares)
    ref = P["geometry"]["references_rel"] if references is None else references
    acc = R.nearest_cell(P["geometry"]["entrance_rel"])
    seeds = {a: [R.nearest_cell(ref[str(a)])] for a in AREAS}
    # Area 7 is represented as a yard that opens onto the entrance: its reference points are
    # equally spaced along the yard-entrance segment (documented model adjustment).
    p7, pa = np.array(ref["7"]), np.array(P["geometry"]["entrance_rel"])
    seeds[7] = sorted(set(R.nearest_cell(p7 + t * (pa - p7)) for t in np.linspace(0, 1, 6)))
    cols, cost = [], []
    for a in AREAS:
        sx = R.xy[seeds[a]]
        d2 = np.min((R.xy[:, None, 0] - sx[None, :, 0]) ** 2 + (R.xy[:, None, 1] - sx[None, :, 1]) ** 2, axis=1)
        for _ in range(obj[a]):
            cols.append(a)
            cost.append(d2)
    C = np.array(cost).T
    row_idx, col = linear_sum_assignment(C)
    lab = np.zeros(R.n, dtype=int)
    lab[row_idx] = np.array(cols)[col]
    # The entrance cell is assigned to area 7 by swapping it with the farthest cell of area 7
    if lab[acc] != 7:
        other = lab[acc]
        c7 = np.where(lab == 7)[0]
        cand = [c for c in c7 if any(lab[d] == other for d in R.nb4[c])]
        farthest = max(cand, key=lambda c: np.hypot(*(R.xy[c] - R.xy[acc])))
        lab[farthest], lab[acc] = other, 7
    # Non-contiguous fragments: each isolated cell moves to its dominant neighboring area and, in exchange,
    # the area receives the cell of that neighbor nearest to its reference (totals are preserved).
    adjustments = []
    for _ in range(200):
        change = False
        for a in AREAS:
            g = np.zeros(R.inside.shape, dtype=int)
            own = np.where(lab == a)[0]
            g[R.ij[own, 0], R.ij[own, 1]] = 1
            L, k = ndimage.label(g)
            if k <= 1:
                continue
            comp = L[R.ij[own, 0], R.ij[own, 1]]
            largest = np.bincount(comp)[1:].argmax() + 1
            main_part = set(own[comp == largest])
            sx = R.xy[seeds[a]]
            done = False
            for c in own[comp != largest]:
                neigh = [lab[d] for d in R.nb4[c] if lab[d] != a]
                for b in sorted(set(neigh), key=lambda b: -neigh.count(b)):
                    cand = [x for x in np.where(lab == b)[0]
                            if x != acc and any(d in main_part for d in R.nb4[x])]
                    if cand:
                        x = min(cand, key=lambda x: float(np.min(np.hypot(sx[:, 0] - R.xy[x, 0], sx[:, 1] - R.xy[x, 1]))))
                        done = True
                        break
                if done:
                    break
            if not done:
                continue
            lab[c], lab[x] = b, a
            adjustments.append((int(c), int(x), int(a), int(b)))
            change = True
        if not change:
            break
    achieved = {a: int((lab == a).sum()) for a in AREAS}
    return lab, dict(target=obj, achieved=achieved, unassigned_cells=int((lab == 0).sum()), entrance=acc,
                     seeds={a: seeds[a] for a in AREAS}, cells_reassigned_for_contiguity=len(adjustments))


# ----------------------------------------------------------------------------
# 5. CORELAP
# ----------------------------------------------------------------------------
LEVELS = ["A", "E", "I", "O", "U", "X"]


REQUIRED_CONTIGUITY = [(2, 3)]           # constraint H6 (loading by belt conveyor and gravity)
VEHICLE_SERVICE = (1, 3)                 # constraint H5: they must border area 7


def corelap(R, shares, M, pr_scale, tie_break="id", anchors=(), mode7="block",
            baseline=None, trace=None):
    """Builds a layout with CORELAP (Lee and Moore, 1967) on the grid.

    Selection: first area = highest TCR; the next ones are chosen by scanning the areas already
    placed, in order of entry, for an A relationship (then E, I, O, U, X) with an area
    not yet placed; ties are broken by TCR and then by the `tie_break` rule
    ('id' = lowest number; 'area' = largest surface).
    Placement: each free cell next to the placed areas is tried as a seed and the footprint grows
    toward the nearest free cells (4-connected region). Placing rating PR = sum of the
    weights of the adjacent areas; tie-breaks: weighted boundary, lowest perimeter, lowest index.
    In every mode the remaining free space must stay connected.

    mode7 = 'block': area 7 is placed as one more department (classic CORELAP).
    mode7 = 'residual': area 7 is the maneuvering macro-area; the entrance cell is reserved,
        areas 1 and 3 must keep a boundary with the free space, 2 and 3 must be
        contiguous, and at the end the connected free space is assigned to area 7. During placement
        the free space is treated as provisional area 7 when the PR is computed.
    """
    obj = R.targets(shares)
    T = tcr(M, P["scales"]["CR_TCR_Lee_Moore"])
    acc = R.nearest_cell(P["geometry"]["entrance_rel"])
    residual = mode7 == "residual"
    lab = np.zeros(R.n, dtype=int)
    placed = []
    log = trace if trace is not None else []
    for a in sorted(anchors):
        lab[baseline == a] = a
        placed.append(a)
        log.append(dict(step=len(log) + 1, area=a, mode="anchor (baseline)",
                        tcr=T[a], cells=int((lab == a).sum())))

    def tie_break_key(a):
        return (T[a], obj[a] if tie_break == "area" else 0, -a)

    pending = [a for a in AREAS if a not in placed and not (residual and a == 7)]
    weights = P["scales"]["PR_placement"][pr_scale]
    while pending:
        if not placed:
            nxt = max(pending, key=tie_break_key)
            reason = "highest TCR"
        else:
            nxt, reason = None, None
            for level in LEVELS:
                for p in placed:
                    cand = [a for a in pending if M[(p, a)] == level]
                    if cand:
                        nxt = max(cand, key=tie_break_key)
                        reason = f"relationship {level} with {p}"
                        break
                if nxt is not None:
                    break
        n = obj[nxt]
        free = lab == 0
        growable = free.copy()
        if residual:
            growable[acc] = False
        if not placed:
            seeds = [R.nearest_cell(R.xy.mean(axis=0))]
        else:
            s = set()
            for c in np.where(lab > 0)[0]:
                for d in R.nb4[c]:
                    if growable[d]:
                        s.add(d)
            seeds = sorted(s)
        best, best_k, evaluated, valid = None, None, 0, 0
        neighbors = placed + ([7] if residual else [])
        for s in seeds:
            evaluated += 1
            reg = grow(R, [s], n, growable)
            if reg is None:
                continue
            rest = free.copy()
            rest[reg] = False
            if not single_component(R, rest):
                continue
            lab2 = lab.copy()
            lab2[reg] = nxt
            if residual:
                lab2[lab2 == 0] = 7
            F = shared_edges(R, lab2)
            if residual and any(F[a_, b_] < 1 for a_, b_ in REQUIRED_CONTIGUITY
                                if nxt in (a_, b_) and (b_ if nxt == a_ else a_) in placed):
                continue
            if residual and any(F[x, 7] < 1 for x in VEHICLE_SERVICE if x in placed + [nxt]):
                continue
            valid += 1
            prb = sum(weights[M[(nxt, b)]] for b in neighbors if F[nxt, b] > 0)
            prf = sum(weights[M[(nxt, b)]] * F[nxt, b] for b in neighbors)
            per = perimeter(R, set(reg))
            k = (prb, prf, -per, -s)
            if best_k is None or k > best_k:
                best_k, best = k, reg
        if best is None:
            log.append(dict(step=len(log) + 1, area=nxt, mode="no valid placement", reason=reason,
                            seeds_evaluated=evaluated))
            return None, log
        lab[best] = nxt
        placed.append(nxt)
        pending.remove(nxt)
        log.append(dict(step=len(log) + 1, area=nxt, mode="CORELAP", reason=reason, tcr=T[nxt],
                        seed=int(-best_k[3]), PR=best_k[0], PR_boundary=int(best_k[1]),
                        perimeter_edges=int(-best_k[2]), seeds_evaluated=evaluated,
                        valid_placements=valid, cells=n))
    if residual:
        lab[lab == 0] = 7
        log.append(dict(step=len(log) + 1, area=7, mode="connected residual space (maneuvering macro-area)",
                        tcr=T[7], cells=int((lab == 7).sum())))
    return lab, log


# ----------------------------------------------------------------------------
# 6. Routes, constraints and metrics
# ----------------------------------------------------------------------------
def transfer_point(R, lab, a):
    own = np.where(lab == a)[0]
    c = R.xy[own].mean(axis=0)
    return int(own[np.argmin(np.hypot(R.xy[own, 0] - c[0], R.xy[own, 1] - c[1]))])


def dijkstra(R, src, dst, allowed, cell_cost):
    INF = float("inf")
    dist = {src: 0.0}
    prev = {}
    heap = [(0.0, src)]
    while heap:
        d, c = heapq.heappop(heap)
        if c == dst:
            break
        if d > dist.get(c, INF):
            continue
        neigh = [(x, R.h) for x in R.nb4[c]] + [(x, R.h * math.sqrt(2)) for x, o1, o2 in R.nb8[c]
                                                if allowed[o1] and allowed[o2]]
        for x, L in neigh:
            if not allowed[x]:
                continue
            nd = d + L * 0.5 * (cell_cost[c] + cell_cost[x])
            if nd < dist.get(x, INF):
                dist[x] = nd
                prev[x] = c
                heapq.heappush(heap, (nd, x))
    if dst not in dist:
        return None
    route = [dst]
    while route[-1] != src:
        route.append(prev[route[-1]])
    return route[::-1]


def lengths(R, route, lab):
    L, L7, entries = 0.0, 0.0, 0
    for a, b in zip(route[:-1], route[1:]):
        seg = math.hypot(*(R.xy[a] - R.xy[b]))
        L += seg
        f7 = 0.5 * (int(lab[a] == 7) + int(lab[b] == 7))
        L7 += seg * f7
        if lab[b] == 7 and lab[a] != 7:
            entries += 1
    if lab[route[0]] == 7:
        entries += 1
    return L, L7, entries


def routes(R, lab):
    acc = R.nearest_cell(P["geometry"]["entrance_rel"])
    tp = {a: transfer_point(R, lab, a) for a in AREAS}
    tp["entrance"] = acc
    pen = P["routes"]["pedestrian_penalty_in_area7"]
    out = {"vehicle": [], "pedestrian": [], "evacuation": [], "tp": tp}
    ones = np.ones(R.n)
    for o, d, f, desc in P["routes"]["vehicle"]:
        perm = np.isin(lab, [3, 7])       # the yard and the loading area are vehicle surfaces
        for x in (o, d):
            if x != "entrance":
                perm = perm | (lab == int(x))
        perm = perm.copy()
        perm[acc] = True
        r = dijkstra(R, tp[o if o == "entrance" else int(o)], tp[d if d == "entrance" else int(d)], perm, ones)
        L = lengths(R, r, lab)[0] if r else None
        out["vehicle"].append(dict(o=o, d=d, f=f, desc=desc, route=r, L=L))
    cost = np.where(lab == 7, pen, 1.0)
    def pedestrian_route(o, d):
        perm = ~np.isin(lab, [1, 2])
        for x in (o, d):
            if x != "entrance":
                perm = perm | (lab == int(x))
        perm = perm.copy()
        perm[acc] = True
        r = dijkstra(R, tp[o if o == "entrance" else int(o)], tp[d if d == "entrance" else int(d)], perm, cost)
        return r
    for o, d, f, desc in P["routes"]["pedestrian"]:
        r = pedestrian_route(o, d)
        L, L7, e = lengths(R, r, lab) if r else (None, None, None)
        out["pedestrian"].append(dict(o=o, d=d, f=f, desc=desc, route=r, L=L, L7=L7, entries7=e))
    for o, d in P["routes"]["evacuation"]:
        r = pedestrian_route(o, d)
        L, L7, e = lengths(R, r, lab) if r else (None, None, None)
        out["evacuation"].append(dict(o=o, d=d, route=r, L=L, L7=L7, entries7=e))
    return out


def constraints(R, lab, obj, rt, k_min):
    F = shared_edges(R, lab)
    acc = rt["tp"]["entrance"]
    chk = {}
    chk["H1_inside_outline"] = True     # by construction of the grid
    chk["H2_complete_assignment_no_overlap"] = bool((lab > 0).all()) and all(int((lab == a).sum()) == obj[a] for a in AREAS)
    chk["H3_connected_areas"] = all(single_component(R, lab == a) for a in AREAS)
    chk["H4_area7_contains_entrance"] = bool(lab[acc] == 7)
    chk["H5_area7_serves_1_and_3"] = bool(F[7, 1] >= k_min and F[7, 3] >= k_min)
    chk["H6_areas_2_3_contiguous"] = bool(F[2, 3] >= k_min)
    chk["H7_vehicle_routes_connected"] = all(v["route"] is not None for v in rt["vehicle"])
    ev8 = next(e for e in rt["evacuation"] if e["o"] == "8")
    perm = ~np.isin(lab, [1, 2, 3])
    perm[acc] = True
    r = dijkstra(R, rt["tp"][8], acc, perm, np.ones(R.n))
    chk["H8_evacuation_8_to_entrance_without_crossing_production"] = r is not None
    chk["H9_pedestrian_and_evacuation_routes_connected"] = all(p["route"] is not None for p in rt["pedestrian"] + rt["evacuation"])
    chk["feasible"] = all(v for k, v in chk.items())
    return chk, F


def evaluate(lab_F, rt, M, R_scale, intensities, alpha, k_min):
    F = lab_F
    pairs = [(i, j) for i in AREAS for j in AREAS if i < j]
    X = {p: int(F[p[0], p[1]] >= k_min) for p in pairs}
    Rw = {p: R_scale[M[p]] for p in pairs}
    Tm = {p: 0.0 for p in pairs}
    for k, v in intensities.items():
        i, j = sorted(map(int, k.split("-")))
        Tm[(i, j)] += v
    sT = sum(Tm.values())
    Ifo = 100 * sum(Tm[p] * X[p] for p in pairs) / sT
    sR = sum(Rw.values())
    S = sum(Rw[p] * X[p] for p in pairs)
    Smax = sum(v for v in Rw.values() if v > 0)
    Smin = sum(v for v in Rw.values() if v < 0)
    Ifs_orig = 100 * S / sR if sR != 0 else float("nan")
    Ifs_norm = 100 * (S - Smin) / (Smax - Smin)
    A_tot = [p for p in pairs if M[p] == "A"]
    X_tot = [p for p in pairs if M[p] == "X"]
    return dict(Ifo=Ifo, Ifs_orig=Ifs_orig, Ifs_norm=Ifs_norm, SumR=sR, S=S, Smax=Smax, Smin=Smin,
                LPI_orig=(alpha * Ifo + (1 - alpha) * Ifs_orig) / 100,
                LPI_norm=(alpha * Ifo + (1 - alpha) * Ifs_norm) / 100,
                A_satisfied=sum(X[p] for p in A_tot), A_total=len(A_tot),
                X_present=sum(X[p] for p in X_tot), X_total=len(X_tot),
                X_adjacencies=X)


def spatial_metrics(rt):
    v = {(x["o"], x["d"]): x for x in rt["vehicle"]}
    out = {}
    out["d_entrance_3"] = v[("entrance", "3")]["L"]
    out["d_loader_1_2"] = v[("1", "2")]["L"]
    out["d_entrance_1"] = v[("entrance", "1")]["L"]
    out["d_entrance_2"] = v[("entrance", "2")]["L"]
    def nz(x):
        return x if x is not None else float("nan")
    out["LD_veh_DU"] = 3 * nz(out["d_entrance_3"]) + 14 * nz(out["d_loader_1_2"])
    out["LD_veh_DA"] = 3 * nz(out["d_entrance_3"]) + 2 * nz(out["d_loader_1_2"])
    out["LD_ped"] = sum(p["f"] * nz(p["L"]) for p in rt["pedestrian"])
    out["L7_ped"] = sum(p["f"] * nz(p["L7"]) for p in rt["pedestrian"])
    out["crossings_ped"] = sum(p["f"] * (p["entries7"] or 0) for p in rt["pedestrian"])
    ev = [e for e in rt["evacuation"] if e["d"] == "8"]
    out["evac_L_total"] = sum(nz(e["L"]) for e in ev)
    out["evac_L7_total"] = sum(nz(e["L7"]) for e in ev)
    out["evac_routes_crossing_7"] = sum(1 for e in ev if (e["entries7"] or 0) > 0)
    out["evac_routes_total"] = len(ev)
    e8 = next(e for e in rt["evacuation"] if e["o"] == "8")
    out["d_8_entrance"] = e8["L"]
    out["connected_routes"] = sum(1 for x in rt["vehicle"] + rt["pedestrian"] + rt["evacuation"] if x["route"])
    out["total_routes"] = len(rt["vehicle"] + rt["pedestrian"] + rt["evacuation"])
    return out


# ----------------------------------------------------------------------------
# 7. Experiment
# ----------------------------------------------------------------------------
VARIANTS = [
    # id, description, anchors, mode of area 7, tie-break, kind
    ("C1a", "Classic CORELAP: area 7 as a block, no constraints during construction; tie-break by lowest number", (), "block", "id", "exploratory"),
    ("C1b", "Classic CORELAP: area 7 as a block, no constraints during construction; tie-break by largest surface", (), "block", "area", "exploratory"),
    ("C2a", "CORELAP with residual area 7, reserved entrance and constraints H5-H6; tie-break by lowest number", (), "residual", "id", "exploratory"),
    ("C2b", "CORELAP with residual area 7, reserved entrance and constraints H5-H6; tie-break by largest surface", (), "residual", "area", "exploratory"),
    ("C3a", "CORELAP with fixed production core (1, 2, 3), residual area 7 and constraints; tie-break by lowest number", (1, 2, 3), "residual", "id", "conservative"),
    ("C3b", "CORELAP with fixed production core (1, 2, 3), residual area 7 and constraints; tie-break by largest surface", (1, 2, 3), "residual", "area", "conservative"),
]


def run_configuration(h, geo, pr, mat, k_min, save_log=False):
    R = Grid(h)
    shares = P["geometry"]["area_shares"][geo]
    obj = R.targets(shares)
    M = matrix(mat)
    lab0, info0 = reconstruct_baseline(R, shares)
    res = {"P0": dict(lab=lab0, log=[info0], desc="Reconstructed baseline", kind="baseline")}
    for vid, desc, anchors, mode7, tb, kind in VARIANTS:
        log = []
        lab, log = corelap(R, shares, M, pr, tb, anchors, mode7, lab0, log)
        res[vid] = dict(lab=lab, log=log, desc=desc, kind=kind)
    for k, v in res.items():
        if v["lab"] is None:
            v["feasible"] = False
            continue
        rt = routes(R, v["lab"])
        chk, F = constraints(R, v["lab"], obj, rt, k_min)
        v.update(rt=rt, chk=chk, F=F, feasible=chk["feasible"], spatial=spatial_metrics(rt))
    return R, obj, res


def main():
    t0 = time.time()
    rows, res_fpc = fpc_summary()
    M0, MR = matrix("M0"), matrix("MR")
    cnt0, cntR = check_matrix(M0), check_matrix(MR)
    tcr0 = tcr(M0, P["scales"]["CR_TCR_Lee_Moore"])
    tcrR = tcr(MR, P["scales"]["CR_TCR_Lee_Moore"])

    ev = P["base_evaluation"]
    h = P["geometry"]["base_cell_side"]
    k_min = P["geometry"]["adjacency_min_edges"]
    R, obj, base = run_configuration(h, "G-base", "exp5", ev["matrix"], k_min)

    # duplicates
    ids = list(base)
    distinct = {}
    for a, b in itertools.combinations(ids, 2):
        la, lb = base[a]["lab"], base[b]["lab"]
        if la is not None and lb is not None:
            distinct[f"{a}-{b}"] = int((la != lb).sum())

    result_rows = []
    for k, v in base.items():
        row = dict(configuration=k, description=v["desc"], kind=v["kind"], feasible=v["feasible"])
        if v["lab"] is not None:
            e = evaluate(v["F"], v["rt"], matrix(ev["matrix"]), P["scales"]["R_LPI"][ev["R"]],
                         P["flows_per_order"][ev["intensity"]], ev["alpha"], k_min)
            row.update({kk: vv for kk, vv in e.items() if kk != "X_adjacencies"})
            row.update(v["spatial"])
            row.update({kk: vv for kk, vv in v["chk"].items()})
            v["eval_base"] = e
        result_rows.append(row)

    # Selection (stated criterion): feasibility -> fewer X -> more A -> higher LPI* -> lower LD_veh_DU -> lower L7_ped
    feasible_rows = [f for f in result_rows if f["feasible"] and f["configuration"] != "P0"]
    order = sorted(feasible_rows, key=lambda f: (f["X_present"], -f["A_satisfied"], -round(f["LPI_norm"], 6),
                                                 f["LD_veh_DU"], f["L7_ped"]))
    selection = [f["configuration"] for f in order]

    # Evaluation sensitivity (fixed layouts)
    sens_eval = []
    S = P["sensitivity"]
    for k, v in base.items():
        if v["lab"] is None:
            continue
        for al, Rn, it, mt in itertools.product(S["alpha"], S["R"], S["intensity"], S["matrix"]):
            for kk in (k_min, P["geometry"]["adjacency_min_edges_sensitivity"]):
                e = evaluate(v["F"], v["rt"], matrix(mt), P["scales"]["R_LPI"][Rn],
                             P["flows_per_order"][it], al, kk)
                sens_eval.append(dict(configuration=k, feasible=v["feasible"], alpha=al, R=Rn, intensity=it,
                                      matrix=mt, adjacency_min_edges=kk,
                                      Ifo=e["Ifo"], Ifs_orig=e["Ifs_orig"], Ifs_norm=e["Ifs_norm"],
                                      LPI_orig=e["LPI_orig"], LPI_norm=e["LPI_norm"],
                                      A_satisfied=e["A_satisfied"], X_present=e["X_present"]))

    # Construction sensitivity (the baseline and the alternatives are regenerated)
    sens_cons = []
    for hh, geo, pr, mt in itertools.product([2.5, 3.0, 2.0], ["G-base", "G-yard", "G-stockpile"],
                                             ["exp5", "lin4"], ["M0", "MR"]):
        if hh == 2.0 and not (geo == "G-base"):
            continue
        Rr, objr, rr = run_configuration(hh, geo, pr, mt, k_min)
        for k, v in rr.items():
            row = dict(cell_side=hh, geometry=geo, PR=pr, construction_matrix=mt, configuration=k,
                       feasible=v["feasible"])
            if v["lab"] is not None:
                e = evaluate(v["F"], v["rt"], matrix("M0"), P["scales"]["R_LPI"]["PG10"],
                             P["flows_per_order"]["F-DU"], 0.5, k_min)
                row.update(Ifo=e["Ifo"], Ifs_norm=e["Ifs_norm"], LPI_norm=e["LPI_norm"], LPI_orig=e["LPI_orig"],
                           A_satisfied=e["A_satisfied"], X_present=e["X_present"],
                           LD_veh_DU=v["spatial"]["LD_veh_DU"], LD_ped=v["spatial"]["LD_ped"],
                           L7_ped=v["spatial"]["L7_ped"], crossings_ped=v["spatial"]["crossings_ped"],
                           evac_routes_crossing_7=v["spatial"]["evac_routes_crossing_7"])
                row.update({kk: vv for kk, vv in v["chk"].items() if kk != "feasible"})
            sens_cons.append(row)
        print(f"  construction h={hh} {geo} {pr} {mt}: done ({time.time()-t0:.0f} s)")

    # ---------------- export ----------------
    import csv
    def write_csv(name, rows_):
        fields = []
        for f in rows_:
            for k in f:
                if k not in fields:
                    fields.append(k)
        with open(os.path.join(OUT, name), "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=fields)
            w.writeheader()
            for f in rows_:
                w.writerow({k: (round(v, 6) if isinstance(v, float) else v) for k, v in f.items()})
    write_csv("fpc_records.csv", rows)
    write_csv("evaluation_sensitivity.csv", sens_eval)
    write_csv("construction_sensitivity.csv", sens_cons)
    write_csv(os.path.join("..", "results_BIOCRETO.csv"), result_rows)

    logs = {k: v["log"] for k, v in base.items()}
    with open(os.path.join(OUT, "corelap_construction_log.json"), "w", encoding="utf-8") as fh:
        json.dump(logs, fh, ensure_ascii=False, indent=1, default=str)

    # geometry and layouts for the figures
    geo_out = dict(h=R.h, xy=R.xy.round(4).tolist(), ij=R.ij.tolist(), nx=R.nx, ny=R.ny,
                   outline=P["geometry"]["outline_rel"], polygon_area=R.polygon_area, n_cells=R.n,
                   targets=obj, entrance=int(R.nearest_cell(P["geometry"]["entrance_rel"])),
                   layouts={k: (v["lab"].tolist() if v["lab"] is not None else None) for k, v in base.items()},
                   routes={k: {"vehicle": [dict(o=x["o"], d=x["d"], route=x["route"]) for x in v["rt"]["vehicle"]],
                               "pedestrian": [dict(o=x["o"], d=x["d"], route=x["route"]) for x in v["rt"]["pedestrian"]],
                               "evacuation": [dict(o=x["o"], d=x["d"], route=x["route"]) for x in v["rt"]["evacuation"]],
                               "tp": {str(a): b for a, b in v["rt"]["tp"].items()}}
                           for k, v in base.items() if v["lab"] is not None},
                   shared_edges={k: v["F"].tolist() for k, v in base.items() if v["lab"] is not None})
    with open(os.path.join(OUT, "geometry_and_layouts.json"), "w", encoding="utf-8") as fh:
        json.dump(geo_out, fh)

    # manual check of the LPI of P0 (explicit pairs)
    e0 = base["P0"]["eval_base"]
    M = matrix("M0")
    Rs = P["scales"]["R_LPI"]["PG10"]
    It = P["flows_per_order"]["F-DU"]
    pair_rows = []
    for (i, j), x in e0["X_adjacencies"].items():
        t = It.get(f"{i}-{j}", 0)
        pair_rows.append(dict(pair=f"{i}-{j}", relationship=M[(i, j)], R=Rs[M[(i, j)]], T=t, X=x,
                              RX=Rs[M[(i, j)]] * x, TX=t * x, shared_edges=int(base["P0"]["F"][i, j])))
    write_csv("lpi_check_P0_pairs.csv", pair_rows)
    sT = sum(p["T"] for p in pair_rows); sTX = sum(p["TX"] for p in pair_rows)
    sR = sum(p["R"] for p in pair_rows); sRX = sum(p["RX"] for p in pair_rows)
    Smax = sum(p["R"] for p in pair_rows if p["R"] > 0); Smin = sum(p["R"] for p in pair_rows if p["R"] < 0)
    manual = dict(sumT=sT, sumTX=sTX, Ifo=100 * sTX / sT, sumR=sR, sumRX=sRX, Ifs_orig=100 * sRX / sR,
                  Ifs_norm=100 * (sRX - Smin) / (Smax - Smin))
    manual["LPI_norm"] = (0.5 * manual["Ifo"] + 0.5 * manual["Ifs_norm"]) / 100
    manual["matches_program"] = (abs(manual["LPI_norm"] - e0["LPI_norm"]) < 1e-12 and
                                      abs(manual["Ifs_orig"] - e0["Ifs_orig"]) < 1e-9)

    summary = dict(
        fpc=res_fpc,
        matrix=dict(counts_M0=cnt0, counts_MR=cntR, TCR_M0=tcr0, TCR_MR=tcrR),
        grid=dict(side=R.h, cells=R.n, polygon_area_ru2=R.polygon_area,
                  cells_area_ru2=R.n * R.h ** 2, targets=obj),
        cells_differing_between_configurations=distinct,
        constraints={k: v.get("chk") for k, v in base.items()},
        selection_order=selection,
        manual_lpi_check_P0=manual,
        run_time_s=time.time() - t0,
        versions=dict(python=sys.version.split()[0], numpy=np.__version__,
                      scipy=__import__("scipy").__version__, matplotlib=__import__("matplotlib").__version__),
    )
    with open(os.path.join(OUT, "results_summary.json"), "w", encoding="utf-8") as fh:
        json.dump(summary, fh, ensure_ascii=False, indent=1, default=str)
    print(json.dumps(dict(selection=selection, n_feasible={k: v["feasible"] for k, v in base.items()},
                          elapsed_s=round(time.time() - t0, 1)), ensure_ascii=False))


def summarize_sensitivity():
    """Paired summary of the sensitivity with respect to the baseline (P0) of the same scenario."""
    import pandas as pd
    e = pd.read_csv(os.path.join(OUT, "evaluation_sensitivity.csv"))
    k = ["alpha", "R", "intensity", "matrix", "adjacency_min_edges"]
    p0 = e[e.configuration == "P0"].set_index(k)
    rows = []
    for c, g in e.groupby("configuration"):
        g = g.set_index(k)
        d = g.LPI_norm - p0.LPI_norm
        rows.append(dict(configuration=c, scenarios=len(g), fraction_LPInorm_above_P0=(d > 0).mean(),
                         dLPInorm_min=d.min(), dLPInorm_median=d.median(), dLPInorm_max=d.max(),
                         LPInorm_min=g.LPI_norm.min(), LPInorm_max=g.LPI_norm.max(),
                         fraction_LPIorig_outside_0_1=((g.LPI_orig > 1) | (g.LPI_orig < 0)).mean(),
                         A_min=g.A_satisfied.min(), A_max=g.A_satisfied.max(),
                         X_min=g.X_present.min(), X_max=g.X_present.max()))
    pd.DataFrame(rows).to_csv(os.path.join(OUT, "evaluation_sensitivity_summary.csv"), index=False)
    alt = e[e.configuration.isin(["C1a", "C2a", "C2b", "C3a"])]
    winners = alt.loc[alt.groupby(k).LPI_norm.idxmax()].configuration.value_counts()
    winners.rename("scenarios_with_highest_LPInorm").to_csv(os.path.join(OUT, "evaluation_sensitivity_winners.csv"))
    ifo = e.groupby(["configuration", "intensity"]).Ifo.mean().unstack()
    ifo.to_csv(os.path.join(OUT, "Ifo_by_intensity.csv"))

    c = pd.read_csv(os.path.join(OUT, "construction_sensitivity.csv"))
    kc = ["cell_side", "geometry", "PR", "construction_matrix"]
    p0c = c[c.configuration == "P0"].set_index(kc)
    rows = []
    for v, g in c.groupby("configuration"):
        g = g.set_index(kc)
        gf = g[g.feasible == True]
        b = p0c.loc[gf.index]
        rows.append(dict(
            configuration=v, n_configurations=len(g), n_feasible=int((g.feasible == True).sum()),
            dLPInorm_median=(gf.LPI_norm - b.LPI_norm).median(),
            dLPInorm_min=(gf.LPI_norm - b.LPI_norm).min(),
            fraction_LPInorm_above_P0=((gf.LPI_norm - b.LPI_norm) > 0).mean(),
            A_mean=gf.A_satisfied.mean(), X_mean=gf.X_present.mean(), X_max=gf.X_present.max(),
            fraction_X_zero=(gf.X_present == 0).mean(),
            median_change_LDveh_pct=(100 * (gf.LD_veh_DU - b.LD_veh_DU) / b.LD_veh_DU).median(),
            fraction_LDveh_below_P0=((gf.LD_veh_DU - b.LD_veh_DU) < 0).mean(),
            median_change_LDped_pct=(100 * (gf.LD_ped - b.LD_ped) / b.LD_ped).median(),
            L7ped_median=gf.L7_ped.median(), L7ped_P0_median=b.L7_ped.median(),
            evac_crossing7_mean=gf.evac_routes_crossing_7.mean()))
    pd.DataFrame(rows).to_csv(os.path.join(OUT, "construction_sensitivity_summary.csv"), index=False)


if __name__ == "__main__":
    main()
    summarize_sensitivity()
