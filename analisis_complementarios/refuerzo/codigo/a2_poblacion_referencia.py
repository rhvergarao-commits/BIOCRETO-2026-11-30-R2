# -*- coding: utf-8 -*-
"""
A2. Poblaciones de referencia para situar las alternativas del articulo.

Familias (mismo problema, misma reticula base de 2.5 u.r., G-base, M0, pesos exp5):
  ENUM_RES : enumeracion EXHAUSTIVA de los 7! = 5040 ordenes de seleccion posibles para la
             variante con area 7 residual (familia C2), con la regla de colocacion de CORELAP.
  ENUM_ANC : enumeracion exhaustiva de los 4! = 24 ordenes con nucleo 1-2-3 fijo (familia C3).
  AZAR_RES : poblacion nula: orden al azar y colocacion valida al azar (sin puntaje), area 7
             residual y las mismas restricciones de construccion. N = 3000.
  AZAR_ANC : igual, con nucleo 1-2-3 fijo. N = 1000.
  MUES_BLK : muestra de 3000 de los 8! = 40320 ordenes de la variante clasica (area 7 como
             bloque, familia C1), con la regla de colocacion de CORELAP.

Uso:  python a2_poblacion_referencia.py        (unos 15 min con 4 procesos; reanudable por trozos)
"""
import hashlib
import os
import itertools
import multiprocessing as mp
import time

import numpy as np
import pandas as pd

import nucleo as nu
from nucleo import mb

M0 = mb.matriz("M0")
COLS = ["H2_asignacion_completa_sin_solape", "H3_areas_contiguas", "H4_area7_contiene_acceso",
        "H5_area7_sirve_a_1_y_3", "H6_carga_2_3_contigua", "H7_rutas_vehiculares_conectadas",
        "H8_evacuacion_8_a_acceso_sin_cruzar_produccion", "H9_rutas_peatonales_y_evacuacion_conectadas",
        "factible", "Ifo", "Ifs_norm", "Ifs_orig", "IDL_norm", "IDL_orig", "A_cumplidas", "X_presentes",
        "LD_veh_DU", "LD_veh_DA", "LD_ped", "L7_ped", "cruces_ped", "evac_rutas_que_cruzan_7",
        "d_8_acceso", "RD", "TD", "dF_1_2", "dF_acc_3", "LDF_DU", "frontera_5_7", "frontera_7_8", "adyacencias"]


def tarea(arg):
    familia, idx, orden, semilla = arg
    R, obj, lab0 = nu.base()
    rng = np.random.default_rng(semilla) if semilla is not None else None
    if familia == "ENUM_RES":
        lab = nu.construir(R, obj, M0, orden)
    elif familia == "ENUM_ANC":
        lab = nu.construir(R, obj, M0, orden, anclas=(1, 2, 3), partida=lab0)
    elif familia == "MUES_BLK":
        lab = nu.construir(R, obj, M0, orden, modo7="bloque")
    elif familia == "AZAR_RES":
        orden = [int(x) for x in rng.permutation([1, 2, 3, 4, 5, 6, 8])]
        lab = nu.construir(R, obj, M0, orden, colocacion="azar", rng=rng)
    elif familia == "AZAR_ANC":
        orden = [int(x) for x in rng.permutation([4, 5, 6, 8])]
        lab = nu.construir(R, obj, M0, orden, anclas=(1, 2, 3), partida=lab0, colocacion="azar", rng=rng)
    fila = dict(familia=familia, idx=idx, orden="-".join(map(str, orden)), construida=lab is not None)
    if lab is None:
        return fila, None
    try:
        ind = nu.indicadores(R, lab, obj)
    except Exception as exc:                      # rutas inexistentes en configuraciones no factibles
        ind = dict(factible=False, error=type(exc).__name__)
        ind.update({k: v for k, v in nu.indicadores(R, lab, obj, con_rutas=False).items()})
    fila.update({k: ind.get(k) for k in COLS})
    fila["huella"] = hashlib.md5(lab.astype(np.uint8).tobytes()).hexdigest()[:12]
    return fila, lab.astype(np.uint8)


DEST = os.path.join(nu.OUT, "a2_trozos")      # resultados parciales (permite reanudar)


def main():
    import os
    os.makedirs(DEST, exist_ok=True)
    t0 = time.time()
    rng = np.random.default_rng(nu.SEMILLA_GLOBAL)
    tareas = []
    for i, o in enumerate(itertools.permutations([1, 2, 3, 4, 5, 6, 8])):
        tareas.append(("ENUM_RES", i, list(o), None))
    for i, o in enumerate(itertools.permutations([4, 5, 6, 8])):
        tareas.append(("ENUM_ANC", i, list(o), None))
    for i in range(3000):
        tareas.append(("AZAR_RES", i, None, int(rng.integers(2**31))))
    for i in range(1000):
        tareas.append(("AZAR_ANC", i, None, int(rng.integers(2**31))))
    for i in range(3000):
        tareas.append(("MUES_BLK", i, [int(x) for x in rng.permutation(nu.AREAS)], None))
    TROZO = 400
    with mp.Pool(4) as pool:
        for t in range(0, len(tareas), TROZO):
            f_csv = f"{DEST}/trozo_{t // TROZO:03d}.csv"
            if os.path.exists(f_csv):
                continue
            filas, labs = [], {}
            for fila, lab in pool.imap(tarea, tareas[t:t + TROZO], chunksize=10):
                filas.append(fila)
                if lab is not None and fila["familia"] in ("ENUM_RES", "ENUM_ANC"):
                    labs[f'{fila["familia"]}_{fila["idx"]}'] = lab
            if labs:
                np.savez_compressed(f"{DEST}/trozo_{t // TROZO:03d}.npz", **labs)
            pd.DataFrame(filas).to_csv(f_csv + ".tmp", index=False)
            os.replace(f_csv + ".tmp", f_csv)
            print(t + TROZO, len(tareas), round(time.time() - t0), flush=True)
    import glob
    df = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(DEST + "/trozo_*.csv"))])
    df.to_csv(nu.OUT + "/a2_poblacion.csv", index=False)
    labs = {}
    for f in sorted(glob.glob(DEST + "/trozo_*.npz")):
        z = np.load(f)
        labs.update({k: z[k] for k in z.files})
    np.savez_compressed(nu.OUT + "/a2_distribuciones_enumeradas.npz", **labs)
    print("listo", len(df), round(time.time() - t0), "s")


if __name__ == "__main__":
    main()
