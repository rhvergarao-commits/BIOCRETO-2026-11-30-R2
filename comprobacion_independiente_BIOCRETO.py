# -*- coding: utf-8 -*-
"""Recalculo independiente (no importa modelo_corelap_BIOCRETO.py).
Recalcula desde las celdas exportadas: fronteras, Ifo, Ifs, Ifs*, IDL en los 1260 escenarios de evaluacion
y las distancias vehiculares con scipy.sparse.csgraph. Compara con los CSV exportados."""
import json, itertools, math, os, sys
import numpy as np, pandas as pd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
SAL = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
G = json.load(open(os.path.join(SAL, "resultados/geometria_y_distribuciones.json")))
P = json.load(open(os.path.join(SAL, "parametros_BIOCRETO.json")))
xy = np.array(G["xy"]); ij = [tuple(x) for x in G["ij"]]; idx = {c: k for k, c in enumerate(ij)}; h = G["h"]
pares = list(itertools.combinations(range(1, 9), 2))
M0 = {tuple(int(x) for x in k.split("-")): v for k, v in P["matriz_relacional_partida_M0"]["pares"].items()}
MR = dict(M0)
for k, v in P["revision_tecnica_MR"]["cambios"].items():
    MR[tuple(int(x) for x in k.split("-"))] = v["a"]
def front(lab):
    F = {p: 0 for p in pares}
    for (i, j), k in idx.items():
        for d in ((1, 0), (0, 1)):
            o = idx.get((i + d[0], j + d[1]))
            if o is not None and lab[o] != lab[k]:
                F[tuple(sorted((lab[k], lab[o])))] += 1
    return F
se = pd.read_csv(os.path.join(SAL, "resultados/sensibilidad_evaluacion.csv"))
maxdif = 0; n = 0
for cfg, lab in G["distribuciones"].items():
    F = front(lab)
    Fx = np.array(G["fronteras"][cfg])
    assert all(F[p] == Fx[p[0]][p[1]] for p in pares), cfg
    for _, r in se[se.configuracion == cfg].iterrows():
        M = M0 if r.matriz == "M0" else MR
        R = P["escalas"]["R_IDL"][r.R]; T = P["flujos_por_pedido"][r.intensidad]
        X = {p: int(F[p] >= r.adyacencia_min_aristas) for p in pares}
        t = {p: T.get(f"{p[0]}-{p[1]}", 0) for p in pares}; w = {p: R[M[p]] for p in pares}
        ifo = 100 * sum(t[p] * X[p] for p in pares) / sum(t.values())
        S = sum(w[p] * X[p] for p in pares)
        ifs = 100 * S / sum(w.values())
        smax = sum(v for v in w.values() if v > 0); smin = sum(v for v in w.values() if v < 0)
        ifsn = 100 * (S - smin) / (smax - smin)
        io = (r.alpha * ifo + (1 - r.alpha) * ifs) / 100; inn = (r.alpha * ifo + (1 - r.alpha) * ifsn) / 100
        for a, b in ((ifo, r.Ifo), (ifs, r.Ifs_orig), (ifsn, r.Ifs_norm), (io, r.IDL_orig), (inn, r.IDL_norm)):
            maxdif = max(maxdif, abs(a - b))
        n += 1
print(f"indices: {n} escenarios recalculados; diferencia maxima {maxdif:.2e}")
# rutas vehiculares
base = pd.read_csv(os.path.join(SAL, "resultados_BIOCRETO.csv")).set_index("configuracion")
acc = int(np.argmin(np.hypot(xy[:, 0] - P["geometria"]["acceso_rel"][0], xy[:, 1] - P["geometria"]["acceso_rel"][1])))
def tp(lab, a):
    c = np.where(lab == a)[0]; m = xy[c].mean(axis=0)
    return int(c[np.argmin(np.hypot(xy[c, 0] - m[0], xy[c, 1] - m[1]))])
def dist(lab, perm, s, d):
    rows, cols, w = [], [], []
    for (i, j), k in idx.items():
        if not perm[k]: continue
        for di, dj in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            o = idx.get((i + di, j + dj))
            if o is not None and perm[o]: rows.append(k); cols.append(o); w.append(h)
        for di, dj in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            o = idx.get((i + di, j + dj)); o1 = idx.get((i + di, j)); o2 = idx.get((i, j + dj))
            if o is not None and perm[o] and o1 is not None and o2 is not None and perm[o1] and perm[o2]:
                rows.append(k); cols.append(o); w.append(h * math.sqrt(2))
    A = coo_matrix((w, (rows, cols)), shape=(len(xy), len(xy))).tocsr()
    return dijkstra(A, indices=s)[d]
md = 0
for cfg, lab in G["distribuciones"].items():
    lab = np.array(lab)
    if not base.loc[cfg, "factible"]: continue
    p = np.isin(lab, [3, 7]); p[acc] = True
    d3 = dist(lab, p, acc, tp(lab, 3))
    p = np.isin(lab, [3, 7, 1, 2]); p[acc] = True
    d12 = dist(lab, p, tp(lab, 1), tp(lab, 2))
    ld = 3 * d3 + 14 * d12; lda = 3 * d3 + 2 * d12
    for a, b in ((d3, base.loc[cfg, "d_acceso_3"]), (d12, base.loc[cfg, "d_cargador_1_2"]), (ld, base.loc[cfg, "LD_veh_DU"]), (lda, base.loc[cfg, "LD_veh_DA"])):
        md = max(md, abs(a - b))
    print(cfg, round(d3, 2), round(d12, 2), round(ld, 2), round(lda, 2))
print(f"rutas vehiculares: diferencia maxima {md:.2e}")
