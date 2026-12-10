# -*- coding: utf-8 -*-
"""Sensibilidad de definiciones del modelo (revision del 17/11/2026).
Ejecutar despues de modelo_corelap_BIOCRETO.py:  python analisis_complementarios_BIOCRETO.py
Escribe resultados/complementarios_*.csv y resultados/complementarios_resumen.json.

  A. Punto de transferencia vehicular: centroide (base) frente a frente mas cercano (ruta minima entre
     cualquier celda de 1 y cualquiera de 2, y del acceso a la celda mas cercana de 3), en el escenario base
     y en las 28 reconstrucciones.
  B. Regla de adyacencia con tolerancia: dos areas son adyacentes si alguna pareja de celdas tiene sus centros
     a una distancia <= tolerancia (2.5 u.r. = arista compartida; 3.6 u.r. incluye el contacto en esquina).
  C. Penalizacion peatonal del area 7 (1, 1.5, 2, 3 y 5).
  D. Intensidad temporal del cargador con la actividad 8 incluida (TM 1-2 = 1680 s en T-U y 240 s en T-A).
  E. Correspondencia semantica de la escala R (A 10, E 7.5, I 5, O 2, U 0, X -10) en las 60 combinaciones de
     alpha, intensidad, matriz y regla de adyacencia.
  F. Escala de colocacion en potencias de 4 (A 64, E 16, I 4, O 1, U 0, X -1024) en la geometria base.
No cambia ningun resultado del escenario base del articulo.
"""
import copy, itertools, json, math, os
import numpy as np, pandas as pd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra as sp_dijkstra
from scipy.spatial import cKDTree
import modelo_corelap_BIOCRETO as M

AQUI = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(AQUI, "resultados")
P = M.P
CONF = ["P0", "C1a", "C2a", "C2b", "C3a"]
PARES = [(i, j) for i in M.AREAS for j in M.AREAS if i < j]
BASE = dict(alpha=0.5, R="PG10", intensidad="F-DU", matriz="M0", k=1)


def grafo(R, perm):
    u, v, w = [], [], []
    for c in range(R.n):
        if not perm[c]:
            continue
        for d in R.nb4[c]:
            if perm[d] and c < d:
                u.append(c); v.append(d); w.append(R.h)
        for d, o1, o2 in R.nb8[c]:
            if perm[d] and perm[o1] and perm[o2] and c < d:
                u.append(c); v.append(d); w.append(R.h * math.sqrt(2))
    return coo_matrix((w, (u, v)), shape=(R.n, R.n))


def frente(R, lab):
    acc = R.celda_mas_cercana(P["geometria"]["acceso_rel"])
    p12 = np.isin(lab, [1, 2, 3, 7]); p12[acc] = True
    p3 = np.isin(lab, [3, 7]); p3[acc] = True
    d12 = sp_dijkstra(grafo(R, p12), directed=False, indices=np.where(lab == 1)[0], min_only=True)
    d3 = sp_dijkstra(grafo(R, p3), directed=False, indices=[acc], min_only=True)
    return float(d12[lab == 2].min()), float(d3[lab == 3].min())


def fronteras_tol(R, lab, tol):
    F = np.zeros((9, 9), dtype=int)
    for i, j in PARES:
        a, b = R.xy[lab == i], R.xy[lab == j]
        d, _ = cKDTree(b).query(a, k=1, distance_upper_bound=tol + 1e-9)
        F[i, j] = F[j, i] = int(np.isfinite(d).sum() > 0)
    return F


def ev(F, mat="M0", R="PG10", it="F-DU", alpha=0.5, k=1, R_esc=None, intens=None):
    return M.evaluar(F, None, M.matriz(mat), R_esc or P["escalas"]["R_IDL"][R], intens or P["flujos_por_pedido"][it], alpha, k)


def main():
    out = {}
    # ---------------- A. punto de transferencia en las 28 reconstrucciones
    filas = []
    for hh, geo, pr, mt in itertools.product([2.5, 3.0, 2.0], ["G-base", "G-patio", "G-acopio"], ["exp5", "lin4"], ["M0", "MR"]):
        if hh == 2.0 and geo != "G-base":
            continue
        R, obj, rr = M.ejecutar_configuracion(hh, geo, pr, mt, 1)
        for k in CONF + ["C1b"]:
            v = rr[k]
            if v["lab"] is None or not v["factible"]:
                continue
            f12, f3 = frente(R, v["lab"])
            e = v["esp"]
            filas.append(dict(lado_celda=hh, geometria=geo, PR=pr, matriz_construccion=mt, configuracion=k,
                              d12_centroide=e["d_cargador_1_2"], d3_centroide=e["d_acceso_3"], d12_frente=f12, d3_frente=f3,
                              LDveh_DU_centroide=e["LD_veh_DU"], LDveh_DA_centroide=e["LD_veh_DA"],
                              LDveh_DU_frente=3 * f3 + 14 * f12, LDveh_DA_frente=3 * f3 + 2 * f12))
        if (hh, geo, pr, mt) == (2.5, "G-base", "exp5", "M0"):
            Rb, rrb = R, rr
    A = pd.DataFrame(filas)
    A.to_csv(os.path.join(RES, "complementarios_punto_transferencia.csv"), index=False)
    key = ["lado_celda", "geometria", "PR", "matriz_construccion"]
    p0 = A[A.configuracion == "P0"].set_index(key)
    resA = {}
    for c in ["C1a", "C2a", "C2b", "C3a"]:
        g = A[A.configuracion == c].set_index(key)
        b = p0.loc[g.index]
        r = {}
        for col in ["LDveh_DU_centroide", "LDveh_DA_centroide", "LDveh_DU_frente", "LDveh_DA_frente"]:
            x = 100 * (g[col] / b[col] - 1)
            r[col] = dict(n=int(len(x)), mediana=round(float(x.median()), 1), min=round(float(x.min()), 1),
                          max=round(float(x.max()), 1), reduce=int((x < 0).sum()))
        resA[c] = r
    bA = A[(A.lado_celda == 2.5) & (A.geometria == "G-base") & (A.PR == "exp5") & (A.matriz_construccion == "M0")].set_index("configuracion")
    resA["base"] = {c: {k: round(float(bA.loc[c, k]), 2) for k in bA.columns if k not in key} for c in bA.index}
    for c in bA.index:
        for col in ["LDveh_DU_centroide", "LDveh_DA_centroide", "LDveh_DU_frente", "LDveh_DA_frente"]:
            resA["base"][c]["cambio_" + col] = round(100 * (bA.loc[c, col] / bA.loc["P0", col] - 1), 1)
    out["A_punto_transferencia"] = resA
    # ---------------- B. tolerancia de adyacencia (escenario base)
    filB = []
    for tol in [2.5, 3.6, 5.0, 7.5, 10.0]:
        for c in CONF:
            F = fronteras_tol(Rb, rrb[c]["lab"], tol)
            e = ev(F)
            filB.append(dict(tolerancia_ur=tol, configuracion=c, IDL_norm=round(e["IDL_norm"], 4), IDL_orig=round(e["IDL_orig"], 4),
                             A_cumplidas=e["A_cumplidas"], X_presentes=e["X_presentes"],
                             pares_adyacentes=int(sum(F[i, j] for i, j in PARES))))
    B = pd.DataFrame(filB); B.to_csv(os.path.join(RES, "complementarios_adyacencia_tolerancia.csv"), index=False)
    out["B_adyacencia_tolerancia"] = {f"{t}": {r.configuracion: [r.IDL_norm, r.A_cumplidas, r.X_presentes] for r in B[B.tolerancia_ur == t].itertuples()}
                                      for t in B.tolerancia_ur.unique()}
    # ---------------- C. penalizacion peatonal
    filC = []
    orig = P["rutas"]["penalizacion_peaton_en_area7"]
    for pen in [1.0, 1.5, 2.0, 3.0, 5.0]:
        P["rutas"]["penalizacion_peaton_en_area7"] = pen
        for c in CONF:
            e = M.metricas_espaciales(M.rutas(Rb, rrb[c]["lab"]))
            filC.append(dict(penalizacion=pen, configuracion=c, LD_ped=round(e["LD_ped"], 2), L7_ped=round(e["L7_ped"], 2),
                             entradas7=e["cruces_ped"], evac_cruzan7=e["evac_rutas_que_cruzan_7"]))
    P["rutas"]["penalizacion_peaton_en_area7"] = orig
    C = pd.DataFrame(filC); C.to_csv(os.path.join(RES, "complementarios_penalizacion_peatonal.csv"), index=False)
    out["C_penalizacion_peatonal"] = {c: {"L7_min": float(C[C.configuracion == c].L7_ped.min()), "L7_max": float(C[C.configuracion == c].L7_ped.max()),
                                          "entradas": sorted(set(C[C.configuracion == c].entradas7))} for c in CONF}
    # ---------------- D, E. intensidad con act. 8 y escala semantica
    Rsem = {"A": 10, "E": 7.5, "I": 5, "O": 2, "U": 0, "X": -10}
    filD, filE = [], []
    for c in CONF:
        F = rrb[c]["F"]
        for nombre, base_it, v12 in (("TM-TU", "TM-TU", 1680), ("TM-TA", "TM-TA", 240)):
            it = dict(P["flujos_por_pedido"][base_it]); it["1-2"] = v12
            filD.append(dict(configuracion=c, intensidad=nombre, IDL_norm_sin_act8=round(ev(F, it=base_it)["IDL_norm"], 4),
                             IDL_norm_con_act8=round(ev(F, intens=it)["IDL_norm"], 4)))
        for al, it, mt, k in itertools.product([0.25, 0.5, 0.75], ["F-DU", "F-DA", "TM-TU", "TM-TA", "F-DU-S"], ["M0", "MR"], [1, 2]):
            e = ev(F, mat=mt, it=it, alpha=al, k=k, R_esc=Rsem)
            filE.append(dict(configuracion=c, alpha=al, intensidad=it, matriz=mt, k=k, IDL_norm=e["IDL_norm"], IDL_orig=e["IDL_orig"]))
    D = pd.DataFrame(filD); D.to_csv(os.path.join(RES, "complementarios_intensidad_actividad8.csv"), index=False)
    E_ = pd.DataFrame(filE); E_.to_csv(os.path.join(RES, "complementarios_escala_semantica.csv"), index=False)
    out["D_intensidad_actividad8"] = {f"{r.configuracion} {r.intensidad}": [r.IDL_norm_sin_act8, r.IDL_norm_con_act8] for r in D.itertuples()}
    piv = E_.pivot_table(index=["alpha", "intensidad", "matriz", "k"], columns="configuracion", values="IDL_norm")
    base_sem = piv.loc[(0.5, "F-DU", "M0", 1)]
    orden_base = list(base_sem.sort_values(ascending=False).index)
    out["E_escala_semantica"] = dict(
        combinaciones=int(len(piv)),
        base_IDL_norm={c: round(float(base_sem[c]), 3) for c in CONF},
        base_IDL_orig={c: round(float(E_[(E_.configuracion == c) & (E_.alpha == 0.5) & (E_.intensidad == "F-DU") & (E_.matriz == "M0") & (E_.k == 1)].IDL_orig.iloc[0]), 3) for c in CONF},
        orden_base=orden_base,
        alternativas_superan_P0=int(sum((piv[["C1a", "C2a", "C2b", "C3a"]].gt(piv["P0"], axis=0)).all(axis=1))),
        C2b_primera=int((piv.idxmax(axis=1) == "C2b").sum()),
        P0_ultima=int((piv.idxmin(axis=1) == "P0").sum()))
    # ---------------- F. escala de colocacion en potencias de 4
    P["escalas"]["PR_colocacion"]["pot4"] = {"A": 64, "E": 16, "I": 4, "O": 1, "U": 0, "X": -1024}
    R4, obj4, rr4 = M.ejecutar_configuracion(2.5, "G-base", "pot4", "M0", 1)
    resF = {}
    for c in ["C1a", "C1b", "C2a", "C2b", "C3a"]:
        v = rr4[c]
        d = dict(factible=bool(v.get("factible", False)))
        if v["lab"] is not None:
            d["celdas_distintas_de_exp5"] = int((v["lab"] != rrb[c]["lab"]).sum()) if rrb[c]["lab"] is not None else None
            if v.get("factible"):
                e = ev(v["F"])
                d.update(IDL_norm=round(e["IDL_norm"], 3), A=e["A_cumplidas"], X=e["X_presentes"])
        resF[c] = d
    out["F_PR_potencias_de_4"] = resF
    with open(os.path.join(RES, "complementarios_resumen.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
