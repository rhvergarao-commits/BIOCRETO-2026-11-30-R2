# -*- coding: utf-8 -*-
"""
Auditoria independiente de los calculos del articulo BIOCRETO.

No importa modelo_corelap_BIOCRETO.py. Recalcula con codigo propio:
  A. DAP (desde la tabla del encargo y desde el Excel original).
  B. Matriz relacional, recuentos, TCR y secuencia de seleccion de CORELAP.
  C. Geometria: area del poligono y reticula.
  D. Adyacencias a partir de las distribuciones exportadas.
  E. Ifo, Ifs, Ifs*, IDL, IDL* (escenario base y los 1260 escenarios de evaluacion).
  F. Rutas (Dijkstra propio con SciPy), carga-distancia e indicadores peatonales.
  G. Restricciones H2-H9.
  H. Resumen de la sensibilidad de construccion.
  I. Analisis adicionales de rigor (descomposicion, cotas, concordancia de rangos).

Uso: python auditoria_independiente.py <paquete> <encargo.md> <excel original> <salida>
     python auditoria_independiente.py <paquete> --solo-paquete <salida>
"""
import csv, json, math, os, re, sys, itertools
import numpy as np
import pandas as pd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra, connected_components

SOLO_PAQUETE = len(sys.argv) == 4 and sys.argv[2] == "--solo-paquete"
if SOLO_PAQUETE:
    SAL, _, OUT = sys.argv[1:]
else:
    SAL, PROMPT, XLSX, OUT = sys.argv[1:5]
os.makedirs(OUT, exist_ok=True)
REP = []          # (bloque, comprobacion, esperado, obtenido, ok)


def chk(bloque, nombre, esperado, obtenido, tol=None):
    if tol is None:
        ok = esperado == obtenido
    else:
        ok = (esperado is not None and obtenido is not None and abs(esperado - obtenido) <= tol)
    REP.append(dict(bloque=bloque, comprobacion=nombre, valor_documentado=esperado, valor_recalculado=obtenido,
                    coincide="si" if ok else "NO"))
    return ok


# ----------------------------------------------------------------------------- A. DAP
art = open(os.path.join(SAL, "articulo_BIOCRETO.md"), encoding="utf-8").read()
if SOLO_PAQUETE:
    with open(os.path.join(SAL, "resultados", "dap_registros.csv"), encoding="utf-8") as archivo:
        dap = [dict(N=int(r["N"]), desc=r["descripcion"], q=int(r["cantidad"]),
                    d=None if r["distancia_registrada_m"] == "" else int(r["distancia_registrada_m"]),
                    t=int(r["tiempo_registrado_s"]), c=r["clasificacion"]) for r in csv.DictReader(archivo)]
    assert [r["N"] for r in dap] == list(range(1, 41))
else:
    txt = open(PROMPT, encoding="utf-8").read()
    dap = []
    for m in re.finditer(r"^\| (\d+) \| (.+?) \| (\d+) \| (\d+|No registrada) \| (\d+) \| ([OTIAD]) \|$", txt, re.M):
        n, d, q, dist, t, c = m.groups()
        dap.append(dict(N=int(n), desc=d, q=int(q), d=None if dist == "No registrada" else int(dist), t=int(t), c=c))
    assert len(dap) == 40
    import openpyxl
    ws = openpyxl.load_workbook(XLSX)["DAP"]
    dif_excel = []
    for r in dap:
        row = r["N"] + 19
        q, d, t = ws.cell(row, 4).value, ws.cell(row, 5).value, ws.cell(row, 6).value
        d = None if d == "-" else d
        if (q, d, t) != (r["q"], r["d"], r["t"]):
            dif_excel.append(r["N"])
    chk("A", "DAP del encargo = Excel original (cantidad, distancia, tiempo), filas distintas", [], dif_excel)
    mod = list(csv.DictReader(open(os.path.join(SAL, "resultados", "dap_registros.csv"), encoding="utf-8")))
    dif_mod = [r["N"] for r, m_ in zip(dap, mod)
               if (r["q"], r["d"], r["t"], r["c"]) != (int(m_["cantidad"]), None if m_["distancia_registrada_m"] == "" else int(m_["distancia_registrada_m"]),
                                                       int(m_["tiempo_registrado_s"]), m_["clasificacion"])]
    chk("A", "DAP del modelo = DAP del encargo (cantidad, distancia, tiempo, clase), filas distintas", [], dif_mod)


def S(f, sel=lambda r: True):
    return sum(f(r) for r in dap if sel(r) and f(r) is not None)
tu = lambda r: r["t"] * (r["q"] if r["N"] in (8, 9, 10) else 1)
ta = lambda r: r["t"]
du = lambda r: None if r["d"] is None else r["d"] * (r["q"] if r["N"] in (8, 9) else 1)
da = lambda r: r["d"]
A_exp = {  # cifras del manuscrito (seccion 3.1, Tabla 7, Anexo B) y del encargo (seccion 5)
    "T-U total": (8253, S(tu)), "T-A total": (5373, S(ta)), "D-U total": (477, S(du)), "D-A total": (261, S(da)),
    "8-10 T-U": (3360, S(tu, lambda r: r["N"] in (8, 9, 10))), "8-10 T-A": (480, S(ta, lambda r: r["N"] in (8, 9, 10))),
    "1-28 T-U": (4458, S(tu, lambda r: r["N"] <= 28)), "1-28 T-A": (1578, S(ta, lambda r: r["N"] <= 28)),
    "1-28 D-A": (202, S(da, lambda r: r["N"] <= 28)), "1-28 D-U": (418, S(du, lambda r: r["N"] <= 28)),
    "29-38 s": (2875, S(ta, lambda r: 29 <= r["N"] <= 38)), "29-38 m": (33, S(da, lambda r: 29 <= r["N"] <= 38)),
    "39-40 s": (920, S(ta, lambda r: r["N"] >= 39)), "39-40 m": (26, S(da, lambda r: r["N"] >= 39)),
    "suma cantidades": (58, S(lambda r: r["q"])),
}
tint = (6, 9, 13, 19, 21, 23, 26, 39)
A_exp.update({
    "8 transportes internos T-U s": (1275, S(tu, lambda r: r["N"] in tint)), "8 transportes internos T-A s": (555, S(ta, lambda r: r["N"] in tint)),
    "8 transportes internos D-U m": (246, S(du, lambda r: r["N"] in tint)), "8 transportes internos D-A m": (138, S(da, lambda r: r["N"] in tint)),
})
cl = {"O": (24, 4218, 2058, 207, 99), "T": (11, 3735, 3015, 256, 148), "I": (4, 240, 240, 12, 12), "A": (1, 60, 60, 2, 2), "D": (0, 0, 0, 0, 0)}
for c, e in cl.items():
    sel = lambda r, c=c: r["c"] == c
    A_exp[f"clase {c} (n, T-U, T-A, D-U, D-A)"] = (e, (S(lambda r: 1, sel), S(tu, sel), S(ta, sel), S(du, sel), S(da, sel)))
for k, (e, o) in A_exp.items():
    chk("A", k, e, o)
chk("A", "minutos 8253/5373/4458/1578 s", (137.55, 89.55, 74.30, 26.30), tuple(round(x / 60, 2) for x in (8253, 5373, 4458, 1578)))

# ----------------------------------------------------------------------------- B. Matriz y TCR
if SOLO_PAQUETE:
    tabla1 = art.split("Table: Tabla 1.", 1)[1].split("## 2.3", 1)[0]
    filas = re.findall(r"^\| (\d) [^|]+ \| ((?:[AEIOUX—] \| ){7}[AEIOUX—]) \|", tabla1, re.M)
else:
    filas = re.findall(r"^\| (\d) \| ((?:[AEIOUX—] \| ){7}[AEIOUX—]) \|$", txt, re.M)
M = {}
for i, f in filas:
    for j, v in enumerate(f.split(" | "), 1):
        if v != "—":
            M[(int(i), j)] = v
AREAS = range(1, 9)
PARES = [(i, j) for i in AREAS for j in AREAS if i < j]
chk("B", "pares distintos", 28, len(PARES))
chk("B", "simetria de M0 (pares asimetricos)", 0, sum(M[(i, j)] != M[(j, i)] for i, j in PARES))
cnt = {k: sum(M[p] == k for p in PARES) for k in "AEIOUX"}
chk("B", "recuento A,E,I,O,U,X", {"A": 3, "E": 2, "I": 2, "O": 4, "U": 15, "X": 2}, cnt)
P = json.load(open(os.path.join(SAL, "parametros_BIOCRETO.json"), encoding="utf-8"))
Mj = {tuple(map(int, k.split("-"))): v for k, v in P["matriz_relacional_partida_M0"]["pares"].items()}
chk("B", "M0 del JSON coincide con la matriz de la tabla" if SOLO_PAQUETE else "M0 del JSON coincide con el encargo",
    0, sum(Mj[p] != M[p] for p in PARES))
CR = {"A": 6, "E": 5, "I": 4, "O": 3, "U": 2, "X": 1}
TCR = {i: sum(CR[M[(i, j)]] for j in AREAS if j != i) for i in AREAS}
chk("B", "TCR (Tabla 3)", {1: 20, 2: 25, 3: 25, 4: 18, 5: 20, 6: 16, 7: 19, 8: 17}, TCR)
MR = dict(M)
for k, c in P["revision_tecnica_MR"]["cambios"].items():
    i, j = map(int, k.split("-")); MR[(i, j)] = MR[(j, i)] = c["a"]


def secuencia(Mx, primero_desempate, colocadas=(), excluir=()):
    """Seleccion segun la seccion 2.8 del manuscrito (implementacion propia)."""
    area = {int(k): v for k, v in P["geometria"]["participaciones"]["G-base"].items()}
    T = {i: sum(CR[Mx[(i, j)]] for j in AREAS if j != i) for i in AREAS}
    key = lambda a: (T[a], area[a] if primero_desempate == "area" else 0, -a)
    col, pend, out = list(colocadas), [a for a in AREAS if a not in colocadas and a not in excluir], []
    while pend:
        if not col:
            s, mot = max(pend, key=key), "TCR"
        else:
            s = None
            for niv in "AEIOUX":
                for p in col:
                    c = [a for a in pend if Mx[(p, a)] == niv]
                    if c:
                        s, mot = max(c, key=key), f"{niv}-{p}"; break
                if s: break
        col.append(s); pend.remove(s); out.append((s, mot))
    return out
SEQ = {"C1a": secuencia(M, "id"), "C1b": secuencia(M, "area"), "C2a": secuencia(M, "id", excluir=(7,)),
       "C2b": secuencia(M, "area", excluir=(7,)), "C3": secuencia(M, "id", (1, 2, 3), (7,))}
chk("B", "Tabla 8 C1a", [2, 3, 1, 7, 4, 5, 8, 6], [s for s, _ in SEQ["C1a"]])
chk("B", "Tabla 8 C1b", [3, 2, 1, 4, 7, 5, 8, 6], [s for s, _ in SEQ["C1b"]])
chk("B", "Tabla 8 C2a", [2, 3, 1, 4, 5, 8, 6], [s for s, _ in SEQ["C2a"]])
chk("B", "Tabla 8 C2b", [3, 2, 1, 4, 5, 8, 6], [s for s, _ in SEQ["C2b"]])
chk("B", "Tabla 8 C3", [4, 5, 8, 6], [s for s, _ in SEQ["C3"]])
logc = json.load(open(os.path.join(SAL, "resultados", "registro_construccion_corelap.json"), encoding="utf-8"))
for v in ("C1a", "C1b", "C2a", "C2b"):
    chk("B", f"registro CORELAP {v}: orden", [s for s, _ in SEQ[v]], [int(x["area"]) for x in logc[v] if x.get("modo") == "CORELAP"])

# ----------------------------------------------------------------------------- C. Geometria
poly = np.array(P["geometria"]["contorno_rel"])
nat = np.array([(1710, 27824), (11507, 2493), (24127, 16219), (23926, 16840), (16387, 36563), (4835, 29444)], float)
norm = np.c_[100 * (nat[:, 0] - 1710) / 22417, 100 * (nat[:, 1] - 2493) / 22417]
chk("C", "contorno normalizado = transformacion del nativo (dif. maxima)", 0.0, float(np.abs(norm - poly).max()), 6e-6)
x, y = poly[:, 0], poly[:, 1]
area = 0.5 * abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))
chk("C", "area del poligono (u.r.^2)", 8134.61, round(area, 2))
chk("C", "altura maxima (u.r.)", 151.98, round(float(y.max() - y.min()), 2))


def dentro(px, py):
    c = False
    n = len(poly)
    for k in range(n):
        x1, y1 = poly[k]; x2, y2 = poly[(k + 1) % n]
        if (y1 > py) != (y2 > py) and px < (x2 - x1) * (py - y1) / (y2 - y1) + x1:
            c = not c
    return c
h = 2.5
xs = np.arange(x.min() + h / 2, x.max(), h); ys = np.arange(y.min() + h / 2, y.max(), h)
mias = sorted((round(a, 4), round(b, 4)) for a in xs for b in ys if dentro(a, b))
G = json.load(open(os.path.join(SAL, "resultados", "geometria_y_distribuciones.json")))
XY = np.array(G["xy"]); IJ = np.array(G["ij"]); N = len(XY)
chk("C", "celdas de 2.5 u.r. dentro del contorno (ray casting propio)", 1302, len(mias))
chk("C", "mismas celdas que el modelo", True, mias == sorted(map(tuple, XY.round(4).tolist())))
tot = sum(P["geometria"]["participaciones"]["G-base"].values())
cuota = {a: N * P["geometria"]["participaciones"]["G-base"][str(a)] / tot for a in AREAS}
base = {a: math.floor(cuota[a]) for a in AREAS}
for a in sorted(AREAS, key=lambda a: (-(cuota[a] - base[a]), a))[:N - sum(base.values())]:
    base[a] += 1
chk("C", "celdas por area (mayor residuo)", {int(k): v for k, v in G["objetivos"].items()}, base)

# ----------------------------------------------------------------------------- D. Adyacencias
pos = {tuple(ij): k for k, ij in enumerate(IJ.tolist())}
E4 = [(k, pos[(i + 1, j)]) for k, (i, j) in enumerate(IJ.tolist()) if (i + 1, j) in pos] + \
     [(k, pos[(i, j + 1)]) for k, (i, j) in enumerate(IJ.tolist()) if (i, j + 1) in pos]
E4 = np.array(E4)
LAB = {k: np.array(v) for k, v in G["distribuciones"].items() if v is not None}


def frontera(lab):
    Fm = np.zeros((9, 9), int)
    a, b = lab[E4[:, 0]], lab[E4[:, 1]]
    for u, v in zip(a[a != b], b[a != b]):
        Fm[u, v] += 1; Fm[v, u] += 1
    return Fm
FR = {k: frontera(v) for k, v in LAB.items()}
for k in LAB:
    chk("D", f"{k}: matriz de aristas compartidas = exportada", True, bool((FR[k] == np.array(G["fronteras"][k])).all()))
tabla_contactos = art.split("Table: Tabla B4.", 1)[1].split("## B.5", 1)[0]
for k, kk in (("P0", "P0"), ("C1a", "C1a"), ("C1b", "C1b (no factible)"), ("C2a", "C2a"), ("C2b", "C2b"), ("C3a", "C3")):
    m = re.search(r"^\| " + re.escape(kk) + r" \| (\d+) \| (.+) \|$", tabla_contactos, re.M)
    lista = sorted(tuple(map(int, t.split("–"))) for t in re.findall(r"(\d–\d) \(", m.group(2)))
    letras = re.findall(r"\d–\d \((.)\)", m.group(2))
    mia = [p for p in PARES if FR[k][p] >= 1]
    chk("D", f"Tabla B4 {kk}: lista de pares adyacentes", mia, lista)
    chk("D", f"Tabla B4 {kk}: numero de pares y letras M0", (len(mia), [M[p] for p in mia]), (int(m.group(1)), letras))

# ----------------------------------------------------------------------------- E. IDL
ESC = P["escalas"]["R_IDL"]; INT = P["flujos_por_pedido"]


def idl(Fm, Mx, Rn, it, alpha, kmin):
    X = {p: int(Fm[p] >= kmin) for p in PARES}
    Rw = {p: ESC[Rn][Mx[p]] for p in PARES}
    T = {p: 0.0 for p in PARES}
    for k, v in INT[it].items():
        if k.startswith("_"): continue
        T[tuple(sorted(map(int, k.split("-"))))] += v
    Ifo = 100 * sum(T[p] * X[p] for p in PARES) / sum(T.values())
    Ssum = sum(Rw[p] * X[p] for p in PARES)
    sR = sum(Rw.values()); Smax = sum(v for v in Rw.values() if v > 0); Smin = sum(v for v in Rw.values() if v < 0)
    Ifs = 100 * Ssum / sR; Ifn = 100 * (Ssum - Smin) / (Smax - Smin)
    return dict(Ifo=Ifo, Ifs_orig=Ifs, Ifs_norm=Ifn, IDL_orig=(alpha * Ifo + (1 - alpha) * Ifs) / 100,
                IDL_norm=(alpha * Ifo + (1 - alpha) * Ifn) / 100, S=Ssum, sR=sR, Smax=Smax, Smin=Smin,
                A_cumplidas=sum(X[p] for p in PARES if Mx[p] == "A"), X_presentes=sum(X[p] for p in PARES if Mx[p] == "X"))
RES = {r["configuracion"]: r for r in csv.DictReader(open(os.path.join(SAL, "resultados_BIOCRETO.csv"), encoding="utf-8"))}
BASE = {k: idl(FR[k], M, "PG10", "F-DU", 0.5, 1) for k in LAB}
for k in LAB:
    for c in ("Ifo", "Ifs_orig", "Ifs_norm", "IDL_orig", "IDL_norm", "A_cumplidas", "X_presentes"):
        chk("E", f"{k} base: {c}", round(float(RES[k][c]), 6), round(float(BASE[k][c]), 6), 1e-6)
chk("E", "rango de Ifs original con M0 y PG10 (%)", (-58.8, 158.8), (round(100 * -20 / 34, 1), round(100 * 54 / 34, 1)))
sv = pd.read_csv(os.path.join(SAL, "resultados", "sensibilidad_evaluacion.csv"))
dmax = 0.0
for r in sv.itertuples():
    e = idl(FR[r.configuracion], M if r.matriz == "M0" else MR, r.R, r.intensidad, r.alpha, r.adyacencia_min_aristas)
    dmax = max(dmax, abs(e["IDL_norm"] - r.IDL_norm), abs(e["IDL_orig"] - r.IDL_orig), abs(e["Ifo"] - r.Ifo),
               abs(e["A_cumplidas"] - r.A_cumplidas), abs(e["X_presentes"] - r.X_presentes))
chk("E", f"sensibilidad de evaluacion: {len(sv)} filas recalculadas, diferencia maxima", 0.0, dmax, 1e-6)
kk = ["alpha", "R", "intensidad", "matriz", "adyacencia_min_aristas"]
p0 = sv[sv.configuracion == "P0"].set_index(kk).IDL_norm
t11 = {"C1a": (0.138, 0.326), "C2a": (0.191, 0.403), "C2b": (0.337, 0.562), "C3a": (0.045, 0.191)}
for c, e in t11.items():
    d = sv[sv.configuracion == c].set_index(kk).IDL_norm - p0
    chk("E", f"Tabla 11 {c}: escenarios con IDL* > P0, dif. minima y mediana", (180,) + e, (int((d > 0).sum()), round(d.min(), 3), round(d.median(), 3)))
alt = sv[sv.configuracion.isin(["C1a", "C2a", "C2b", "C3a"])]
gan = alt.loc[alt.groupby(kk).IDL_norm.idxmax()].configuracion.value_counts().to_dict()
chk("E", "ganadores por IDL* en 180 escenarios", {"C2b": 176, "C2a": 4}, gan)
for c, e in (("C2b", 70.0), ("P0", 14.4)):
    g = sv[sv.configuracion == c]
    chk("E", f"{c}: % de escenarios con IDL original fuera de [0,1]", e, round(100 * ((g.IDL_orig > 1) | (g.IDL_orig < 0)).mean(), 1))
txt_alpha = {("C2b", .25): .937, ("C2b", .75): .918, ("P0", .25): .299, ("P0", .75): .221, ("C3a", .25): .627, ("C3a", .75): .421}
for (c, a), e in txt_alpha.items():
    chk("E", f"seccion 3.5: IDL* de {c} con alpha={a}", e, round(idl(FR[c], M, "PG10", "F-DU", a, 1)["IDL_norm"], 3))
chk("E", "seccion 3.5: IDL* de C3 con TM-TU / TM-TA", (0.528, 0.739),
    (round(idl(FR["C3a"], M, "PG10", "TM-TU", .5, 1)["IDL_norm"], 3), round(idl(FR["C3a"], M, "PG10", "TM-TA", .5, 1)["IDL_norm"], 3)))
uno = [idl(FR["C2b"], M, "PG10", "F-DU", a, 1)["IDL_norm"] for a in (.25, .5, .75)] + \
      [idl(FR["C2b"], M, "PG10", i, .5, 1)["IDL_norm"] for i in ("F-DU", "F-DA", "TM-TU", "TM-TA", "F-DU-S")] + \
      [idl(FR["C2b"], M, r, "F-DU", .5, 1)["IDL_norm"] for r in ESC]
chk("E", "seccion 3.5: rango de IDL* de C2b variando un factor", (0.873, 0.957), (round(min(uno), 3), round(max(uno), 3)))

# ----------------------------------------------------------------------------- F. Rutas
i_, j_ = IJ[:, 0], IJ[:, 1]
DIAG = []
for k, (i, j) in enumerate(IJ.tolist()):
    for di, dj in ((1, 1), (1, -1)):
        if (i + di, j + dj) in pos and (i + di, j) in pos and (i, j + dj) in pos:
            DIAG.append((k, pos[(i + di, j + dj)], pos[(i + di, j)], pos[(i, j + dj)]))
DIAG = np.array(DIAG)
ACC = int(np.argmin(np.hypot(XY[:, 0] - P["geometria"]["acceso_rel"][0], XY[:, 1] - P["geometria"]["acceso_rel"][1])))
chk("F", "celda de acceso", G["acceso"], ACC)


def ruta(lab, o, d, perm, costo):
    u = np.r_[E4[:, 0], DIAG[:, 0]]; v = np.r_[E4[:, 1], DIAG[:, 1]]
    L = np.r_[np.full(len(E4), h), np.full(len(DIAG), h * math.sqrt(2))]
    ok = perm[u] & perm[v]
    ok[len(E4):] &= perm[DIAG[:, 2]] & perm[DIAG[:, 3]]
    w = L * 0.5 * (costo[u] + costo[v])
    g = coo_matrix((w[ok], (u[ok], v[ok])), shape=(N, N))
    dist, pred = dijkstra(g, directed=False, indices=o, return_predecessors=True)
    if not np.isfinite(dist[d]):
        return None
    cam = [d]
    while cam[-1] != o:
        cam.append(int(pred[cam[-1]]))
    cam = cam[::-1]
    Lg = L7 = 0.0; ent = int(lab[cam[0]] == 7)
    for a, b in zip(cam[:-1], cam[1:]):
        s = math.hypot(*(XY[a] - XY[b])); Lg += s; L7 += s * 0.5 * (int(lab[a] == 7) + int(lab[b] == 7))
        ent += int(lab[b] == 7 and lab[a] != 7)
    return dict(L=Lg, L7=L7, ent=ent, costo=float(dist[d]))


def indicadores(lab, pen=2.0):
    tp = {}
    for a in AREAS:
        cel = np.where(lab == a)[0]; c = XY[cel].mean(axis=0)
        tp[a] = int(cel[np.argmin(np.hypot(XY[cel, 0] - c[0], XY[cel, 1] - c[1]))])
    tp["acceso"] = ACC
    g = lambda z: tp[z if z == "acceso" else int(z)]
    out = {"tp": tp}
    veh = {}
    for o, d, f, _ in P["rutas"]["vehiculares"]:
        perm = np.isin(lab, [3, 7] + [int(z) for z in (o, d) if z != "acceso"]); perm[ACC] = True
        veh[(o, d)] = ruta(lab, g(o), g(d), perm, np.ones(N))
    costo = np.where(lab == 7, pen, 1.0)
    def peat(o, d):
        perm = ~np.isin(lab, [1, 2])
        for z in (o, d):
            if z != "acceso": perm |= lab == int(z)
        perm[ACC] = True
        return ruta(lab, g(o), g(d), perm, costo)
    ped = [(f, peat(o, d)) for o, d, f, _ in P["rutas"]["peatonales"]]
    eva = [(o, d, peat(o, d)) for o, d in P["rutas"]["evacuacion"]]
    L = lambda r: r["L"] if r else float("nan")
    out.update(d_acceso_3=L(veh[("acceso", "3")]), d_cargador_1_2=L(veh[("1", "2")]),
               d_acceso_1=L(veh[("acceso", "1")]), d_acceso_2=L(veh[("acceso", "2")]))
    out["LD_veh_DU"] = 3 * out["d_acceso_3"] + 14 * out["d_cargador_1_2"]
    out["LD_veh_DA"] = 3 * out["d_acceso_3"] + 2 * out["d_cargador_1_2"]
    out["LD_ped"] = sum(f * L(r) for f, r in ped)
    out["L7_ped"] = sum(f * (r["L7"] if r else float("nan")) for f, r in ped)
    out["cruces_ped"] = sum(f * (r["ent"] if r else 0) for f, r in ped)
    out["evac_rutas_que_cruzan_7"] = sum(1 for o, d, r in eva if d == "8" and r and r["ent"] > 0)
    out["d_8_acceso"] = L(next(r for o, d, r in eva if o == "8"))
    out["rutas_conectadas"] = sum(r is not None for r in list(veh.values()) + [r for _, r in ped] + [r for *_, r in eva])
    perm = ~np.isin(lab, [1, 2, 3]); perm[ACC] = True
    out["H8"] = ruta(lab, tp[8], ACC, perm, np.ones(N)) is not None
    out["H7"] = all(r is not None for r in veh.values())
    out["H9"] = all(r is not None for _, r in ped) and all(r is not None for *_, r in eva)
    return out
IND = {k: indicadores(v) for k, v in LAB.items()}
for k in LAB:
    chk("F", f"{k}: puntos de transferencia", {str(a): b for a, b in IND[k]["tp"].items()}, G["rutas"][k]["tp"])
    for c in ("d_acceso_3", "d_cargador_1_2", "LD_veh_DU", "LD_veh_DA", "LD_ped", "L7_ped", "cruces_ped",
              "evac_rutas_que_cruzan_7", "d_8_acceso", "rutas_conectadas"):
        e = RES[k][c]
        e = None if e in ("", "nan") else float(e)
        o = IND[k][c]; o = None if (isinstance(o, float) and math.isnan(o)) else float(o)
        if e is None and o is None:
            chk("F", f"{k}: {c}", "sin ruta", "sin ruta")
        else:
            chk("F", f"{k}: {c}", None if e is None else round(e, 4), None if o is None else round(o, 4), 1e-4)
t10 = {"C1a": (-64.6, -56.8, -58.4), "C2a": (-41.2, 25.9, -69.8), "C2b": (-56.7, -31.0, -62.9), "C3a": (11.6, 40.1, -69.1)}
for k, e in t10.items():
    o = tuple(round(100 * (IND[k][c] - IND["P0"][c]) / IND["P0"][c], 1) for c in ("LD_veh_DU", "LD_veh_DA", "LD_ped"))
    chk("F", f"Tabla 10 {k}: cambio % de LDveh D-U, LDveh D-A y LDped", e, o)

# ----------------------------------------------------------------------------- G. Restricciones
def conexa(mask):
    idx = np.where(mask)[0]
    if len(idx) == 0: return True
    loc = -np.ones(N, int); loc[idx] = np.arange(len(idx))
    ok = mask[E4[:, 0]] & mask[E4[:, 1]]
    g = coo_matrix((np.ones(ok.sum()), (loc[E4[ok, 0]], loc[E4[ok, 1]])), shape=(len(idx), len(idx)))
    return connected_components(g, directed=False)[0] == 1
for k, lab in LAB.items():
    obj = {int(a): v for a, v in G["objetivos"].items()}
    r = dict(H2=bool((lab > 0).all()) and all(int((lab == a).sum()) == obj[a] for a in AREAS),
             H3=all(conexa(lab == a) for a in AREAS), H4=bool(lab[ACC] == 7),
             H5=bool(FR[k][7, 1] >= 1 and FR[k][7, 3] >= 1), H6=bool(FR[k][2, 3] >= 1),
             H7=IND[k]["H7"], H8=IND[k]["H8"], H9=IND[k]["H9"])
    doc = {hh: RES[k][next(c for c in RES[k] if c.startswith(hh + "_"))] == "True" for hh in r}
    chk("G", f"{k}: restricciones H2-H9", doc, r)
    chk("G", f"{k}: factible", RES[k]["factible"] == "True", all(r.values()))
for k in ("C1a", "C2a", "C2b", "C3a"):
    chk("G", f"celdas que cambian de area {k} vs P0", {"C1a": 1133, "C2a": 1108, "C2b": 1154, "C3a": 525}[k], int((LAB[k] != LAB["P0"]).sum()))
chk("G", "C3a = C3b", 0, int((LAB["C3a"] != LAB["C3b"]).sum()))

# ----------------------------------------------------------------------------- H. Sensibilidad de construccion
sc = pd.read_csv(os.path.join(SAL, "resultados", "sensibilidad_construccion.csv"))
kc = ["lado_celda", "geometria", "PR", "matriz_construccion"]
chk("H", "reconstrucciones", 28, len(sc[kc].drop_duplicates()))
b = sc[sc.configuracion == "P0"].set_index(kc)
t11r = {"C1a": (10, 0.088, 0.474, 1.20, 0, -66.3, -44.9), "C2a": (28, 0.100, 0.527, 1.61, 3, -58.3, -67.6),
        "C2b": (28, 0.100, 0.534, 1.46, 2, -60.3, -67.6), "C3a": (28, 0.147, 0.260, 1.21, 0, 11.2, -70.5)}
extra = {}
for c, e in t11r.items():
    g = sc[(sc.configuracion == c) & (sc.factible == True)].set_index(kc)
    bb = b.loc[g.index]
    d = g.IDL_norm - bb.IDL_norm
    o = (len(g), round(d.min(), 3), round(d.median(), 3), round(g.X_presentes.mean(), 2), int((g.X_presentes == 0).sum()),
         round((100 * (g.LD_veh_DU - bb.LD_veh_DU) / bb.LD_veh_DU).median(), 1), round((100 * (g.LD_ped - bb.LD_ped) / bb.LD_ped).median(), 1))
    chk("H", f"Tabla 11 {c}: factibles, dIDL* min, mediana, X media, X=0, dLDveh %, dLDped %", e, o)
    pv = 100 * (g.LD_veh_DU - bb.LD_veh_DU) / bb.LD_veh_DU
    extra[c] = dict(dIDL_pos=int((d > 0).sum()), LDveh_min=round(pv.min(), 1), LDveh_max=round(pv.max(), 1),
                    L7_max=round(g.L7_ped.max(), 2), L7_cero=int((g.L7_ped == 0).sum()), cruces_max=int(g.cruces_ped.max()),
                    evac_cruzan7_max=int(g.evac_rutas_que_cruzan_7.max()), evac_cero=int((g.evac_rutas_que_cruzan_7 == 0).sum()),
                    A_min=int(g.A_cumplidas.min()), n=len(g))
chk("H", "C1b factible en", 8, int(((sc.configuracion == "C1b") & (sc.factible == True)).sum()))
chk("H", "mediana de L7 peatonal en P0", 83.18, round(b.L7_ped.median(), 2))
g2 = sc[(sc.configuracion == "C2b") & (sc.X_presentes == 0)]
chk("H", "C2b con X=0: lado de celda y participaciones", [(2.5, "G-base")], sorted(set(zip(g2.lado_celda, g2.geometria))))

# ----------------------------------------------------------------------------- I. Analisis adicionales
AD = {"sens_construccion_extremos": extra}
# I1. Descomposicion de LDveh D-U
AD["LDveh_descomposicion"] = {k: dict(cargador=round(14 * IND[k]["d_cargador_1_2"], 2), mixer=round(3 * IND[k]["d_acceso_3"], 2),
                                      fraccion_cargador=round(14 * IND[k]["d_cargador_1_2"] / IND[k]["LD_veh_DU"], 3))
                              for k in ("P0", "C1a", "C2a", "C2b", "C3a")}
# I2. Escala implicita u.r./m entre recorridos del DAP y rutas del modelo en P0
lab = LAB["P0"]; tp = IND["P0"]["tp"]
def L_(o, d, perm, costo=np.ones(N)):
    return ruta(lab, tp[o], tp[d], perm, costo)["L"]
pv = np.isin(lab, [1, 2, 3, 7]); pp = lambda *z: (~np.isin(lab, [1, 2])) | np.isin(lab, z)
c7 = np.where(lab == 7, 2.0, 1.0)
AD["escala_implicita_P0"] = {
    "cargador 1-2 (DAP 8/9: 18 m)": round(IND["P0"]["d_cargador_1_2"] / 18, 2),
    "mixer acceso-3 (DAP 6: 25 m)": round(IND["P0"]["d_acceso_3"] / 25, 2),
    "ayudante 2-5 (DAP 19: 16 m)": round(L_(2, 5, pp(2, 5), c7) / 16, 2),
    "retorno 5-3 (DAP 21: 14 m)": round(L_(5, 3, pp(5, 3), c7) / 14, 2),
    "calidad 4-3 (DAP 23/26: 21 m)": round(L_(4, 3, pp(4, 3), c7) / 21, 2)}
AD["distancia_referencias_1_2_ur"] = round(math.dist(P["geometria"]["referencias_rel"]["1"], P["geometria"]["referencias_rel"]["2"]), 2)
AD["frontera_minima_entre_celdas_1_y_2_en_P0_ur"] = round(float(min(np.hypot(*(XY[a] - XY[b])) for a in np.where(lab == 1)[0] for b in np.where(lab == 2)[0])), 2)
# I3. Cotas Smax/Smin: el grafo de pares positivos es plano?
import networkx as nx
gp = nx.Graph([p for p in PARES if ESC["PG10"][M[p]] > 0])
AD["grafo_pares_positivos_M0"] = dict(aristas=gp.number_of_edges(), plano=nx.check_planarity(gp)[0])
# I4. Concordancia de orden IDL original vs IDL* en los 180 escenarios (4 alternativas + P0)
conf = ["P0", "C1a", "C2a", "C2b", "C3a"]
piv_n = sv[sv.configuracion.isin(conf)].pivot_table(index=kk, columns="configuracion", values="IDL_norm")
piv_o = sv[sv.configuracion.isin(conf)].pivot_table(index=kk, columns="configuracion", values="IDL_orig")
igual = sum(list(piv_n.loc[i].sort_values().index) == list(piv_o.loc[i].sort_values().index) for i in piv_n.index)
AD["orden_IDLorig_igual_a_IDLnorm"] = f"{igual}/{len(piv_n)}"
AD["P0_ultimo_con_IDL_original"] = f"{int((piv_o.idxmin(axis=1) == 'P0').sum())}/{len(piv_o)}"
AD["orden_base_criterio"] = sorted(["C1a", "C2a", "C2b", "C3a"], key=lambda k: (BASE[k]["X_presentes"], -BASE[k]["A_cumplidas"], -BASE[k]["IDL_norm"]))
# I5. Peso efectivo de la componente cualitativa: pendiente de IDL respecto de S
AD["pendiente_por_unidad_de_S"] = dict(IDL_original=round(0.5 / 34, 5), IDL_norm=round(0.5 / 74, 5), razon=round(34 / 74, 3))
# I6. Intensidad TM si el tiempo de la actividad 8 (retorno del cargador) se contara como transporte
INT["TM-TU-8y9"] = dict(INT["TM-TU"], **{"1-2": 1680}); INT["TM-TA-8y9"] = dict(INT["TM-TA"], **{"1-2": 240})
AD["IDLnorm_TM_con_act8"] = {k: {i: round(idl(FR[k], M, "PG10", i, .5, 1)["IDL_norm"], 3) for i in ("TM-TU", "TM-TU-8y9", "TM-TA", "TM-TA-8y9")}
                             for k in ("P0", "C1a", "C2a", "C2b", "C3a")}
# I7. Sensibilidad a la penalizacion peatonal del area 7 (no evaluada en el manuscrito)
AD["penalizacion_peatonal"] = {}
for pen in (1.0, 1.5, 2.0, 3.0, 5.0):
    AD["penalizacion_peatonal"][str(pen)] = {k: dict(LD_ped=round(x["LD_ped"], 2), L7_ped=round(x["L7_ped"], 2), cruces=x["cruces_ped"],
                                                    evac7=x["evac_rutas_que_cruzan_7"])
                                             for k in ("P0", "C1a", "C2a", "C2b", "C3a") for x in [indicadores(LAB[k], pen)]}
# I8. Unicidad de rutas peatonales: costo penalizado identico con distinta L (empates)
AD["nota_empates"] = "L y L7 se informan sobre una ruta de costo minimo; ver comparacion F (coinciden con el modelo)."
# I9. Compacidad de las huellas (perimetro en aristas / perimetro del cuadrado de igual area)
def comp(lab, a):
    cel = set(np.where(lab == a)[0].tolist()); n = len(cel)
    inter = sum(1 for u, v in E4.tolist() if u in cel and v in cel)
    per = 4 * n - 2 * inter
    return round(per / (4 * math.sqrt(n)), 2)
AD["indice_de_forma_perimetro_relativo"] = {k: {a: comp(LAB[k], a) for a in AREAS} for k in ("P0", "C1a", "C2a", "C2b", "C3a")}

json.dump(AD, open(os.path.join(OUT, "analisis_adicionales.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
pd.DataFrame(REP).to_csv(os.path.join(OUT, "comprobaciones.csv"), index=False)
no = [r for r in REP if r["coincide"] == "NO"]
print(f"{len(REP)} comprobaciones; discrepancias: {len(no)}")
if SOLO_PAQUETE:
    print("Alcance: transcripciones y salidas del paquete. Comparación con fuentes primarias omitida.")
for r in no:
    print("  NO:", r["bloque"], r["comprobacion"], "| doc:", r["valor_documentado"], "| recalc:", r["valor_recalculado"])
print(json.dumps(AD, ensure_ascii=False, indent=1, default=str))
