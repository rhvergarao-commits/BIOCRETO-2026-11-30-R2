# -*- coding: utf-8 -*-
"""
A2-A3. Analisis de la poblacion de referencia: percentiles, tamano del efecto, valor de las
reglas de CORELAP, mejor solucion encontrada, concordancia con metricas independientes y
frontera de Pareto.

Entrada: resultados/a2_poblacion.csv (de a2_poblacion_referencia.py).
Uso:     python a3_analisis_poblacion.py
"""
import json

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

import nucleo as nu

rng = np.random.default_rng(nu.SEMILLA_GLOBAL + 7)
METRICAS = {  # nombre: (columna, sentido +1 = mayor es mejor, -1 = menor es mejor)
    "IDL*": ("IDL_norm", +1), "Ifo": ("Ifo", +1), "Ifs*": ("Ifs_norm", +1),
    "LDveh centroide-ruta": ("LD_veh_DU", -1), "LDveh frente": ("LDF_DU", -1),
    "LDped": ("LD_ped", -1), "TD centroides": ("TD", -1), "Dist. 8-acceso": ("d_8_acceso", -1),
}


def cargar():
    df = pd.read_csv(nu.OUT + "/a2_poblacion.csv")
    df["factible"] = df["factible"].fillna(False).astype(bool)
    return df


def alternativas():
    R, obj, d = nu.distribuciones_base()
    filas = []
    for k, lab in d.items():
        i = nu.indicadores(R, lab, obj)
        i = {kk: vv for kk, vv in i.items() if not kk.startswith("_")}
        i["configuracion"] = k
        filas.append(i)
    return pd.DataFrame(filas).set_index("configuracion")


def cliff(a, b):
    """Delta de Cliff P(a>b) - P(a<b) (descriptivo, poblaciones computacionales)."""
    a, b = np.asarray(a), np.asarray(b)
    if len(a) * len(b) > 4e7:
        a = rng.choice(a, 4000, replace=False) if len(a) > 4000 else a
        b = rng.choice(b, 4000, replace=False) if len(b) > 4000 else b
    gt = (a[:, None] > b[None, :]).mean()
    lt = (a[:, None] < b[None, :]).mean()
    return gt - lt


def boot_ci(f, a, b, B=1000):
    v = [f(rng.choice(a, len(a)), rng.choice(b, len(b))) for _ in range(B)]
    return np.percentile(v, [2.5, 97.5])


def pareto(F):
    """F: (n, m) con todos los objetivos a MINIMIZAR. Devuelve mascara de no dominados."""
    n = len(F)
    nd = np.ones(n, dtype=bool)
    for i in range(n):
        if not nd[i]:
            continue
        dom = np.all(F <= F[i], axis=1) & np.any(F < F[i], axis=1)
        if dom.any():
            nd[i] = False
    return nd


def main():
    df = cargar()
    alt = alternativas()
    res = {}
    # ---------- tamano de cada poblacion ----------
    tam = []
    for fam, g in df.groupby("familia"):
        gf = g[g.factible]
        tam.append(dict(familia=fam, generadas=len(g), construidas=int(g.construida.sum()),
                        factibles=len(gf), factibles_distintas=gf.huella.nunique(),
                        X0=int((gf.drop_duplicates("huella").X_presentes == 0).sum()),
                        A3=int((gf.drop_duplicates("huella").A_cumplidas == 3).sum())))
    tam = pd.DataFrame(tam)
    tam.to_csv(nu.OUT + "/a3_tamano_poblaciones.csv", index=False)
    # ---------- percentiles ----------
    filas = []
    ref_fam = {"P0": ["AZAR_RES", "ENUM_RES", "AZAR_ANC", "ENUM_ANC", "MUES_BLK"],
               "C1a": ["MUES_BLK", "AZAR_RES"], "C2a": ["ENUM_RES", "AZAR_RES"],
               "C2b": ["ENUM_RES", "AZAR_RES"], "C3": ["ENUM_ANC", "AZAR_ANC"]}
    for conf, fams in ref_fam.items():
        for fam in fams:
            g = df[(df.familia == fam) & df.factible].drop_duplicates("huella")
            for nom, (col, sen) in METRICAS.items():
                x = alt.loc[conf, col]
                v = g[col].dropna().values
                if len(v) < 2:
                    continue
                mejor = (sen * v < sen * x).mean()          # fraccion de la poblacion peor que conf
                igual = (np.isclose(v, x)).mean()
                filas.append(dict(configuracion=conf, poblacion=fam, n=len(v), metrica=nom, valor=x,
                                  pob_media=v.mean(), pob_p50=np.median(v), pob_min=v.min(), pob_max=v.max(),
                                  percentil=100 * (mejor + 0.5 * igual),
                                  z=sen * (x - v.mean()) / v.std(ddof=1)))
    pct = pd.DataFrame(filas)
    pct.to_csv(nu.OUT + "/a3_percentiles.csv", index=False)
    # ---------- valor de las reglas: PR de CORELAP frente a colocacion aleatoria ----------
    efe = []
    for fam_pr, fam_az in (("ENUM_RES", "AZAR_RES"), ("ENUM_ANC", "AZAR_ANC")):
        a = df[(df.familia == fam_pr) & df.factible]
        b = df[(df.familia == fam_az) & df.factible]
        for nom, (col, sen) in METRICAS.items():
            va, vb = sen * a[col].dropna().values, sen * b[col].dropna().values
            if len(va) < 2 or len(vb) < 2:
                continue
            d = cliff(va, vb)
            ci = boot_ci(cliff, va, vb, B=300)
            efe.append(dict(comparacion=f"{fam_pr} vs {fam_az}", metrica=nom, media_PR=sen * va.mean(),
                            media_azar=sen * vb.mean(), delta_Cliff=d, IC95_inf=ci[0], IC95_sup=ci[1]))
    efe = pd.DataFrame(efe)
    efe.to_csv(nu.OUT + "/a3_efecto_reglas.csv", index=False)
    # ---------- orden de seleccion de CORELAP dentro de los 5040 ordenes ----------
    en = df[(df.familia == "ENUM_RES")]
    enf = en[en.factible]
    orden_res = dict(ordenes=len(en), ordenes_factibles=len(enf), distribuciones_distintas=enf.huella.nunique(),
                     IDL_max=enf.IDL_norm.max(), IDL_mediana=enf.IDL_norm.median(),
                     ordenes_que_dan_el_max=int(np.isclose(enf.IDL_norm, enf.IDL_norm.max()).sum()),
                     orden_C2a="2-3-1-4-5-8-6", orden_C2b="3-2-1-4-5-8-6",
                     C2b_es_max=bool(np.isclose(alt.loc["C2b", "IDL_norm"], enf.IDL_norm.max())),
                     rango_C2b=int((enf.drop_duplicates("huella").IDL_norm > alt.loc["C2b", "IDL_norm"] + 1e-9).sum()) + 1,
                     distribuciones_X0_A3=int(((enf.X_presentes == 0) & (enf.A_cumplidas == 3)).groupby(enf.huella).first().sum()))
    top = enf.drop_duplicates("huella").sort_values("IDL_norm", ascending=False).head(10)
    top[["orden", "IDL_norm", "Ifo", "Ifs_norm", "A_cumplidas", "X_presentes", "LD_veh_DU", "LDF_DU",
         "LD_ped", "L7_ped", "d_8_acceso", "huella"]].to_csv(nu.OUT + "/a3_top10_enumeracion.csv", index=False)
    an = df[(df.familia == "ENUM_ANC") & df.factible]
    orden_res["ANC_ordenes_factibles"] = len(an)
    orden_res["ANC_distintas"] = an.huella.nunique()
    orden_res["ANC_IDL_max"] = an.IDL_norm.max()
    orden_res["C3_es_max_ANC"] = bool(np.isclose(alt.loc["C3", "IDL_norm"], an.IDL_norm.max()))
    res["enumeracion"] = orden_res
    # ---------- concordancia IDL* con metricas independientes (poblacion nula factible) ----------
    conc = []
    for fam in ("AZAR_RES", "ENUM_RES", "MUES_BLK"):
        g = df[(df.familia == fam) & df.factible].drop_duplicates("huella")
        for nom in ("LDveh centroide-ruta", "LDveh frente", "LDped", "TD centroides", "Dist. 8-acceso"):
            col = METRICAS[nom][0]
            r, _ = spearmanr(g.IDL_norm, g[col], nan_policy="omit")
            conc.append(dict(poblacion=fam, n=len(g), metrica=nom, rho_Spearman_con_IDL=r))
    conc = pd.DataFrame(conc)
    conc.to_csv(nu.OUT + "/a3_concordancia.csv", index=False)
    # ---------- frontera de Pareto ----------
    # Union de todas las distribuciones factibles y distintas (mismas comprobaciones H1-H9).
    U = df[df.factible].drop_duplicates("huella").copy()
    conjuntos = {"principal": ["IDL_norm", "LD_veh_DU", "LD_ped", "d_8_acceso"],
                 "frente": ["IDL_norm", "LDF_DU", "LD_ped", "d_8_acceso"],
                 "IDL_LDveh": ["IDL_norm", "LD_veh_DU"]}
    res["pareto"] = {"n_union": len(U)}
    for nom, obj in conjuntos.items():
        sig = np.array([-1] + [1] * (len(obj) - 1))
        P = U[obj].values * sig
        nd = pareto(P)
        U["pareto_" + nom] = nd
        dom = {}
        for k in ["P0", "C1a", "C2a", "C2b", "C3"]:
            row = alt.loc[k, obj].values * sig
            dom[k] = int((np.all(P <= row, axis=1) & np.any(P < row, axis=1)).sum())
        res["pareto"][nom] = dict(objetivos=obj, n_frente=int(nd.sum()), dominada_por=dom)
    # distribuciones que dominan a C2b en el conjunto principal
    obj = conjuntos["principal"]
    sig = np.array([-1, 1, 1, 1])
    P = U[obj].values * sig
    row = alt.loc["C2b", obj].values * sig
    dom = U[np.all(P <= row, axis=1) & np.any(P < row, axis=1)].sort_values("IDL_norm", ascending=False)
    dom.to_csv(nu.OUT + "/a3_dominan_a_C2b.csv", index=False)
    res["pareto"]["C2e"] = dict(orden=dom.iloc[0].orden, familia=dom.iloc[0].familia, huella=dom.iloc[0].huella,
                                **{c: float(dom.iloc[0][c]) for c in ["IDL_norm", "Ifo", "Ifs_norm", "A_cumplidas",
                                   "X_presentes", "LD_veh_DU", "LDF_DU", "LD_ped", "L7_ped",
                                   "evac_rutas_que_cruzan_7", "d_8_acceso"]})
    U.to_csv(nu.OUT + "/a3_union_factible.csv", index=False)
    res["tamano"] = tam.to_dict("records")
    alt.drop(columns=["adyacencias"]).to_csv(nu.OUT + "/a3_alternativas_metricas.csv")
    with open(nu.OUT + "/a3_resumen.json", "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1, ensure_ascii=False, default=float)
    pd.set_option("display.width", 220)
    print(tam.to_string())
    print(pct[pct.metrica.isin(["IDL*", "LDveh frente", "LDped", "Dist. 8-acceso"])].round(3).to_string())
    print(efe.round(3).to_string())
    print(conc.round(3).to_string())
    print(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    main()
