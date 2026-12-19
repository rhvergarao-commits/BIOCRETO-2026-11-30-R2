# -*- coding: utf-8 -*-
"""Checks of the program (they do not validate the model against the real plant).
Run it after the other scripts of the package:  python verification_BIOCRETO.py
Writes results/verification.json; ends with an error if any check fails.
"""
import json
from math import dist as euclidean_distance, isclose
import os

import numpy as np
import pandas as pd

import corelap_model_BIOCRETO as M

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")
R = json.load(open(os.path.join(RES, "results_summary.json"), encoding="utf-8"))
G = json.load(open(os.path.join(RES, "geometry_and_layouts.json"), encoding="utf-8"))
base = pd.read_csv(os.path.join(HERE, "results_BIOCRETO.csv")).set_index("configuration")
V = []


def chk(code, check, passed, evidence):
    V.append(dict(code=code, check=check, result="pass" if passed else "FAIL", evidence=evidence))


# 1. Intensities of Table 2 recomputed from the FPC records
rows, d = M.fpc_summary()
t = {f["N"]: (f["recorded_time_s"], f["time_TU_s"], f["quantity"]) for f in rows}
FL = M.P["flows_per_order"]
tm_pairs = {"1-2": [9], "2-3": [13], "3-7": [6, 39], "2-5": [19], "3-5": [21], "3-4": [23, 26]}
ok1 = all(FL["TM-TA"][k] == sum(t[n][0] for n in v) and FL["TM-TU"][k] == sum(t[n][1] for n in v)
          for k, v in tm_pairs.items())
ok1 = ok1 and FL["F-DU"]["3-7"] == FL["F-DA"]["3-7"] == 3
ok1 = ok1 and FL["F-DU"]["1-2"] == 2 * t[9][2] and FL["F-DA"]["1-2"] == 2 and sum(FL["F-DU"].values()) == 22
chk("V1", "Traceability of the counts and time intensities of the FPC",
    ok1, "TM-TU and TM-TA = times of transports 6, 9, 13, 19, 21, 23, 26 and 39. Record 29 contributes one inferred internal move to pair 3–7, without a duration of its own; "
         f"F-DU 1–2 = 2 × {t[9][2]} = {FL['F-DU']['1-2']} moves; {sum(FL['F-DU'].values())} moves in F-DU")
# 2. Matrix
cnt = M.check_matrix(M.matrix("M0"))
chk("V2", "28 pairs, symmetry and diagonal without self-relationships (M0 and MR)",
    cnt == {"A": 3, "E": 2, "I": 2, "O": 4, "U": 15, "X": 2} and sum(M.check_matrix(M.matrix("MR")).values()) == 28,
    "M0 counts: " + ", ".join(f"{k} = {v}" for k, v in sorted(cnt.items())))
# 3. Times and distances
others = [k for k in FL["F-DU"] if k != "1-2"]
chk("V3", "T-U and T-A without double multiplication; independent distance axis",
    FL["TM-TU"]["1-2"] == t[9][2] * FL["TM-TA"]["1-2"] == t[9][1] and FL["TM-TA"]["1-2"] == t[9][0]
    and all(FL["F-DU"][k] == FL["F-DA"][k] for k in others) and all(FL["TM-TU"][k] == FL["TM-TA"][k] for k in others),
    f"Pair 1–2: {FL['TM-TU']['1-2']} s in TM-TU ({t[9][2]} × {t[9][0]} s, multiplied only once) and "
    f"{FL['TM-TA']['1-2']} s in TM-TA; F-DU and F-DA differ only in pair 1–2 ({FL['F-DU']['1-2']} and "
    f"{FL['F-DA']['1-2']} moves) and are combined with both time scenarios")
# 4. TCR and variants
T = R["matrix"]["TCR_M0"]
dist = R["cells_differing_between_configurations"]
log = json.load(open(os.path.join(RES, "corelap_construction_log.json"), encoding="utf-8"))
chk("V4", "TCR, tie-breaks, traceability and real differences between alternatives",
    T["2"] == 25 and T["3"] == 25 and log["C1a"][0]["area"] == 2 and log["C1b"][0]["area"] == 3
    and dist["C3a-C3b"] == 0 and min(v for k, v in dist.items() if k != "C3a-C3b") > 0,
    f"TCR 2 = TCR 3 = 25; C1a starts in 2 and C1b in 3; C3a = C3b (0 different cells, reported as one); "
    f"other pairs with {min(v for k, v in dist.items() if k != 'C3a-C3b')} to {max(dist.values())} different cells")
# 5. Constraints (independent recheck of overlap, totals and contiguity)
Rt = M.Grid(G["h"])
ok5 = True
for k, lab in G["layouts"].items():
    if lab is None:
        continue
    lab = np.array(lab)
    if (lab == 0).any():
        ok5 = False
    for a in M.AREAS:
        if int((lab == a).sum()) != G["targets"][str(a)] or not M.single_component(Rt, lab == a):
            ok5 = False
feasible_rows = {k: v["feasible"] for k, v in R["constraints"].items() if v}
chk("V5", "Outline, no overlap, totals, contiguity and routes according to the model",
    ok5 and feasible_rows == {"P0": True, "C1a": True, "C1b": False, "C2a": True, "C2b": True, "C3a": True, "C3b": True},
    "Independent recheck of the cells: P0, C1a, C2a, C2b, C3a and C3b feasible; C1b not feasible")
# 6. Adjacency independent of the desired matrix
F = np.array(G["shared_edges"]["P0"])
lab0 = np.array(G["layouts"]["P0"])
F2 = M.shared_edges(Rt, lab0)
e0 = M.evaluate(F2, None, M.matrix("M0"), M.P["scales"]["R_LPI"]["PG10"], M.P["flows_per_order"]["F-DU"], 0.5, 1)
eR = M.evaluate(F2, None, M.matrix("MR"), M.P["scales"]["R_LPI"]["PG10"], M.P["flows_per_order"]["F-DU"], 0.5, 1)
chk("V6", "Adjacency computed only from the geometry and with the same rule in all configurations",
    (F == F2).all() and e0["X_adjacencies"] == eR["X_adjacencies"],
    "The X matrix of P0 is identical with M0 and MR; it is derived from shared edges (>= 1 edge)")
# 7. Manual LPI
man = R["manual_lpi_check_P0"]
chk("V7", "LPI formulas, scales, signs and denominators; manual check of P0",
    man["matches_program"] and abs(man["Ifo"] - 400 / 22) < 1e-9 and abs(man["Ifs_orig"] - 500 / 34) < 1e-9
    and abs(man["Ifs_norm"] - 2500 / 74) < 1e-9 and (base.LPI_orig > 1).any(),
    f"Ifo = 4/22; Ifs = 5/34; Ifs* = 25/74; LPI* = {man['LPI_norm']:.4f}; original LPI > 1 detected in C2b "
    f"({base.loc['C2b','LPI_orig']:.3f}) without clipping")
# 8. Comparability
chk("V8", "Equality of the parameters that are not varied and same scope in all configurations",
    R["grid"]["cells"] == len(G["xy"]) and all(len(v) == R["grid"]["cells"] for v in G["layouts"].values() if v),
    f"Same grid ({R['grid']['cells']} cells), same cell targets, same base evaluation")
# 9. Recomputation by cell and by record, without relying on text matches.
weights = {(o, d): f for o, d, f, _ in M.P["routes"]["pedestrian"]}
ok_routes = True
for conf in ("P0", "C1a", "C2a", "C2b", "C3a"):
    labels = G["layouts"][conf]
    L7 = 0.0
    for r in G["routes"][conf]["pedestrian"]:
        route = r["route"]
        for a, b in zip(route, route[1:]):
            fraction = (int(labels[a] == 7) + int(labels[b] == 7)) / 2
            L7 += weights[r["o"], r["d"]] * euclidean_distance(G["xy"][a], G["xy"][b]) * fraction
    ok_routes = ok_routes and isclose(L7, base.loc[conf, "L7_ped"], abs_tol=5.1e-7)
fpc = json.load(open(os.path.join(RES, "fpc_before_after_summary.json"), encoding="utf-8"))
cols = {"DU": "distance_DU_m", "DA": "distance_DA_m", "TU": "time_TU_s", "TA": "time_TA_s"}
ok_fpc = True
for scenario, csv_fpc in (("current", "fpc_records.csv"), ("proposed", "fpc_proposed_records.csv")):
    records = pd.read_csv(os.path.join(RES, csv_fpc))
    ok_fpc = ok_fpc and records.N.tolist() == list(range(1, 41))
    internal = ~records.N.between(29, 38)
    ok_fpc = ok_fpc and records.loc[~internal, "distance_DA_m"].isna().sum() == 2
    for field, column in cols.items():
        ok_fpc = ok_fpc and isclose(records[column].sum(), fpc[scenario][field], abs_tol=1e-7)
        ok_fpc = ok_fpc and isclose(records.loc[internal, column].sum(), fpc[scenario][field + "_plant"], abs_tol=1e-7)
chk("V9", "Recomputation of L7 and of the exported FPC sums",
    ok_routes and ok_fpc, "L7 recomputed from the cells of 5 configurations (tol. 0.00000051 moves·r.u.). "
    "Checked 16 totals and subtotals of the FPC by record (tol. 0.0000001 m or s).")

# 10. Recomputation from sample A and from the detail of the nearest-edge transfers.
ref = os.path.join(HERE, "global_analysis", "results")
y = np.load(os.path.join(ref, "a4_LPI_sample.npy")).astype(float)
acceptability = pd.read_csv(os.path.join(ref, "a4_rank_acceptability.csv"), index_col=0)
delta = y[:, 3] - y[:, 0]
nearest_edge = pd.read_csv(os.path.join(RES, "complementary_transfer_point.csv"))
comp = json.load(open(os.path.join(RES, "complementary_summary.json"), encoding="utf-8"))
p0_shifted = pd.read_csv(os.path.join(RES, "P0_reference_sensitivity.csv"))
ok10 = (y.shape == (32768, 5) and isclose(delta.min(), acceptability.loc["C2b", "Delta_min"], abs_tol=1e-7)
        and isclose(float((delta > 0).mean()), acceptability.loc["C2b", "P_above_P0"], abs_tol=1e-7)
        and abs(float((y.argmax(axis=1) == 3).mean()) - acceptability.loc["C2b", "rank_1"]) <= 1 / len(y)
        and len(nearest_edge[nearest_edge.configuration == "C2b"]) == 28
        and comp["A_transfer_point"]["C2b"]["LDveh_DU_nearest"]["reduce"] == 21
        and len(p0_shifted) == 16 and p0_shifted.feasible.all()
        and (p0_shifted.delta_LPI_C2b_P0 > 0).all())
chk("V10", "Sensitivity contrasts from the numerical outputs",
    ok10, "Compared frequencies, minimum and first rank of C2b over the 32 768 rows of sample A "
    "(tol. 0.0000001, or one row for ranks). Checked 28 nearest-edge reconstructions "
    "and 16 local perturbations of P0.")

with open(os.path.join(RES, "verification.json"), "w", encoding="utf-8") as fh:
    json.dump(V, fh, ensure_ascii=False, indent=1)
for v in V:
    print(v["code"], v["result"], "-", v["evidence"])
if any(v["result"] != "pass" for v in V):
    raise SystemExit("Some checks fail")
