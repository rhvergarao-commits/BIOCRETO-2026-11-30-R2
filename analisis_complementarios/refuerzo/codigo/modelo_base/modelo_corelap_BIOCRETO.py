# -*- coding: utf-8 -*-
"""
Modelo CORELAP + IDL condicionado para BIOCRETO S.A.C.

Ejecucion:  python modelo_corelap_BIOCRETO.py
Entradas:   parametros_BIOCRETO.json (misma carpeta)
Salidas:    resultados/ (CSV, JSON, registros de construccion y verificaciones)

Todas las coordenadas y distancias estan en unidades relativas (u.r.) del contorno
normalizado (ancho maximo = 100 u.r.). No son metros.
"""
import heapq
import json
import math
import os
import sys
import itertools
import time

import numpy as np
from matplotlib.path import Path
from scipy import ndimage

AQUI = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(AQUI, "resultados")
os.makedirs(OUT, exist_ok=True)

with open(os.path.join(AQUI, "parametros_BIOCRETO.json"), encoding="utf-8") as fh:
    P = json.load(fh)

AREAS = list(range(1, 9))
NOMBRE = {int(k): v for k, v in P["areas"].items() if not k.startswith("_")}

# ----------------------------------------------------------------------------
# 1. DAP: 40 registros transcritos (hoja DAP, B20:M59; fila Excel = N + 19)
# ----------------------------------------------------------------------------
# (N, descripcion, cantidad, distancia registrada [m] o None si no registrada,
#  tiempo registrado [s], clasificacion)
DAP = [
    (1, "Recepcion de materias primas", 1, 12, 30, "O"),
    (2, "Inspeccion de materias primas", 1, 2, 60, "I"),
    (3, "Descarga de materias primas", 1, 23, 60, "O"),
    (4, "Almacenamiento de materias", 1, 2, 60, "A"),
    (5, "Orden al operador de mixer para la carga", 1, 0, 5, "O"),
    (6, "Estacionamiento de mixer en zona de carga", 1, 25, 15, "T"),
    (7, "Orden al operador de cargador frontal para el inicio", 1, 0, 5, "O"),
    (8, "Carga de agregados con el cucharon del cargador", 7, 18, 120, "O"),
    (9, "Traslado del cargador a zona de cargado", 7, 18, 120, "T"),
    (10, "Vaciado del contenido del cucharon hacia la tolva", 7, 0, 240, "O"),
    (11, "Encendido de revolucion de cuba de mixer", 1, 5, 3, "O"),
    (12, "Vaciado de agua y aditivo a cuba de mixer", 1, 8, 150, "O"),
    (13, "Traslado de agregados a la cuba del mixer", 1, 5, 300, "T"),
    (14, "Control de peso de las materias primas", 1, 8, 60, "I"),
    (15, "Apertura de compuerta de los silos", 1, 0, 3, "O"),
    (16, "Descarga del cemento", 1, 0, 100, "O"),
    (17, "Cierre de compuerta de los silos", 1, 0, 3, "O"),
    (18, "Regulacion de la mezcla con agua", 1, 0, 60, "O"),
    (19, "Traslado del ayudante de planta a oficina", 1, 16, 20, "T"),
    (20, "Entrega de guia", 1, 0, 2, "O"),
    (21, "Retorno hacia produccion", 1, 14, 20, "T"),
    (22, "Entrega de guia al operador de mixer", 1, 0, 2, "O"),
    (23, "Traslado del personal de calidad con herramientas", 1, 21, 30, "T"),
    (24, "Vaciado de concreto a carretilla", 1, 1, 5, "O"),
    (25, "Verificacion de asentamiento, ensayo slump", 1, 1, 60, "I"),
    (26, "Retorno del personal de calidad al laboratorio", 1, 21, 30, "T"),
    (27, "Colocacion del precinto de seguridad al mixer", 1, 2, 10, "O"),
    (28, "Senales al operador para iniciar su recorrido", 1, 0, 5, "O"),
    (29, "Traslado a obra", 1, None, 1200, "T"),
    (30, "Estacionamiento en el lugar del vaciado", 1, 10, 60, "T"),
    (31, "Recepcion de carga por el encargado de obra", 1, 2, 20, "O"),
    (32, "Retiro del precinto de seguridad", 1, 1, 5, "O"),
    (33, "Vaciado de concreto a carretilla", 1, 1, 5, "O"),
    (34, "Verificacion de asentamiento, ensayo slump", 1, 1, 60, "I"),
    (35, "Orden de descarga", 1, 4, 5, "O"),
    (36, "Descarga del producto", 1, 6, 300, "O"),
    (37, "Limpieza de chute en obra", 1, 8, 20, "O"),
    (38, "Retorno a planta", 1, None, 1200, "T"),
    (39, "Estacionamiento del mixer en zona de lavado", 1, 18, 20, "T"),
    (40, "Lavado de cuba", 1, 8, 900, "O"),
]
REPETIDAS = (8, 9, 10)


def dap_resumen():
    """Sumas del DAP bajo las interpretaciones temporal (T-U/T-A) y espacial (D-U/D-A)."""
    filas = []
    for n, desc, q, d, t, c in DAP:
        tu = t * q if n in REPETIDAS else t
        ta = t
        du = (d * q if (n in (8, 9) and d is not None) else d)
        da = d
        filas.append(dict(N=n, fila_excel=n + 19, descripcion=desc, cantidad=q,
                          distancia_registrada_m=d, tiempo_registrado_s=t,
                          clasificacion=c,
                          tiempo_TU_s=tu, tiempo_TA_s=ta,
                          distancia_DU_m=du, distancia_DA_m=da))
    def s(key, sel=lambda f: True):
        return sum(f[key] for f in filas if sel(f) and f[key] is not None)
    res = {
        "n_registros": len(filas),
        "suma_cantidades": s("cantidad"),
        "suma_distancias_sin_ponderar_m": s("distancia_DA_m"),
        "suma_distancias_ponderadas_8_9_m": s("distancia_DU_m"),
        "suma_tiempos_TA_s": s("tiempo_TA_s"),
        "suma_tiempos_TU_s": s("tiempo_TU_s"),
        "tareas_8_10_TU_s": s("tiempo_TU_s", lambda f: f["N"] in REPETIDAS),
        "tareas_8_10_TA_s": s("tiempo_TA_s", lambda f: f["N"] in REPETIDAS),
        "reg_1_28_TU_s": s("tiempo_TU_s", lambda f: f["N"] <= 28),
        "reg_1_28_TA_s": s("tiempo_TA_s", lambda f: f["N"] <= 28),
        "reg_1_28_DA_m": s("distancia_DA_m", lambda f: f["N"] <= 28),
        "reg_1_28_DU_m": s("distancia_DU_m", lambda f: f["N"] <= 28),
        "reg_29_38_m_conocidos": s("distancia_DA_m", lambda f: 29 <= f["N"] <= 38),
        "reg_29_38_s": s("tiempo_TA_s", lambda f: 29 <= f["N"] <= 38),
        "reg_29_38_distancias_no_registradas": sum(1 for f in filas if 29 <= f["N"] <= 38 and f["distancia_DA_m"] is None),
        "reg_39_40_m": s("distancia_DA_m", lambda f: f["N"] >= 39),
        "reg_39_40_s": s("tiempo_TA_s", lambda f: f["N"] >= 39),
    }
    # recuento por clase
    cnt = {}
    for f in filas:
        cnt[f["clasificacion"]] = cnt.get(f["clasificacion"], 0) + 1
    res["recuento_clases"] = cnt
    # sumas por clase (T-U y D-U)
    porclase = {}
    for c in "OTIAD":
        porclase[c] = dict(
            n=sum(1 for f in filas if f["clasificacion"] == c),
            TU_s=s("tiempo_TU_s", lambda f, c=c: f["clasificacion"] == c),
            TA_s=s("tiempo_TA_s", lambda f, c=c: f["clasificacion"] == c),
            DU_m=s("distancia_DU_m", lambda f, c=c: f["clasificacion"] == c),
            DA_m=s("distancia_DA_m", lambda f, c=c: f["clasificacion"] == c))
    res["por_clase"] = porclase
    # proporcion de operaciones registradas
    res["proporcion_operaciones_registradas"] = porclase["O"]["n"] / len(filas)
    return filas, res


# ----------------------------------------------------------------------------
# 2. SLP: matriz relacional
# ----------------------------------------------------------------------------
def matriz(nombre):
    M = {}
    for k, v in P["matriz_relacional_partida_M0"]["pares"].items():
        i, j = map(int, k.split("-"))
        M[(i, j)] = M[(j, i)] = v
    if nombre == "MR":
        for k, ch in P["revision_tecnica_MR"]["cambios"].items():
            i, j = map(int, k.split("-"))
            assert M[(i, j)] == ch["de"]
            M[(i, j)] = M[(j, i)] = ch["a"]
    return M


def verificar_matriz(M):
    pares = [(i, j) for i in AREAS for j in AREAS if i < j]
    assert len(pares) == 28
    for i, j in pares:
        assert M[(i, j)] == M[(j, i)]
    assert all((i, i) not in M for i in AREAS)
    cnt = {}
    for p in pares:
        cnt[M[p]] = cnt.get(M[p], 0) + 1
    return cnt


def tcr(M, escala):
    return {i: sum(escala[M[(i, j)]] for j in AREAS if j != i) for i in AREAS}


# ----------------------------------------------------------------------------
# 3. Geometria relativa en reticula
# ----------------------------------------------------------------------------
class Reticula:
    def __init__(self, h):
        self.h = h
        poly = np.array(P["geometria"]["contorno_rel"])
        self.poly = poly
        path = Path(np.vstack([poly, poly[:1]]))
        xs = np.arange(poly[:, 0].min() + h / 2, poly[:, 0].max(), h)
        ys = np.arange(poly[:, 1].min() + h / 2, poly[:, 1].max(), h)
        self.nx, self.ny = len(xs), len(ys)
        X, Y = np.meshgrid(xs, ys, indexing="ij")
        inside = path.contains_points(np.c_[X.ravel(), Y.ravel()]).reshape(X.shape)
        self.inside = inside
        self.ij = np.argwhere(inside)                        # (n,2) indices de reticula
        self.xy = np.c_[xs[self.ij[:, 0]], ys[self.ij[:, 1]]]
        self.n = len(self.ij)
        self.idx = -np.ones(inside.shape, dtype=int)
        self.idx[self.ij[:, 0], self.ij[:, 1]] = np.arange(self.n)
        nb4 = [[] for _ in range(self.n)]
        nb8 = [[] for _ in range(self.n)]
        for c, (a, b) in enumerate(self.ij):
            for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                a2, b2 = a + da, b + db
                if 0 <= a2 < self.nx and 0 <= b2 < self.ny and self.idx[a2, b2] >= 0:
                    nb4[c].append(int(self.idx[a2, b2]))
            for da, db in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                a2, b2 = a + da, b + db
                if 0 <= a2 < self.nx and 0 <= b2 < self.ny and self.idx[a2, b2] >= 0:
                    o1, o2 = self.idx[a2, b], self.idx[a, b2]
                    if o1 >= 0 and o2 >= 0:
                        nb8[c].append((int(self.idx[a2, b2]), int(o1), int(o2)))
        self.nb4 = nb4
        self.nb8 = nb8
        e = set()
        for c in range(self.n):
            for d in nb4[c]:
                if c < d:
                    e.add((c, d))
        self.edges = np.array(sorted(e))
        # area del poligono (formula del cordon de zapato)
        x, y = poly[:, 0], poly[:, 1]
        self.area_poligono = 0.5 * abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))
        self.borde = np.array([len(nb4[c]) < 4 for c in range(self.n)])

    def celda_mas_cercana(self, p):
        d = np.hypot(self.xy[:, 0] - p[0], self.xy[:, 1] - p[1])
        return int(np.argmin(d))

    def objetivos(self, partic):
        """Numero de celdas por area con el metodo del mayor residuo."""
        tot = sum(partic.values())
        cuota = {a: self.n * partic[str(a)] / tot for a in AREAS}
        base = {a: int(math.floor(cuota[a])) for a in AREAS}
        rest = self.n - sum(base.values())
        for a in sorted(AREAS, key=lambda a: (-(cuota[a] - base[a]), a))[:rest]:
            base[a] += 1
        return base


def crecer(R, semillas, n, libre):
    """Region contigua de n celdas libres mas cercanas (euclidiana) a las semillas."""
    sx = R.xy[semillas]
    def dist(c):
        return float(np.min(np.hypot(sx[:, 0] - R.xy[c, 0], sx[:, 1] - R.xy[c, 1])))
    region, vis, heap = [], set(), []
    for s in semillas:
        if not libre[s]:
            return None
        heapq.heappush(heap, (0.0, s))
        vis.add(s)
    while heap and len(region) < n:
        _, c = heapq.heappop(heap)
        region.append(c)
        for d in R.nb4[c]:
            if d not in vis and libre[d]:
                vis.add(d)
                heapq.heappush(heap, (dist(d), d))
    return region if len(region) == n else None


def un_componente(R, mask):
    """True si las celdas True de mask forman un solo componente 4-conexo (o ninguna)."""
    g = np.zeros(R.inside.shape, dtype=bool)
    g[R.ij[mask, 0], R.ij[mask, 1]] = True
    _, k = ndimage.label(g)
    return k <= 1


def fronteras(R, lab):
    """Matriz 9x9 de aristas compartidas entre areas."""
    F = np.zeros((9, 9), dtype=int)
    a, b = lab[R.edges[:, 0]], lab[R.edges[:, 1]]
    m = (a != b) & (a > 0) & (b > 0)
    np.add.at(F, (a[m], b[m]), 1)
    np.add.at(F, (b[m], a[m]), 1)
    return F


def perimetro(R, region_set):
    """Aristas de celda del contorno de la region (incluye bordes del poligono)."""
    return sum(4 - sum(1 for d in R.nb4[c] if d in region_set) for c in region_set)


# ----------------------------------------------------------------------------
# 4. Estado de partida reconstruido (crecimiento simultaneo desde referencias)
# ----------------------------------------------------------------------------
def reconstruir_partida(R, partic, referencias=None):
    """Asignacion capacitada de celdas a las ocho areas (diagrama de potencia discreto).

    Minimiza la suma de distancias euclidianas al cuadrado entre cada celda y la referencia
    de su area, con el numero de celdas de cada area fijado por las participaciones relativas.
    El area 7 usa dos referencias: el punto del patio y la celda de acceso.
    """
    from scipy.optimize import linear_sum_assignment
    obj = R.objetivos(partic)
    ref = P["geometria"]["referencias_rel"] if referencias is None else referencias
    acc = R.celda_mas_cercana(P["geometria"]["acceso_rel"])
    semillas = {a: [R.celda_mas_cercana(ref[str(a)])] for a in AREAS}
    # El area 7 se representa como un patio que desemboca en el acceso: sus referencias son
    # puntos equiespaciados del segmento patio-acceso (ajuste de modelo documentado).
    p7, pa = np.array(ref["7"]), np.array(P["geometria"]["acceso_rel"])
    semillas[7] = sorted(set(R.celda_mas_cercana(p7 + t * (pa - p7)) for t in np.linspace(0, 1, 6)))
    cols, costo = [], []
    for a in AREAS:
        sx = R.xy[semillas[a]]
        d2 = np.min((R.xy[:, None, 0] - sx[None, :, 0]) ** 2 + (R.xy[:, None, 1] - sx[None, :, 1]) ** 2, axis=1)
        for _ in range(obj[a]):
            cols.append(a)
            costo.append(d2)
    C = np.array(costo).T
    fil, col = linear_sum_assignment(C)
    lab = np.zeros(R.n, dtype=int)
    lab[fil] = np.array(cols)[col]
    # La celda de acceso se asigna al area 7 mediante intercambio con la celda de 7 mas lejana
    if lab[acc] != 7:
        otra = lab[acc]
        c7 = np.where(lab == 7)[0]
        cand = [c for c in c7 if any(lab[d] == otra for d in R.nb4[c])]
        lejos = max(cand, key=lambda c: np.hypot(*(R.xy[c] - R.xy[acc])))
        lab[lejos], lab[acc] = otra, 7
    # Fragmentos no contiguos: cada celda aislada pasa al area vecina dominante y, a cambio,
    # el area recibe la celda de esa vecina mas cercana a su referencia (se conservan los totales).
    ajustes = []
    for _ in range(200):
        cambio = False
        for a in AREAS:
            g = np.zeros(R.inside.shape, dtype=int)
            cel = np.where(lab == a)[0]
            g[R.ij[cel, 0], R.ij[cel, 1]] = 1
            L, k = ndimage.label(g)
            if k <= 1:
                continue
            comp = L[R.ij[cel, 0], R.ij[cel, 1]]
            mayor = np.bincount(comp)[1:].argmax() + 1
            principal = set(cel[comp == mayor])
            sx = R.xy[semillas[a]]
            hecho = False
            for c in cel[comp != mayor]:
                vec = [lab[d] for d in R.nb4[c] if lab[d] != a]
                for b in sorted(set(vec), key=lambda b: -vec.count(b)):
                    cand = [x for x in np.where(lab == b)[0]
                            if x != acc and any(d in principal for d in R.nb4[x])]
                    if cand:
                        x = min(cand, key=lambda x: float(np.min(np.hypot(sx[:, 0] - R.xy[x, 0], sx[:, 1] - R.xy[x, 1]))))
                        hecho = True
                        break
                if hecho:
                    break
            if not hecho:
                continue
            lab[c], lab[x] = b, a
            ajustes.append((int(c), int(x), int(a), int(b)))
            cambio = True
        if not cambio:
            break
    logrado = {a: int((lab == a).sum()) for a in AREAS}
    return lab, dict(objetivo=obj, logrado=logrado, celdas_sin_asignar=int((lab == 0).sum()), acceso=acc,
                     semillas={a: semillas[a] for a in AREAS}, celdas_reasignadas_por_contiguidad=len(ajustes))


# ----------------------------------------------------------------------------
# 5. CORELAP
# ----------------------------------------------------------------------------
NIVELES = ["A", "E", "I", "O", "U", "X"]


CONTIGUIDAD_REQUERIDA = [(2, 3)]           # restriccion H6 (carga por faja y gravedad)
SERVICIO_VEHICULAR = (1, 3)                 # restriccion H5: deben limitar con el area 7


def corelap(R, partic, M, pr_escala, desempate="id", anclas=(), modo7="bloque",
            partida=None, registro=None):
    """Construye una distribucion con CORELAP (Lee y Moore, 1967) sobre la reticula.

    Seleccion: primera area = mayor TCR; las siguientes se eligen recorriendo las areas ya
    colocadas por orden de entrada y buscando una relacion A (luego E, I, O, U, X) con una
    no colocada; empates por TCR y luego por la regla `desempate`
    ('id' = menor numero; 'area' = mayor superficie).
    Colocacion: cada celda libre contigua a lo colocado se ensaya como semilla y la huella crece
    hacia las celdas libres mas cercanas (region 4-conexa). Puntaje de colocacion PR = suma de
    pesos de las areas adyacentes; desempates: frontera ponderada, menor perimetro, menor indice.
    En todos los modos el espacio libre restante debe permanecer conexo.

    modo7 = 'bloque': el area 7 se coloca como un departamento mas (CORELAP clasico).
    modo7 = 'residual': el area 7 es la macroarea de maniobra; se reserva la celda de acceso,
        las areas 1 y 3 deben conservar frontera con el espacio libre, 2 y 3 deben ser
        contiguas, y al final el espacio libre conexo se asigna al area 7. Durante la colocacion
        el espacio libre se trata como area 7 provisional en el calculo del PR.
    """
    obj = R.objetivos(partic)
    T = tcr(M, P["escalas"]["CR_TCR_Lee_Moore"])
    acc = R.celda_mas_cercana(P["geometria"]["acceso_rel"])
    residual = modo7 == "residual"
    lab = np.zeros(R.n, dtype=int)
    colocadas = []
    log = registro if registro is not None else []
    for a in sorted(anclas):
        lab[partida == a] = a
        colocadas.append(a)
        log.append(dict(paso=len(log) + 1, area=a, modo="ancla (estado de partida)",
                        tcr=T[a], celdas=int((lab == a).sum())))

    def clave_desempate(a):
        return (T[a], obj[a] if desempate == "area" else 0, -a)

    pendientes = [a for a in AREAS if a not in colocadas and not (residual and a == 7)]
    pesos = P["escalas"]["PR_colocacion"][pr_escala]
    while pendientes:
        if not colocadas:
            sig = max(pendientes, key=clave_desempate)
            motivo = "mayor TCR"
        else:
            sig, motivo = None, None
            for nivel in NIVELES:
                for p in colocadas:
                    cand = [a for a in pendientes if M[(p, a)] == nivel]
                    if cand:
                        sig = max(cand, key=clave_desempate)
                        motivo = f"relacion {nivel} con {p}"
                        break
                if sig is not None:
                    break
        n = obj[sig]
        libre = lab == 0
        libre_crec = libre.copy()
        if residual:
            libre_crec[acc] = False
        if not colocadas:
            semillas = [R.celda_mas_cercana(R.xy.mean(axis=0))]
        else:
            s = set()
            for c in np.where(lab > 0)[0]:
                for d in R.nb4[c]:
                    if libre_crec[d]:
                        s.add(d)
            semillas = sorted(s)
        mejor, mejor_k, evaluadas, validas = None, None, 0, 0
        vecinos = colocadas + ([7] if residual else [])
        for s in semillas:
            evaluadas += 1
            reg = crecer(R, [s], n, libre_crec)
            if reg is None:
                continue
            rest = libre.copy()
            rest[reg] = False
            if not un_componente(R, rest):
                continue
            lab2 = lab.copy()
            lab2[reg] = sig
            if residual:
                lab2[lab2 == 0] = 7
            F = fronteras(R, lab2)
            if residual and any(F[a_, b_] < 1 for a_, b_ in CONTIGUIDAD_REQUERIDA
                                if sig in (a_, b_) and (b_ if sig == a_ else a_) in colocadas):
                continue
            if residual and any(F[x, 7] < 1 for x in SERVICIO_VEHICULAR if x in colocadas + [sig]):
                continue
            validas += 1
            prb = sum(pesos[M[(sig, b)]] for b in vecinos if F[sig, b] > 0)
            prf = sum(pesos[M[(sig, b)]] * F[sig, b] for b in vecinos)
            per = perimetro(R, set(reg))
            k = (prb, prf, -per, -s)
            if mejor_k is None or k > mejor_k:
                mejor_k, mejor = k, reg
        if mejor is None:
            log.append(dict(paso=len(log) + 1, area=sig, modo="sin colocacion valida", motivo=motivo,
                            semillas_evaluadas=evaluadas))
            return None, log
        lab[mejor] = sig
        colocadas.append(sig)
        pendientes.remove(sig)
        log.append(dict(paso=len(log) + 1, area=sig, modo="CORELAP", motivo=motivo, tcr=T[sig],
                        semilla=int(-mejor_k[3]), PR=mejor_k[0], PR_frontera=int(mejor_k[1]),
                        perimetro_aristas=int(-mejor_k[2]), semillas_evaluadas=evaluadas,
                        colocaciones_validas=validas, celdas=n))
    if residual:
        lab[lab == 0] = 7
        log.append(dict(paso=len(log) + 1, area=7, modo="espacio residual conexo (macroarea de maniobra)",
                        tcr=T[7], celdas=int((lab == 7).sum())))
    return lab, log


# ----------------------------------------------------------------------------
# 6. Rutas, restricciones y metricas
# ----------------------------------------------------------------------------
def punto_transferencia(R, lab, a):
    cel = np.where(lab == a)[0]
    c = R.xy[cel].mean(axis=0)
    return int(cel[np.argmin(np.hypot(R.xy[cel, 0] - c[0], R.xy[cel, 1] - c[1]))])


def dijkstra(R, src, dst, permitido, costo_celda):
    INF = float("inf")
    dist = {src: 0.0}
    prev = {}
    heap = [(0.0, src)]
    while heap:
        d, c = heapq.heappop(heap)
        if c == dst:
            break
        if d > dist.get(c, INF):
            continue
        vec = [(x, R.h) for x in R.nb4[c]] + [(x, R.h * math.sqrt(2)) for x, o1, o2 in R.nb8[c]
                                              if permitido[o1] and permitido[o2]]
        for x, L in vec:
            if not permitido[x]:
                continue
            nd = d + L * 0.5 * (costo_celda[c] + costo_celda[x])
            if nd < dist.get(x, INF):
                dist[x] = nd
                prev[x] = c
                heapq.heappush(heap, (nd, x))
    if dst not in dist:
        return None
    ruta = [dst]
    while ruta[-1] != src:
        ruta.append(prev[ruta[-1]])
    return ruta[::-1]


def longitudes(R, ruta, lab):
    L, L7, entradas = 0.0, 0.0, 0
    for a, b in zip(ruta[:-1], ruta[1:]):
        seg = math.hypot(*(R.xy[a] - R.xy[b]))
        L += seg
        f7 = 0.5 * (int(lab[a] == 7) + int(lab[b] == 7))
        L7 += seg * f7
        if lab[b] == 7 and lab[a] != 7:
            entradas += 1
    if lab[ruta[0]] == 7:
        entradas += 1
    return L, L7, entradas


def rutas(R, lab):
    acc = R.celda_mas_cercana(P["geometria"]["acceso_rel"])
    tp = {a: punto_transferencia(R, lab, a) for a in AREAS}
    tp["acceso"] = acc
    pen = P["rutas"]["penalizacion_peaton_en_area7"]
    out = {"vehiculares": [], "peatonales": [], "evacuacion": [], "tp": tp}
    uno = np.ones(R.n)
    for o, d, f, desc in P["rutas"]["vehiculares"]:
        perm = np.isin(lab, [3, 7])       # patio y zona de carga son superficies vehiculares
        for x in (o, d):
            if x != "acceso":
                perm = perm | (lab == int(x))
        perm = perm.copy()
        perm[acc] = True
        r = dijkstra(R, tp[o if o == "acceso" else int(o)], tp[d if d == "acceso" else int(d)], perm, uno)
        L = longitudes(R, r, lab)[0] if r else None
        out["vehiculares"].append(dict(o=o, d=d, f=f, desc=desc, ruta=r, L=L))
    costo = np.where(lab == 7, pen, 1.0)
    def peaton(o, d):
        perm = ~np.isin(lab, [1, 2])
        for x in (o, d):
            if x != "acceso":
                perm = perm | (lab == int(x))
        perm = perm.copy()
        perm[acc] = True
        r = dijkstra(R, tp[o if o == "acceso" else int(o)], tp[d if d == "acceso" else int(d)], perm, costo)
        return r
    for o, d, f, desc in P["rutas"]["peatonales"]:
        r = peaton(o, d)
        L, L7, e = longitudes(R, r, lab) if r else (None, None, None)
        out["peatonales"].append(dict(o=o, d=d, f=f, desc=desc, ruta=r, L=L, L7=L7, entradas7=e))
    for o, d in P["rutas"]["evacuacion"]:
        r = peaton(o, d)
        L, L7, e = longitudes(R, r, lab) if r else (None, None, None)
        out["evacuacion"].append(dict(o=o, d=d, ruta=r, L=L, L7=L7, entradas7=e))
    return out


def restricciones(R, lab, obj, rt, k_min):
    F = fronteras(R, lab)
    acc = rt["tp"]["acceso"]
    chk = {}
    chk["H1_dentro_contorno"] = True     # por construccion de la reticula
    chk["H2_asignacion_completa_sin_solape"] = bool((lab > 0).all()) and all(int((lab == a).sum()) == obj[a] for a in AREAS)
    chk["H3_areas_contiguas"] = all(un_componente(R, lab == a) for a in AREAS)
    chk["H4_area7_contiene_acceso"] = bool(lab[acc] == 7)
    chk["H5_area7_sirve_a_1_y_3"] = bool(F[7, 1] >= k_min and F[7, 3] >= k_min)
    chk["H6_carga_2_3_contigua"] = bool(F[2, 3] >= k_min)
    chk["H7_rutas_vehiculares_conectadas"] = all(v["ruta"] is not None for v in rt["vehiculares"])
    ev8 = next(e for e in rt["evacuacion"] if e["o"] == "8")
    perm = ~np.isin(lab, [1, 2, 3])
    perm[acc] = True
    r = dijkstra(R, rt["tp"][8], acc, perm, np.ones(R.n))
    chk["H8_evacuacion_8_a_acceso_sin_cruzar_produccion"] = r is not None
    chk["H9_rutas_peatonales_y_evacuacion_conectadas"] = all(p["ruta"] is not None for p in rt["peatonales"] + rt["evacuacion"])
    chk["factible"] = all(v for k, v in chk.items())
    return chk, F


def evaluar(lab_F, rt, M, R_esc, intens, alpha, k_min):
    F = lab_F
    pares = [(i, j) for i in AREAS for j in AREAS if i < j]
    X = {p: int(F[p[0], p[1]] >= k_min) for p in pares}
    Rw = {p: R_esc[M[p]] for p in pares}
    Tm = {p: 0.0 for p in pares}
    for k, v in intens.items():
        i, j = sorted(map(int, k.split("-")))
        Tm[(i, j)] += v
    sT = sum(Tm.values())
    Ifo = 100 * sum(Tm[p] * X[p] for p in pares) / sT
    sR = sum(Rw.values())
    S = sum(Rw[p] * X[p] for p in pares)
    Smax = sum(v for v in Rw.values() if v > 0)
    Smin = sum(v for v in Rw.values() if v < 0)
    Ifs_orig = 100 * S / sR if sR != 0 else float("nan")
    Ifs_norm = 100 * (S - Smin) / (Smax - Smin)
    A_tot = [p for p in pares if M[p] == "A"]
    X_tot = [p for p in pares if M[p] == "X"]
    return dict(Ifo=Ifo, Ifs_orig=Ifs_orig, Ifs_norm=Ifs_norm, SumR=sR, S=S, Smax=Smax, Smin=Smin,
                IDL_orig=(alpha * Ifo + (1 - alpha) * Ifs_orig) / 100,
                IDL_norm=(alpha * Ifo + (1 - alpha) * Ifs_norm) / 100,
                A_cumplidas=sum(X[p] for p in A_tot), A_total=len(A_tot),
                X_presentes=sum(X[p] for p in X_tot), X_total=len(X_tot),
                X_adyacencias=X)


def metricas_espaciales(rt):
    v = {(x["o"], x["d"]): x for x in rt["vehiculares"]}
    out = {}
    out["d_acceso_3"] = v[("acceso", "3")]["L"]
    out["d_cargador_1_2"] = v[("1", "2")]["L"]
    out["d_acceso_1"] = v[("acceso", "1")]["L"]
    out["d_acceso_2"] = v[("acceso", "2")]["L"]
    def nz(x):
        return x if x is not None else float("nan")
    out["LD_veh_DU"] = 3 * nz(out["d_acceso_3"]) + 14 * nz(out["d_cargador_1_2"])
    out["LD_veh_DA"] = 3 * nz(out["d_acceso_3"]) + 2 * nz(out["d_cargador_1_2"])
    out["LD_ped"] = sum(p["f"] * nz(p["L"]) for p in rt["peatonales"])
    out["L7_ped"] = sum(p["f"] * nz(p["L7"]) for p in rt["peatonales"])
    out["cruces_ped"] = sum(p["f"] * (p["entradas7"] or 0) for p in rt["peatonales"])
    ev = [e for e in rt["evacuacion"] if e["d"] == "8"]
    out["evac_L_total"] = sum(nz(e["L"]) for e in ev)
    out["evac_L7_total"] = sum(nz(e["L7"]) for e in ev)
    out["evac_rutas_que_cruzan_7"] = sum(1 for e in ev if (e["entradas7"] or 0) > 0)
    out["evac_rutas_total"] = len(ev)
    e8 = next(e for e in rt["evacuacion"] if e["o"] == "8")
    out["d_8_acceso"] = e8["L"]
    out["rutas_conectadas"] = sum(1 for x in rt["vehiculares"] + rt["peatonales"] + rt["evacuacion"] if x["ruta"])
    out["rutas_total"] = len(rt["vehiculares"] + rt["peatonales"] + rt["evacuacion"])
    return out


# ----------------------------------------------------------------------------
# 7. Experimento
# ----------------------------------------------------------------------------
VARIANTES = [
    # id, descripcion, anclas, modo del area 7, desempate, tipo
    ("C1a", "CORELAP clasico: area 7 como bloque, sin restricciones en la construccion; desempate por menor numero", (), "bloque", "id", "exploratoria"),
    ("C1b", "CORELAP clasico: area 7 como bloque, sin restricciones en la construccion; desempate por mayor superficie", (), "bloque", "area", "exploratoria"),
    ("C2a", "CORELAP con area 7 residual, acceso reservado y restricciones H5-H6; desempate por menor numero", (), "residual", "id", "exploratoria"),
    ("C2b", "CORELAP con area 7 residual, acceso reservado y restricciones H5-H6; desempate por mayor superficie", (), "residual", "area", "exploratoria"),
    ("C3a", "CORELAP con nucleo productivo fijo (1, 2, 3), area 7 residual y restricciones; desempate por menor numero", (1, 2, 3), "residual", "id", "conservadora"),
    ("C3b", "CORELAP con nucleo productivo fijo (1, 2, 3), area 7 residual y restricciones; desempate por mayor superficie", (1, 2, 3), "residual", "area", "conservadora"),
]


def ejecutar_configuracion(h, geo, pr, mat, k_min, guardar_log=False):
    R = Reticula(h)
    partic = P["geometria"]["participaciones"][geo]
    obj = R.objetivos(partic)
    M = matriz(mat)
    lab0, info0 = reconstruir_partida(R, partic)
    res = {"P0": dict(lab=lab0, log=[info0], desc="Estado de partida reconstruido", tipo="partida")}
    for vid, desc, anclas, modo7, des, tipo in VARIANTES:
        log = []
        lab, log = corelap(R, partic, M, pr, des, anclas, modo7, lab0, log)
        res[vid] = dict(lab=lab, log=log, desc=desc, tipo=tipo)
    for k, v in res.items():
        if v["lab"] is None:
            v["factible"] = False
            continue
        rt = rutas(R, v["lab"])
        chk, F = restricciones(R, v["lab"], obj, rt, k_min)
        v.update(rt=rt, chk=chk, F=F, factible=chk["factible"], esp=metricas_espaciales(rt))
    return R, obj, res


def main():
    t0 = time.time()
    filas, res_dap = dap_resumen()
    M0, MR = matriz("M0"), matriz("MR")
    cnt0, cntR = verificar_matriz(M0), verificar_matriz(MR)
    tcr0 = tcr(M0, P["escalas"]["CR_TCR_Lee_Moore"])
    tcrR = tcr(MR, P["escalas"]["CR_TCR_Lee_Moore"])

    ev = P["evaluacion_base"]
    h = P["geometria"]["lado_celda_base"]
    k_min = P["geometria"]["adyacencia_min_aristas"]
    R, obj, base = ejecutar_configuracion(h, "G-base", "exp5", ev["matriz"], k_min)

    # duplicados
    ids = list(base)
    distintas = {}
    for a, b in itertools.combinations(ids, 2):
        la, lb = base[a]["lab"], base[b]["lab"]
        if la is not None and lb is not None:
            distintas[f"{a}-{b}"] = int((la != lb).sum())

    filas_res = []
    for k, v in base.items():
        fila = dict(configuracion=k, descripcion=v["desc"], tipo=v["tipo"], factible=v["factible"])
        if v["lab"] is not None:
            e = evaluar(v["F"], v["rt"], matriz(ev["matriz"]), P["escalas"]["R_IDL"][ev["R"]],
                        P["flujos_por_pedido"][ev["intensidad"]], ev["alpha"], k_min)
            fila.update({kk: vv for kk, vv in e.items() if kk != "X_adyacencias"})
            fila.update(v["esp"])
            fila.update({kk: vv for kk, vv in v["chk"].items()})
            v["eval_base"] = e
        filas_res.append(fila)

    # Seleccion (criterio anunciado): factibilidad -> menos X -> mas A -> mayor IDL* -> menor LD_veh_DU -> menor L7_ped
    fact = [f for f in filas_res if f["factible"] and f["configuracion"] != "P0"]
    orden = sorted(fact, key=lambda f: (f["X_presentes"], -f["A_cumplidas"], -round(f["IDL_norm"], 6),
                                        f["LD_veh_DU"], f["L7_ped"]))
    seleccion = [f["configuracion"] for f in orden]

    # Sensibilidad de evaluacion (layouts fijos)
    sens_eval = []
    S = P["sensibilidad"]
    for k, v in base.items():
        if v["lab"] is None:
            continue
        for al, Rn, it, mt in itertools.product(S["alpha"], S["R"], S["intensidad"], S["matriz"]):
            for kk in (k_min, P["geometria"]["adyacencia_min_aristas_sensibilidad"]):
                e = evaluar(v["F"], v["rt"], matriz(mt), P["escalas"]["R_IDL"][Rn],
                            P["flujos_por_pedido"][it], al, kk)
                sens_eval.append(dict(configuracion=k, factible=v["factible"], alpha=al, R=Rn, intensidad=it,
                                      matriz=mt, adyacencia_min_aristas=kk,
                                      Ifo=e["Ifo"], Ifs_orig=e["Ifs_orig"], Ifs_norm=e["Ifs_norm"],
                                      IDL_orig=e["IDL_orig"], IDL_norm=e["IDL_norm"],
                                      A_cumplidas=e["A_cumplidas"], X_presentes=e["X_presentes"]))

    # Sensibilidad de construccion (se regeneran partida y alternativas)
    sens_cons = []
    for hh, geo, pr, mt in itertools.product([2.5, 3.0, 2.0], ["G-base", "G-patio", "G-acopio"],
                                             ["exp5", "lin4"], ["M0", "MR"]):
        if hh == 2.0 and not (geo == "G-base"):
            continue
        Rr, objr, rr = ejecutar_configuracion(hh, geo, pr, mt, k_min)
        for k, v in rr.items():
            fila = dict(lado_celda=hh, geometria=geo, PR=pr, matriz_construccion=mt, configuracion=k,
                        factible=v["factible"])
            if v["lab"] is not None:
                e = evaluar(v["F"], v["rt"], matriz("M0"), P["escalas"]["R_IDL"]["PG10"],
                            P["flujos_por_pedido"]["F-DU"], 0.5, k_min)
                fila.update(Ifo=e["Ifo"], Ifs_norm=e["Ifs_norm"], IDL_norm=e["IDL_norm"], IDL_orig=e["IDL_orig"],
                            A_cumplidas=e["A_cumplidas"], X_presentes=e["X_presentes"],
                            LD_veh_DU=v["esp"]["LD_veh_DU"], LD_ped=v["esp"]["LD_ped"],
                            L7_ped=v["esp"]["L7_ped"], cruces_ped=v["esp"]["cruces_ped"],
                            evac_rutas_que_cruzan_7=v["esp"]["evac_rutas_que_cruzan_7"])
                fila.update({kk: vv for kk, vv in v["chk"].items() if kk != "factible"})
            sens_cons.append(fila)
        print(f"  construccion h={hh} {geo} {pr} {mt}: listo ({time.time()-t0:.0f} s)")

    # ---------------- exportacion ----------------
    import csv
    def wcsv(nombre, filas_):
        claves = []
        for f in filas_:
            for k in f:
                if k not in claves:
                    claves.append(k)
        with open(os.path.join(OUT, nombre), "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=claves)
            w.writeheader()
            for f in filas_:
                w.writerow({k: (round(v, 6) if isinstance(v, float) else v) for k, v in f.items()})
    wcsv("dap_registros.csv", filas)
    wcsv("sensibilidad_evaluacion.csv", sens_eval)
    wcsv("sensibilidad_construccion.csv", sens_cons)
    wcsv(os.path.join("..", "resultados_BIOCRETO.csv"), filas_res)

    logs = {k: v["log"] for k, v in base.items()}
    with open(os.path.join(OUT, "registro_construccion_corelap.json"), "w", encoding="utf-8") as fh:
        json.dump(logs, fh, ensure_ascii=False, indent=1, default=str)

    # geometria y distribuciones para figuras y Excel
    geo_out = dict(h=R.h, xy=R.xy.round(4).tolist(), ij=R.ij.tolist(), nx=R.nx, ny=R.ny,
                   contorno=P["geometria"]["contorno_rel"], area_poligono=R.area_poligono, n_celdas=R.n,
                   objetivos=obj, acceso=int(R.celda_mas_cercana(P["geometria"]["acceso_rel"])),
                   distribuciones={k: (v["lab"].tolist() if v["lab"] is not None else None) for k, v in base.items()},
                   rutas={k: {"vehiculares": [dict(o=x["o"], d=x["d"], ruta=x["ruta"]) for x in v["rt"]["vehiculares"]],
                              "peatonales": [dict(o=x["o"], d=x["d"], ruta=x["ruta"]) for x in v["rt"]["peatonales"]],
                              "evacuacion": [dict(o=x["o"], d=x["d"], ruta=x["ruta"]) for x in v["rt"]["evacuacion"]],
                              "tp": {str(a): b for a, b in v["rt"]["tp"].items()}}
                          for k, v in base.items() if v["lab"] is not None},
                   fronteras={k: v["F"].tolist() for k, v in base.items() if v["lab"] is not None})
    with open(os.path.join(OUT, "geometria_y_distribuciones.json"), "w", encoding="utf-8") as fh:
        json.dump(geo_out, fh)

    # verificacion manual del IDL para P0 (pares explicitos)
    e0 = base["P0"]["eval_base"]
    M = matriz("M0")
    Rs = P["escalas"]["R_IDL"]["PG10"]
    It = P["flujos_por_pedido"]["F-DU"]
    pares_txt = []
    for (i, j), x in e0["X_adyacencias"].items():
        t = It.get(f"{i}-{j}", 0)
        pares_txt.append(dict(par=f"{i}-{j}", relacion=M[(i, j)], R=Rs[M[(i, j)]], T=t, X=x,
                              RX=Rs[M[(i, j)]] * x, TX=t * x, frontera_aristas=int(base["P0"]["F"][i, j])))
    wcsv("verificacion_idl_P0_pares.csv", pares_txt)
    sT = sum(p["T"] for p in pares_txt); sTX = sum(p["TX"] for p in pares_txt)
    sR = sum(p["R"] for p in pares_txt); sRX = sum(p["RX"] for p in pares_txt)
    Smax = sum(p["R"] for p in pares_txt if p["R"] > 0); Smin = sum(p["R"] for p in pares_txt if p["R"] < 0)
    manual = dict(sumT=sT, sumTX=sTX, Ifo=100 * sTX / sT, sumR=sR, sumRX=sRX, Ifs_orig=100 * sRX / sR,
                  Ifs_norm=100 * (sRX - Smin) / (Smax - Smin))
    manual["IDL_norm"] = (0.5 * manual["Ifo"] + 0.5 * manual["Ifs_norm"]) / 100
    manual["coincide_con_programa"] = (abs(manual["IDL_norm"] - e0["IDL_norm"]) < 1e-12 and
                                      abs(manual["Ifs_orig"] - e0["Ifs_orig"]) < 1e-9)

    resumen = dict(
        dap=res_dap,
        matriz=dict(recuento_M0=cnt0, recuento_MR=cntR, TCR_M0=tcr0, TCR_MR=tcrR),
        reticula=dict(lado=R.h, celdas=R.n, area_poligono_ur2=R.area_poligono,
                      area_celdas_ur2=R.n * R.h ** 2, objetivos=obj),
        celdas_distintas_entre_configuraciones=distintas,
        restricciones={k: v.get("chk") for k, v in base.items()},
        seleccion_orden=seleccion,
        verificacion_manual_idl_P0=manual,
        tiempo_ejecucion_s=time.time() - t0,
        versiones=dict(python=sys.version.split()[0], numpy=np.__version__,
                       scipy=__import__("scipy").__version__, matplotlib=__import__("matplotlib").__version__),
    )
    with open(os.path.join(OUT, "resumen_resultados.json"), "w", encoding="utf-8") as fh:
        json.dump(resumen, fh, ensure_ascii=False, indent=1, default=str)
    print(json.dumps(dict(seleccion=seleccion, factibles={k: v["factible"] for k, v in base.items()},
                          tiempo=round(time.time() - t0, 1)), ensure_ascii=False))


def resumir_sensibilidad():
    """Resumen pareado de la sensibilidad respecto del estado de partida (P0) del mismo escenario."""
    import pandas as pd
    e = pd.read_csv(os.path.join(OUT, "sensibilidad_evaluacion.csv"))
    k = ["alpha", "R", "intensidad", "matriz", "adyacencia_min_aristas"]
    p0 = e[e.configuracion == "P0"].set_index(k)
    filas = []
    for c, g in e.groupby("configuracion"):
        g = g.set_index(k)
        d = g.IDL_norm - p0.IDL_norm
        filas.append(dict(configuracion=c, escenarios=len(g), fraccion_IDLnorm_mayor_que_P0=(d > 0).mean(),
                          dIDLnorm_min=d.min(), dIDLnorm_mediana=d.median(), dIDLnorm_max=d.max(),
                          IDLnorm_min=g.IDL_norm.min(), IDLnorm_max=g.IDL_norm.max(),
                          fraccion_IDLorig_fuera_0_1=((g.IDL_orig > 1) | (g.IDL_orig < 0)).mean(),
                          A_min=g.A_cumplidas.min(), A_max=g.A_cumplidas.max(),
                          X_min=g.X_presentes.min(), X_max=g.X_presentes.max()))
    pd.DataFrame(filas).to_csv(os.path.join(OUT, "resumen_sensibilidad_evaluacion.csv"), index=False)
    alt = e[e.configuracion.isin(["C1a", "C2a", "C2b", "C3a"])]
    gan = alt.loc[alt.groupby(k).IDL_norm.idxmax()].configuracion.value_counts()
    gan.rename("escenarios_con_mayor_IDLnorm").to_csv(os.path.join(OUT, "ganadores_sensibilidad_evaluacion.csv"))
    ifo = e.groupby(["configuracion", "intensidad"]).Ifo.mean().unstack()
    ifo.to_csv(os.path.join(OUT, "Ifo_por_intensidad.csv"))

    c = pd.read_csv(os.path.join(OUT, "sensibilidad_construccion.csv"))
    kc = ["lado_celda", "geometria", "PR", "matriz_construccion"]
    p0c = c[c.configuracion == "P0"].set_index(kc)
    filas = []
    for v, g in c.groupby("configuracion"):
        g = g.set_index(kc)
        gf = g[g.factible == True]
        b = p0c.loc[gf.index]
        filas.append(dict(
            configuracion=v, configuraciones=len(g), factibles=int((g.factible == True).sum()),
            dIDLnorm_mediana=(gf.IDL_norm - b.IDL_norm).median(),
            dIDLnorm_min=(gf.IDL_norm - b.IDL_norm).min(),
            fraccion_IDLnorm_mayor_que_P0=((gf.IDL_norm - b.IDL_norm) > 0).mean(),
            A_media=gf.A_cumplidas.mean(), X_media=gf.X_presentes.mean(), X_max=gf.X_presentes.max(),
            fraccion_X_cero=(gf.X_presentes == 0).mean(),
            cambio_LDveh_mediana_pct=(100 * (gf.LD_veh_DU - b.LD_veh_DU) / b.LD_veh_DU).median(),
            fraccion_LDveh_menor_que_P0=((gf.LD_veh_DU - b.LD_veh_DU) < 0).mean(),
            cambio_LDped_mediana_pct=(100 * (gf.LD_ped - b.LD_ped) / b.LD_ped).median(),
            L7ped_mediana=gf.L7_ped.median(), L7ped_P0_mediana=b.L7_ped.median(),
            evac_cruzan7_media=gf.evac_rutas_que_cruzan_7.mean()))
    pd.DataFrame(filas).to_csv(os.path.join(OUT, "resumen_sensibilidad_construccion.csv"), index=False)


if __name__ == "__main__":
    main()
    resumir_sensibilidad()
