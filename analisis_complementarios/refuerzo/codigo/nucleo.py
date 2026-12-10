# -*- coding: utf-8 -*-
"""
Nucleo comun del refuerzo cuantitativo (BIOCRETO S.A.C.).

Reutiliza SIN MODIFICAR el modelo entregado (copia en modelo_base/) y anade:
  - construir(): CORELAP con orden de seleccion impuesto y colocacion por PR o aleatoria.
    Con el orden y la regla de CORELAP reproduce exactamente C2a, C2b y C3 (ver verificar()).
  - indicadores(): todos los indicadores del articulo mas dos metricas complementarias
    basadas en distancia entre centroides (independientes de la regla de adyacencia).
Unidades: u.r. (unidades relativas). Nada se convierte a metros.
"""
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "modelo_base"))
import modelo_corelap_BIOCRETO as mb  # noqa: E402

OUT = os.path.join(AQUI, "..", "resultados")
FIG = os.path.join(AQUI, "..", "figuras")
os.makedirs(OUT, exist_ok=True)
os.makedirs(FIG, exist_ok=True)

AREAS = mb.AREAS
PARES = [(i, j) for i in AREAS for j in AREAS if i < j]
P = mb.P
SEMILLA_GLOBAL = 20261117          # semilla fija de todos los muestreos


def orden_corelap(M, obj, desempate, anclas=(), residual=True):
    """Orden de seleccion de CORELAP (misma regla que el modelo entregado)."""
    T = mb.tcr(M, P["escalas"]["CR_TCR_Lee_Moore"])
    key = lambda a: (T[a], obj[a] if desempate == "area" else 0, -a)
    col = list(sorted(anclas))
    pend = [a for a in AREAS if a not in col and not (residual and a == 7)]
    orden = []
    while pend:
        if not col:
            s = max(pend, key=key)
        else:
            s = None
            for nivel in mb.NIVELES:
                for p in col:
                    cand = [a for a in pend if M[(p, a)] == nivel]
                    if cand:
                        s = max(cand, key=key)
                        break
                if s is not None:
                    break
        orden.append(s)
        col.append(s)
        pend.remove(s)
    return orden


def construir(R, obj, M, orden, pr_escala="exp5", anclas=(), modo7="residual", partida=None,
              colocacion="PR", rng=None):
    """Construccion por bloques con el procedimiento de colocacion del modelo entregado.

    orden      : secuencia de areas a colocar (sin anclas; sin el area 7 si modo7='residual').
    colocacion : 'PR'  -> se elige la colocacion valida de mayor puntaje (regla de CORELAP);
                 'azar'-> se elige al azar una colocacion valida (poblacion de referencia).
    Devuelve el vector de etiquetas o None si alguna area no admite colocacion valida.
    """
    acc = R.celda_mas_cercana(P["geometria"]["acceso_rel"])
    residual = modo7 == "residual"
    pesos = P["escalas"]["PR_colocacion"][pr_escala]
    lab = np.zeros(R.n, dtype=int)
    colocadas = []
    for a in sorted(anclas):
        lab[partida == a] = a
        colocadas.append(a)
    for sig in orden:
        n = obj[sig]
        libre = lab == 0
        libre_crec = libre.copy()
        if residual:
            libre_crec[acc] = False
        if not colocadas:
            if colocacion == "PR":
                semillas = [R.celda_mas_cercana(R.xy.mean(axis=0))]
            else:
                semillas = list(np.where(libre_crec)[0])
        else:
            s = set()
            for c in np.where(lab > 0)[0]:
                for d in R.nb4[c]:
                    if libre_crec[d]:
                        s.add(d)
            semillas = sorted(s)
        if colocacion == "azar":
            semillas = list(rng.permutation(semillas))
        vecinos = colocadas + ([7] if residual else [])
        mejor, mejor_k = None, None
        for s in semillas:
            s = int(s)
            reg = mb.crecer(R, [s], n, libre_crec)
            if reg is None:
                continue
            rest = libre.copy()
            rest[reg] = False
            if not mb.un_componente(R, rest):
                continue
            lab2 = lab.copy()
            lab2[reg] = sig
            if residual:
                lab2[lab2 == 0] = 7
            F = mb.fronteras(R, lab2)
            if residual and any(F[a_, b_] < 1 for a_, b_ in mb.CONTIGUIDAD_REQUERIDA
                                if sig in (a_, b_) and (b_ if sig == a_ else a_) in colocadas):
                continue
            if residual and any(F[x, 7] < 1 for x in mb.SERVICIO_VEHICULAR if x in colocadas + [sig]):
                continue
            if colocacion == "azar":
                mejor = reg
                break
            prb = sum(pesos[M[(sig, b)]] for b in vecinos if F[sig, b] > 0)
            prf = sum(pesos[M[(sig, b)]] * F[sig, b] for b in vecinos)
            k = (prb, prf, -mb.perimetro(R, set(reg)), -s)
            if mejor_k is None or k > mejor_k:
                mejor_k, mejor = k, reg
        if mejor is None:
            return None
        lab[mejor] = sig
        colocadas.append(sig)
    if residual:
        lab[lab == 0] = 7
    return lab


def vector_T(nombre="F-DU", extra=None):
    T = {p: 0.0 for p in PARES}
    src = dict(P["flujos_por_pedido"][nombre])
    if extra:
        src.update(extra)
    for k, v in src.items():
        i, j = sorted(map(int, k.split("-")))
        T[(i, j)] += v
    return T


def centroides(R, lab):
    return {a: R.xy[lab == a].mean(axis=0) for a in AREAS}


def indicadores(R, lab, obj, M=None, R_esc=None, intens="F-DU", alpha=0.5, k_min=1, con_rutas=True):
    """Indicadores del articulo + metricas complementarias por distancia entre centroides.

    RD  = sum_{i<j} R_ij d_ij   (puntaje relacion-distancia; menor es mejor; los pares X restan)
    TD  = sum_{i<j} T_ij d_ij   (carga-distancia entre centroides; menor es mejor)
    d_ij = distancia euclidiana entre centroides de area, en u.r.
    """
    M = M or mb.matriz("M0")
    R_esc = R_esc or P["escalas"]["R_IDL"]["PG10"]
    out = {}
    if con_rutas:
        rt = mb.rutas(R, lab)
        chk, F = mb.restricciones(R, lab, obj, rt, k_min)
        out.update(chk)
        out.update({k: v for k, v in mb.metricas_espaciales(rt).items()})
    else:
        rt, F = None, mb.fronteras(R, lab)
    e = mb.evaluar(F, rt, M, R_esc, P["flujos_por_pedido"][intens], alpha, k_min)
    for k in ("Ifo", "Ifs_orig", "Ifs_norm", "IDL_orig", "IDL_norm", "A_cumplidas", "X_presentes"):
        out[k] = e[k]
    cen = centroides(R, lab)
    T = vector_T(intens)
    d = {p: float(np.hypot(*(cen[p[0]] - cen[p[1]]))) for p in PARES}
    out["RD"] = sum(R_esc[M[p]] * d[p] for p in PARES)
    out["TD"] = sum(T[p] * d[p] for p in PARES)
    # distancias "de frente": minima distancia euclidiana entre celdas (independiente del centroide)
    def dmin(a, b):
        A, B = R.xy[lab == a], R.xy[lab == b]
        return float(np.sqrt(((A[:, None, :] - B[None, :, :]) ** 2).sum(-1)).min())
    acc = R.xy[R.celda_mas_cercana(P["geometria"]["acceso_rel"])]
    d13 = float(np.hypot(*(R.xy[lab == 3] - acc).T).min())
    out["dF_1_2"] = dmin(1, 2)
    out["dF_acc_3"] = d13
    out["LDF_DU"] = 3 * d13 + 14 * out["dF_1_2"]      # carga-distancia vehicular de frente (euclidiana)
    out["frontera_5_7"] = int(F[5, 7])
    out["frontera_7_8"] = int(F[7, 8])
    out["adyacencias"] = "".join(str(int(F[p[0], p[1]] >= k_min)) for p in PARES)
    out["_F"] = F
    return out


_CACHE = {}


def base(h=2.5, geo="G-base"):
    """Reticula, objetivos y estado de partida (cache por proceso)."""
    k = (h, geo)
    if k not in _CACHE:
        R = mb.Reticula(h)
        partic = P["geometria"]["participaciones"][geo]
        obj = R.objetivos(partic)
        lab0, _ = mb.reconstruir_partida(R, partic)
        _CACHE[k] = (R, obj, lab0)
    return _CACHE[k]


def distribuciones_base():
    """P0 y alternativas del articulo, regeneradas con construir() (verificadas contra el modelo)."""
    R, obj, lab0 = base()
    M = mb.matriz("M0")
    d = {"P0": lab0}
    d["C1a"] = construir(R, obj, M, orden_corelap(M, obj, "id", residual=False), modo7="bloque")
    d["C2a"] = construir(R, obj, M, orden_corelap(M, obj, "id"))
    d["C2b"] = construir(R, obj, M, orden_corelap(M, obj, "area"))
    d["C3"] = construir(R, obj, M, orden_corelap(M, obj, "id", anclas=(1, 2, 3)), anclas=(1, 2, 3), partida=lab0)
    return R, obj, d


def verificar():
    """construir() con el orden de CORELAP debe coincidir celda a celda con el modelo entregado."""
    R, obj, res = mb.ejecutar_configuracion(2.5, "G-base", "exp5", "M0", 1)
    _, _, d = distribuciones_base()
    ok = {}
    for k, ref in (("P0", "P0"), ("C1a", "C1a"), ("C2a", "C2a"), ("C2b", "C2b"), ("C3", "C3a")):
        ok[k] = bool((d[k] == res[ref]["lab"]).all())
    return ok


if __name__ == "__main__":
    print(verificar())
