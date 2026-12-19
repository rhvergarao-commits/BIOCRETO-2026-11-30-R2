# -*- coding: utf-8 -*-
"""
A2. Reference populations used to situate the alternatives of the article.

Families (same problem, same base grid of 2.5 r.u., G-base, M0, exp5 weights):
  ENUM_RES : EXHAUSTIVE enumeration of the 7! = 5040 possible selection orders of the
             variant with residual area 7 (family C2), with the CORELAP placement rule.
  ENUM_ANC : exhaustive enumeration of the 4! = 24 orders with fixed core 1-2-3 (family C3).
  RAND_RES : null population: random order and random valid placement (no rating), residual
             area 7 and the same construction constraints. N = 3000.
  RAND_ANC : same, with fixed core 1-2-3. N = 1000.
  SAMP_BLK : sample of 3000 of the 8! = 40320 orders of the classic variant (area 7 as a
             block, family C1), with the CORELAP placement rule.

Usage:  python a2_reference_population.py     (about 15 min with 4 processes; resumable by chunks)
"""
import hashlib
import os
import itertools
import multiprocessing as mp
import time

import numpy as np
import pandas as pd

import core as co
from core import mb

M0 = mb.matrix("M0")
COLS = ["H2_complete_assignment_no_overlap", "H3_connected_areas", "H4_area7_contains_entrance",
        "H5_area7_serves_1_and_3", "H6_areas_2_3_contiguous", "H7_vehicle_routes_connected",
        "H8_evacuation_8_to_entrance_without_crossing_production", "H9_pedestrian_and_evacuation_routes_connected",
        "feasible", "Ifo", "Ifs_norm", "Ifs_orig", "LPI_norm", "LPI_orig", "A_satisfied", "X_present",
        "LD_veh_DU", "LD_veh_DA", "LD_ped", "L7_ped", "crossings_ped", "evac_routes_crossing_7",
        "d_8_entrance", "RD", "TD", "dF_1_2", "dF_entrance_3", "LDF_DU", "shared_edges_5_7", "shared_edges_7_8", "adjacencies"]


def task(arg):
    family, idx, order, seed = arg
    R, obj, lab0 = co.base()
    rng = np.random.default_rng(seed) if seed is not None else None
    if family == "ENUM_RES":
        lab = co.build(R, obj, M0, order)
    elif family == "ENUM_ANC":
        lab = co.build(R, obj, M0, order, anchors=(1, 2, 3), baseline=lab0)
    elif family == "SAMP_BLK":
        lab = co.build(R, obj, M0, order, mode7="block")
    elif family == "RAND_RES":
        order = [int(x) for x in rng.permutation([1, 2, 3, 4, 5, 6, 8])]
        lab = co.build(R, obj, M0, order, placement="random", rng=rng)
    elif family == "RAND_ANC":
        order = [int(x) for x in rng.permutation([4, 5, 6, 8])]
        lab = co.build(R, obj, M0, order, anchors=(1, 2, 3), baseline=lab0, placement="random", rng=rng)
    row = dict(family=family, idx=idx, order="-".join(map(str, order)), built=lab is not None)
    if lab is None:
        return row, None
    try:
        ind = co.indicators(R, lab, obj)
    except Exception as exc:                      # missing routes in infeasible configurations
        ind = dict(feasible=False, error=type(exc).__name__)
        ind.update({k: v for k, v in co.indicators(R, lab, obj, with_routes=False).items()})
    row.update({k: ind.get(k) for k in COLS})
    row["fingerprint"] = hashlib.md5(lab.astype(np.uint8).tobytes()).hexdigest()[:12]
    return row, lab.astype(np.uint8)


DEST = os.path.join(co.OUT, "a2_chunks")      # partial results (allow resuming)


def main():
    import os
    os.makedirs(DEST, exist_ok=True)
    t0 = time.time()
    rng = np.random.default_rng(co.GLOBAL_SEED)
    tasks = []
    for i, o in enumerate(itertools.permutations([1, 2, 3, 4, 5, 6, 8])):
        tasks.append(("ENUM_RES", i, list(o), None))
    for i, o in enumerate(itertools.permutations([4, 5, 6, 8])):
        tasks.append(("ENUM_ANC", i, list(o), None))
    for i in range(3000):
        tasks.append(("RAND_RES", i, None, int(rng.integers(2**31))))
    for i in range(1000):
        tasks.append(("RAND_ANC", i, None, int(rng.integers(2**31))))
    for i in range(3000):
        tasks.append(("SAMP_BLK", i, [int(x) for x in rng.permutation(co.AREAS)], None))
    CHUNK = 400
    with mp.Pool(4) as pool:
        for t in range(0, len(tasks), CHUNK):
            f_csv = f"{DEST}/chunk_{t // CHUNK:03d}.csv"
            if os.path.exists(f_csv):
                continue
            rows, labs = [], {}
            for row, lab in pool.imap(task, tasks[t:t + CHUNK], chunksize=10):
                rows.append(row)
                if lab is not None and row["family"] in ("ENUM_RES", "ENUM_ANC"):
                    labs[f'{row["family"]}_{row["idx"]}'] = lab
            if labs:
                np.savez_compressed(f"{DEST}/chunk_{t // CHUNK:03d}.npz", **labs)
            pd.DataFrame(rows).to_csv(f_csv + ".tmp", index=False)
            os.replace(f_csv + ".tmp", f_csv)
            print(t + CHUNK, len(tasks), round(time.time() - t0), flush=True)
    import glob
    df = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(DEST + "/chunk_*.csv"))])
    df.to_csv(co.OUT + "/a2_population.csv", index=False)
    labs = {}
    for f in sorted(glob.glob(DEST + "/chunk_*.npz")):
        z = np.load(f)
        labs.update({k: z[k] for k in z.files})
    np.savez_compressed(co.OUT + "/a2_enumerated_layouts.npz", **labs)
    print("done", len(df), round(time.time() - t0), "s")


if __name__ == "__main__":
    main()
