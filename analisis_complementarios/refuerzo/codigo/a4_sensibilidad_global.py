# -*- coding: utf-8 -*-
"""
A4. Sensibilidad global e incertidumbre de la evaluacion (distribuciones fijas del articulo).

Sustituye la rejilla de 180 combinaciones por un muestreo continuo de todos los parametros de
evaluacion a la vez y estima:
  (a) probabilidad de que cada alternativa supere a P0 y probabilidades de rango (SMAA, indices
      de aceptabilidad de rango; Lahdelma y Salminen, 2001);
  (b) indices de Sobol de primer orden y totales (estimadores de Saltelli 2010 y Jansen 1999)
      por grupos de factores, para la mejora DeltaIDL* = IDL*(C2b) - IDL*(P0) y para la
      diferencia IDL*(C2b) - IDL*(C3);
  (c) concordancia del ordenamiento en la rejilla original de 180 escenarios (W de Kendall).

Factores (grupos) y distribuciones supuestas (supuestos de simulacion, no datos de la planta):
  G1 alpha         ~ U(0.10, 0.90)
  G2 escala R      : r_O, r_I, r_E, r_A = cuatro U(0,1) ordenadas (O <= I <= E <= A), U = 0,
                     r_X ~ -U(0.2, 2) * r_A   (penalizacion entre 0.2 y 2 veces el peso de A).
                     Ifs* es invariante a la escala, por eso basta con pesos relativos.
  G3 intensidades  : T12 ~ U(2, 14) (entre las lecturas D-A y D-U del cargador); los otros cinco
                     pares de la Tabla 6 multiplicados por un factor lognormal(0, 0.5);
                     abastecimiento 1-7 y 2-7 ~ U(0, 2) cada uno.
  G4 matriz        : p ~ U(0, 0.30); cada par no-X sube o baja un nivel (A..U) con probabilidad p;
                     cada par X pasa a U con probabilidad p (perturbacion de la hipotesis M0).
  G5 adyacencia    : k_min = 1 o 2 aristas compartidas (equiprobable).
Uso: python a4_sensibilidad_global.py   (menos de 1 min)
"""
import json

import numpy as np
import pandas as pd

import nucleo as nu
from nucleo import mb

PARES = nu.PARES
NIV = ["A", "E", "I", "O", "U", "X"]
CONF = ["P0", "C1a", "C2a", "C2b", "C3"]
GRUPOS = {"alpha": 1, "R": 5, "T": 8, "M": 1 + 2 * 28, "adyacencia": 1}
NOMBRE_G = {"alpha": "Ponderacion alpha", "R": "Escala cualitativa R", "T": "Intensidades T",
            "M": "Perturbacion de la matriz M0", "adyacencia": "Regla de adyacencia"}
T_BASE = {(1, 2): 14, (2, 3): 1, (3, 7): 3, (2, 5): 1, (3, 5): 1, (3, 4): 2}


def fronteras():
    R, obj, d = nu.distribuciones_base()
    return {k: mb.fronteras(R, lab) for k, lab in d.items()}


def adyacencias(F):
    """X[c][k] -> vector 0/1 sobre los 28 pares, para k_min = 1 y 2."""
    return {c: {k: np.array([int(F[c][i, j] >= k) for i, j in PARES]) for k in (1, 2)} for c in CONF}


M0_NIV = np.array([NIV.index(mb.matriz("M0")[p]) for p in PARES])


def evaluar(U, X):
    """U: matriz (N, d) de uniformes en [0,1). Devuelve IDL* (N, 5) para las cinco configuraciones."""
    N = U.shape[0]
    c = 0
    alpha = 0.10 + 0.80 * U[:, c]; c += 1
    r = np.sort(U[:, c:c + 4], axis=1); c += 4             # r_O <= r_I <= r_E <= r_A
    rA = np.maximum(r[:, 3], 1e-9)
    rX = -(0.2 + 1.8 * U[:, c]) * rA                         # quinta columna del grupo R
    c += 1
    peso = np.zeros((N, 6))
    peso[:, 0], peso[:, 1], peso[:, 2], peso[:, 3], peso[:, 4], peso[:, 5] = r[:, 3], r[:, 2], r[:, 1], r[:, 0], 0, rX
    # intensidades
    T = np.zeros((N, 28))
    T[:, PARES.index((1, 2))] = 2 + 12 * U[:, c]; c += 1
    from scipy.stats import norm
    for p in [(2, 3), (3, 7), (2, 5), (3, 5), (3, 4)]:
        T[:, PARES.index(p)] = T_BASE[p] * np.exp(0.5 * norm.ppf(np.clip(U[:, c], 1e-12, 1 - 1e-12))); c += 1
    T[:, PARES.index((1, 7))] = 2 * U[:, c]; c += 1
    T[:, PARES.index((2, 7))] = 2 * U[:, c]; c += 1
    # matriz perturbada
    p = 0.30 * U[:, c]; c += 1
    salta = U[:, c:c + 28] < p[:, None]; c += 28
    sube = U[:, c:c + 28] < 0.5; c += 28
    niv = np.tile(M0_NIV, (N, 1))
    esX = niv == 5
    mov = np.where(sube, -1, 1)
    nuevo = np.clip(niv + mov, 0, 4)
    niv = np.where(salta & ~esX, nuevo, niv)
    niv = np.where(salta & esX, 4, niv)
    Rw = np.take_along_axis(peso, niv, axis=1)                # (N, 28)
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


def columnas_grupo():
    cols, c = {}, 0
    for g, n in GRUPOS.items():
        cols[g] = list(range(c, c + n))
        c += n
    return cols, c


def sobol(X, N=2 ** 15, semilla=nu.SEMILLA_GLOBAL):
    cols, d = columnas_grupo()
    rng = np.random.default_rng(semilla)
    A = rng.random((N, d))
    B = rng.random((N, d))
    yA, yB = evaluar(A, X), evaluar(B, X)
    salidas = {"DeltaIDL_C2b_P0": lambda y: y[:, 3] - y[:, 0],
               "DeltaIDL_C3_P0": lambda y: y[:, 4] - y[:, 0],
               "DeltaIDL_C2b_C3": lambda y: y[:, 3] - y[:, 4]}
    filas = []
    fA = {k: f(yA) for k, f in salidas.items()}
    fB = {k: f(yB) for k, f in salidas.items()}
    for g, cg in cols.items():
        AB = A.copy()
        AB[:, cg] = B[:, cg]
        yAB = evaluar(AB, X)
        for k, f in salidas.items():
            a, b, ab = fA[k], fB[k], f(yAB)
            V = np.var(np.r_[a, b])
            S1 = np.mean(b * (ab - a)) / V                       # Saltelli et al. (2010)
            ST = 0.5 * np.mean((a - ab) ** 2) / V                # Jansen (1999)
            filas.append(dict(salida=k, grupo=g, nombre=NOMBRE_G[g], S1=S1, ST=ST))
    # intervalos bootstrap (percentil 2.5-97.5) de los indices
    df = pd.DataFrame(filas)
    return df, yA


def bootstrap_sobol(X, N=2 ** 15, B=200, semilla=nu.SEMILLA_GLOBAL):
    cols, d = columnas_grupo()
    rng = np.random.default_rng(semilla)
    A = rng.random((N, d)); Bm = rng.random((N, d))
    yA, yB = evaluar(A, X), evaluar(Bm, X)
    f = lambda y: y[:, 3] - y[:, 0]
    res = []
    yABs = {}
    for g, cg in cols.items():
        AB = A.copy(); AB[:, cg] = Bm[:, cg]
        yABs[g] = f(evaluar(AB, X))
    a, b = f(yA), f(yB)
    for _ in range(B):
        i = rng.integers(0, N, N)
        V = np.var(np.r_[a[i], b[i]])
        for g in cols:
            ab = yABs[g][i]
            res.append(dict(grupo=g, S1=np.mean(b[i] * (ab - a[i])) / V, ST=0.5 * np.mean((a[i] - ab) ** 2) / V))
    r = pd.DataFrame(res).groupby("grupo").quantile([0.025, 0.975]).unstack()
    r.columns = [f"{a}_{'p2.5' if b == 0.025 else 'p97.5'}" for a, b in r.columns]
    return r


def kendall_W(rangos):
    """W de Kendall para una matriz (m jueces/escenarios x n objetos) de rangos (sin empates)."""
    m, n = rangos.shape
    Rj = rangos.sum(0)
    S = ((Rj - Rj.mean()) ** 2).sum()
    return 12 * S / (m ** 2 * (n ** 3 - n))


def main():
    F = fronteras()
    X = adyacencias(F)
    df_s, y = sobol(X)
    ci = bootstrap_sobol(X)
    df_s.to_csv(nu.OUT + "/a4_sobol.csv", index=False)
    ci.to_csv(nu.OUT + "/a4_sobol_IC_C2b_P0.csv")
    # SMAA: aceptabilidad de rango sobre la muestra A (N = 32768)
    rang = (-y).argsort(1).argsort(1) + 1                     # 1 = mayor IDL*
    acept = pd.DataFrame({c: [(rang[:, j] == r).mean() for r in range(1, 6)] for j, c in enumerate(CONF)},
                         index=[f"rango_{r}" for r in range(1, 6)]).T
    acept["P_supera_P0"] = [np.nan] + [(y[:, j] > y[:, 0]).mean() for j in range(1, 5)]
    acept["IDL_p05"] = np.percentile(y, 5, axis=0)
    acept["IDL_mediana"] = np.percentile(y, 50, axis=0)
    acept["IDL_p95"] = np.percentile(y, 95, axis=0)
    d = y[:, 1:] - y[:, [0]]
    acept["Delta_p05"] = [np.nan] + list(np.percentile(d, 5, axis=0))
    acept["Delta_mediana"] = [np.nan] + list(np.percentile(d, 50, axis=0))
    acept["Delta_min"] = [np.nan] + list(d.min(0))
    acept.to_csv(nu.OUT + "/a4_aceptabilidad_rango.csv")
    np.save(nu.OUT + "/a4_muestra_IDL.npy", y.astype(np.float32))
    # W de Kendall en la rejilla de 180 escenarios del articulo (IDL*)
    e = pd.read_csv(nu.AQUI + "/modelo_base/sensibilidad_evaluacion.csv")
    e = e[e.configuracion.isin(["P0", "C1a", "C2a", "C2b", "C3a"])]
    k = ["alpha", "R", "intensidad", "matriz", "adyacencia_min_aristas"]
    piv = e.pivot_table(index=k, columns="configuracion", values="IDL_norm")[["P0", "C1a", "C2a", "C2b", "C3a"]]
    rk = piv.rank(axis=1, ascending=False, method="average").values
    W = kendall_W(rk)
    # muestra continua: W sobre 32768 escenarios
    W_mc = kendall_W(rang.astype(float))
    res = dict(N_muestra=int(len(y)), W_Kendall_rejilla_180=W, W_Kendall_muestra_continua=W_mc,
               orden_modal=list(pd.Series([tuple(np.array(CONF)[np.argsort(r)]) for r in rang]).value_counts().head(3).index.map(" > ".join)),
               frac_orden_base=float(np.mean([tuple(np.array(CONF)[np.argsort(r)]) == ("C2b", "C2a", "C1a", "C3", "P0") for r in rang])))
    with open(nu.OUT + "/a4_resumen.json", "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1, ensure_ascii=False)
    print(acept.round(3).to_string())
    print(df_s.round(3).to_string())
    print(ci.round(3).to_string())
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
