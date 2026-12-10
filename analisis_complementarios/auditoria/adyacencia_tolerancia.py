# Sensibilidad del IDL* a la definicion de adyacencia: frontera compartida (articulo) frente a "frontera a traves
# de un pasillo" (Perez Gosende admite fronteras fisicas o imaginarias, p. ej. un pasillo): dos areas se consideran
# adyacentes si alguna pareja de sus celdas esta a <= tol u.r. (centro a centro). tol = 2.5 equivale a la regla del articulo.
import json, numpy as np, sys
SAL = sys.argv[1]
P = json.load(open(f"{SAL}/parametros_BIOCRETO.json")); G = json.load(open(f"{SAL}/resultados/geometria_y_distribuciones.json"))
XY = np.array(G["xy"]); A = range(1, 9); PARES = [(i, j) for i in A for j in A if i < j]
M = {tuple(map(int, k.split("-"))): v for k, v in P["matriz_relacional_partida_M0"]["pares"].items()}
R = P["escalas"]["R_IDL"]["PG10"]; T = {p: 0 for p in PARES}
for k, v in P["flujos_por_pedido"]["F-DU"].items(): T[tuple(sorted(map(int, k.split("-"))))] += v
Rw = {p: R[M[p]] for p in PARES}; Smax = sum(v for v in Rw.values() if v > 0); Smin = sum(v for v in Rw.values() if v < 0)
print("tol(u.r.)  " + "  ".join(f"{c:>18s}" for c in ["P0", "C1a", "C2a", "C2b", "C3a"]))
for tol in (2.5, 3.6, 5.0, 7.5, 10.0):
    fila = []
    for c in ["P0", "C1a", "C2a", "C2b", "C3a"]:
        lab = np.array(G["distribuciones"][c]); X = {}
        for i, j in PARES:
            a, b = XY[lab == i], XY[lab == j]
            d = np.sqrt(((a[:, None, :] - b[None, :, :]) ** 2).sum(-1)).min()
            X[(i, j)] = int(d <= tol + 1e-9)
        Ifo = 100 * sum(T[p] * X[p] for p in PARES) / sum(T.values()); S = sum(Rw[p] * X[p] for p in PARES)
        idl = (0.5 * Ifo + 0.5 * 100 * (S - Smin) / (Smax - Smin)) / 100
        fila.append(f"{idl:.3f} A{sum(X[p] for p in PARES if M[p]=='A')} X{sum(X[p] for p in PARES if M[p]=='X')}")
    print(f"{tol:8.1f}  " + "  ".join(f"{s:>18s}" for s in fila))
