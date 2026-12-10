# Carga-distancia vehicular con dos definiciones de punto de transferencia:
#  (c) centroide, como en el articulo;  (f) frente mas cercano: ruta vehicular minima entre CUALQUIER celda de 1 y
#  CUALQUIER celda de 2 (frente de carga del acopio -> tolva) y del acceso a la celda mas cercana de 3.
# Se regeneran las 28 reconstrucciones. Ejecutar desde una COPIA de salida_BIOCRETO.
import sys, os, math, itertools, json, numpy as np
sys.path.insert(0, os.getcwd())
import modelo_corelap_BIOCRETO as m
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra

def grafo(R, perm):
    u, v, w = [], [], []
    for c in range(R.n):
        if not perm[c]: continue
        for d in R.nb4[c]:
            if perm[d] and c < d: u.append(c); v.append(d); w.append(R.h)
        for d, o1, o2 in R.nb8[c]:
            if perm[d] and perm[o1] and perm[o2] and c < d: u.append(c); v.append(d); w.append(R.h * math.sqrt(2))
    return coo_matrix((w, (u, v)), shape=(R.n, R.n))

def d_frente(R, lab, origen, destino_area, perm):
    g = grafo(R, perm)
    D = dijkstra(g, directed=False, indices=origen, min_only=True)
    return float(np.min(D[lab == destino_area]))

def metr(R, lab):
    acc = R.celda_mas_cercana(m.P["geometria"]["acceso_rel"])
    p12 = np.isin(lab, [1, 2, 3, 7]); p12[acc] = True
    p3 = np.isin(lab, [3, 7]); p3[acc] = True
    f12 = d_frente(R, lab, np.where(lab == 1)[0], 2, p12)
    f3 = d_frente(R, lab, [acc], 3, p3)
    return f12, f3

filas = []
for hh, geo, pr, mt in itertools.product([2.5, 3.0, 2.0], ["G-base", "G-patio", "G-acopio"], ["exp5", "lin4"], ["M0", "MR"]):
    if hh == 2.0 and geo != "G-base": continue
    R, obj, rr = m.ejecutar_configuracion(hh, geo, pr, mt, 1)
    for k, v in rr.items():
        if v["lab"] is None or not v["factible"] or k == "C3b": continue
        f12, f3 = metr(R, v["lab"])
        e = v["esp"]
        filas.append(dict(h=hh, geo=geo, pr=pr, mt=mt, conf=k, c12=e["d_cargador_1_2"], c3=e["d_acceso_3"],
                          LDc=e["LD_veh_DU"], f12=f12, f3=f3, LDf=3 * f3 + 14 * f12, LDfA=3 * f3 + 2 * f12, LDcA=e["LD_veh_DA"]))
import pandas as pd
d = pd.DataFrame(filas)
d.to_csv("/home/user/aud/auditoria/salida/ldveh_centroide_vs_frente.csv", index=False)
base = d[(d.h == 2.5) & (d.geo == "G-base") & (d.pr == "exp5") & (d.mt == "M0")].set_index("conf")
p0 = base.loc["P0"]
print("ESCENARIO BASE")
print(base[["c12", "f12", "c3", "f3", "LDc", "LDf", "LDcA", "LDfA"]].round(2))
for c in base.index:
    print(c, "dLDveh D-U centroide %.1f %%  frente %.1f %% | D-A centroide %.1f %% frente %.1f %%" % (
        100 * (base.loc[c, "LDc"] / p0.LDc - 1), 100 * (base.loc[c, "LDf"] / p0.LDf - 1),
        100 * (base.loc[c, "LDcA"] / p0.LDcA - 1), 100 * (base.loc[c, "LDfA"] / p0.LDfA - 1)))
k = ["h", "geo", "pr", "mt"]
P0 = d[d.conf == "P0"].set_index(k)
print("RECONSTRUCCIONES (mediana y rango del cambio % con frente)")
for c in ["C1a", "C1b", "C2a", "C2b", "C3a"]:
    g = d[d.conf == c].set_index(k); b = P0.loc[g.index]
    x = 100 * (g.LDf / b.LDf - 1); y = 100 * (g.LDc / b.LDc - 1)
    print(c, len(g), "frente: med %.1f min %.1f max %.1f  n<0 %d | centroide med %.1f" % (x.median(), x.min(), x.max(), (x < 0).sum(), y.median()))
