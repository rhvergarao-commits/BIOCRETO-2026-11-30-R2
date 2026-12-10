# -*- coding: utf-8 -*-
"""
A5. Robustez de las mejores secuencias de seleccion halladas por enumeracion.

Las secuencias de C2a, C2b y la secuencia C2e (la de mayor IDL* entre las que dominan a C2b en el analisis de Pareto, a3) se aplican sin
cambios a las 28 reconstrucciones de sensibilidad del articulo (lado de celda, participaciones,
pesos PR y matriz de construccion) y se comparan con el P0 del mismo escenario, con la misma
evaluacion base del articulo (M0, PG10, F-DU, alpha 0.5, adyacencia >= 1 arista).
Uso: python a5_mejor_orden_reconstrucciones.py <orden C2e, p. ej. 1-2-3-4-5-8-6>
"""
import itertools
import multiprocessing as mp
import sys

import pandas as pd

import nucleo as nu
from nucleo import mb


def escenarios():
    for hh, geo, pr, mt in itertools.product([2.5, 3.0, 2.0], ["G-base", "G-patio", "G-acopio"],
                                             ["exp5", "lin4"], ["M0", "MR"]):
        if hh == 2.0 and geo != "G-base":
            continue
        yield hh, geo, pr, mt


def tarea(arg):
    (hh, geo, pr, mt), ordenes = arg
    R, obj, lab0 = nu.base(hh, geo)
    M = mb.matriz(mt)
    filas = []
    labs = {"P0": lab0}
    for nombre, o in ordenes.items():
        labs[nombre] = nu.construir(R, obj, M, o, pr_escala=pr)
    for nombre, lab in labs.items():
        f = dict(lado_celda=hh, geometria=geo, PR=pr, matriz_construccion=mt, configuracion=nombre)
        if lab is None:
            f["factible"] = False
        else:
            i = nu.indicadores(R, lab, obj)
            f.update({k: i[k] for k in ("factible", "IDL_norm", "A_cumplidas", "X_presentes", "LD_veh_DU",
                                         "LDF_DU", "LD_ped", "L7_ped", "d_8_acceso")})
        filas.append(f)
    return filas


def main(orden_star):
    ordenes = {"C2a": [2, 3, 1, 4, 5, 8, 6], "C2b": [3, 2, 1, 4, 5, 8, 6],
               "C2e": [int(x) for x in orden_star.split("-")]}
    with mp.Pool(4) as pool:
        filas = sum(pool.map(tarea, [(e, ordenes) for e in escenarios()]), [])
    df = pd.DataFrame(filas)
    df.to_csv(nu.OUT + "/a5_reconstrucciones.csv", index=False)
    k = ["lado_celda", "geometria", "PR", "matriz_construccion"]
    p0 = df[df.configuracion == "P0"].set_index(k)
    res = []
    for c in ordenes:
        g = df[df.configuracion == c].set_index(k)
        gf = g[g.factible == True]
        b = p0.loc[gf.index]
        res.append(dict(configuracion=c, factibles=len(gf), dIDL_min=(gf.IDL_norm - b.IDL_norm).min(),
                        dIDL_mediana=(gf.IDL_norm - b.IDL_norm).median(),
                        frac_IDL_mayor_P0=((gf.IDL_norm - b.IDL_norm) > 0).mean(),
                        IDL_mediana=gf.IDL_norm.median(),
                        X0=int((gf.X_presentes == 0).sum()), A3=int((gf.A_cumplidas == 3).sum()),
                        dLDF_mediana_pct=(100 * (gf.LDF_DU - b.LDF_DU) / b.LDF_DU).median(),
                        frac_LDF_menor=((gf.LDF_DU - b.LDF_DU) < 0).mean(),
                        dLDveh_mediana_pct=(100 * (gf.LD_veh_DU - b.LD_veh_DU) / b.LD_veh_DU).median(),
                        L7_cero=int((gf.L7_ped == 0).sum())))
    # comparacion pareada C2e frente a C2b en cada reconstruccion
    a = df[df.configuracion == "C2e"].set_index(k)
    bb = df[df.configuracion == "C2b"].set_index(k)
    comunes = a.index[(a.factible == True) & (bb.loc[a.index].factible == True)]
    d = a.loc[comunes].IDL_norm - bb.loc[comunes].IDL_norm
    dl = 100 * (a.loc[comunes].LD_veh_DU - bb.loc[comunes].LD_veh_DU) / bb.loc[comunes].LD_veh_DU
    dp = 100 * (a.loc[comunes].LD_ped - bb.loc[comunes].LD_ped) / bb.loc[comunes].LD_ped
    res.append(dict(configuracion="C2e - C2b (pareado)", factibles=len(comunes), dIDL_min=d.min(),
                    dIDL_mediana=d.median(), frac_IDL_mayor_P0=(d > 0).mean(),
                    dLDveh_mediana_pct=dl.median(), frac_LDF_menor=(dl < 0).mean(),
                    dLDF_mediana_pct=dp.median()))
    # nota: en la fila pareada, frac_IDL_mayor_P0 = fraccion con IDL*(C2e) > IDL*(C2b);
    # frac_LDF_menor = fraccion con LDveh(C2e) < LDveh(C2b); dLDF_mediana_pct = cambio mediano de LDped
    r = pd.DataFrame(res)
    r.to_csv(nu.OUT + "/a5_resumen.csv", index=False)
    print(r.round(3).to_string())


if __name__ == "__main__":
    main(sys.argv[1])
