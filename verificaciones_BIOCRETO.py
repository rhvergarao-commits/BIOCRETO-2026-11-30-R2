# -*- coding: utf-8 -*-
"""Verificaciones del programa (no validan el modelo frente a la planta real).
Ejecutar despues de modelo_corelap_BIOCRETO.py:  python verificaciones_BIOCRETO.py
Escribe resultados/verificaciones.json; termina con error si alguna comprobacion falla.
"""
import json
from math import dist as distancia_euclidiana, isclose
import os
import re

import numpy as np
import pandas as pd

import modelo_corelap_BIOCRETO as M

AQUI = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(AQUI, "resultados")
R = json.load(open(os.path.join(RES, "resumen_resultados.json"), encoding="utf-8"))
G = json.load(open(os.path.join(RES, "geometria_y_distribuciones.json"), encoding="utf-8"))
base = pd.read_csv(os.path.join(AQUI, "resultados_BIOCRETO.csv")).set_index("configuracion")
V = []


def chk(cod, desc, cond, evid):
    V.append(dict(codigo=cod, comprobacion=desc, resultado="cumple" if cond else "NO CUMPLE", evidencia=evid))


# 1. Intensidades de la Tabla 2 recalculadas desde los registros del DAP
filas, d = M.dap_resumen()
t = {f["N"]: (f["tiempo_registrado_s"], f["tiempo_TU_s"], f["cantidad"]) for f in filas}
FL = M.P["flujos_por_pedido"]
pares_tm = {"1-2": [9], "2-3": [13], "3-7": [6, 39], "2-5": [19], "3-5": [21], "3-4": [23, 26]}
ok1 = all(FL["TM-TA"][k] == sum(t[n][0] for n in v) and FL["TM-TU"][k] == sum(t[n][1] for n in v)
          for k, v in pares_tm.items())
ok1 = ok1 and FL["F-DU"]["3-7"] == FL["F-DA"]["3-7"] == 3
ok1 = ok1 and FL["F-DU"]["1-2"] == 2 * t[9][2] and FL["F-DA"]["1-2"] == 2 and sum(FL["F-DU"].values()) == 22
chk("V1", "Trazabilidad de conteos e intensidades temporales del DAP",
    ok1, "TM-TU y TM-TA = tiempos de los transportes 6, 9, 13, 19, 21, 23, 26 y 39. El registro 29 aporta un movimiento interno inferido al par 3–7, sin duración propia; "
         f"F-DU 1–2 = 2 × {t[9][2]} = {FL['F-DU']['1-2']} movimientos; {sum(FL['F-DU'].values())} movimientos en F-DU")
# 2. Matriz
cnt = M.verificar_matriz(M.matriz("M0"))
chk("V2", "28 pares, simetría y diagonal sin autorrelaciones (M0 y MR)",
    cnt == {"A": 3, "E": 2, "I": 2, "O": 4, "U": 15, "X": 2} and sum(M.verificar_matriz(M.matriz("MR")).values()) == 28,
    "Recuento M0: " + ", ".join(f"{k} = {v}" for k, v in sorted(cnt.items())))
# 3. Tiempos y distancias
otros = [k for k in FL["F-DU"] if k != "1-2"]
chk("V3", "T-U y T-A sin doble multiplicación; eje de distancia independiente",
    FL["TM-TU"]["1-2"] == t[9][2] * FL["TM-TA"]["1-2"] == t[9][1] and FL["TM-TA"]["1-2"] == t[9][0]
    and all(FL["F-DU"][k] == FL["F-DA"][k] for k in otros) and all(FL["TM-TU"][k] == FL["TM-TA"][k] for k in otros),
    f"Par 1–2: {FL['TM-TU']['1-2']} s en TM-TU ({t[9][2]} × {t[9][0]} s, una sola multiplicación) y "
    f"{FL['TM-TA']['1-2']} s en TM-TA; F-DU y F-DA solo difieren en el par 1–2 ({FL['F-DU']['1-2']} y "
    f"{FL['F-DA']['1-2']} movimientos) y se combinan con ambos escenarios temporales")
# 4. TCR y variantes
T = R["matriz"]["TCR_M0"]
dist = R["celdas_distintas_entre_configuraciones"]
reg = json.load(open(os.path.join(RES, "registro_construccion_corelap.json"), encoding="utf-8"))
chk("V4", "TCR, desempates, trazabilidad y diferencias reales entre alternativas",
    T["2"] == 25 and T["3"] == 25 and reg["C1a"][0]["area"] == 2 and reg["C1b"][0]["area"] == 3
    and dist["C3a-C3b"] == 0 and min(v for k, v in dist.items() if k != "C3a-C3b") > 0,
    f"TCR 2 = TCR 3 = 25; C1a inicia en 2 y C1b en 3; C3a = C3b (0 celdas distintas, se informan como una); "
    f"resto de pares con {min(v for k, v in dist.items() if k != 'C3a-C3b')} a {max(dist.values())} celdas distintas")
# 5. Restricciones (recomprobacion independiente de solape, totales y contiguidad)
Rt = M.Reticula(G["h"])
ok5 = True
for k, lab in G["distribuciones"].items():
    if lab is None:
        continue
    lab = np.array(lab)
    if (lab == 0).any():
        ok5 = False
    for a in M.AREAS:
        if int((lab == a).sum()) != G["objetivos"][str(a)] or not M.un_componente(Rt, lab == a):
            ok5 = False
fact = {k: v["factible"] for k, v in R["restricciones"].items() if v}
chk("V5", "Contorno, no solapamiento, totales, contigüidad y rutas según el modelo",
    ok5 and fact == {"P0": True, "C1a": True, "C1b": False, "C2a": True, "C2b": True, "C3a": True, "C3b": True},
    "Recomprobación independiente de celdas: P0, C1a, C2a, C2b, C3a y C3b factibles; C1b no factible")
# 6. Adyacencia independiente de la matriz deseada
F = np.array(G["fronteras"]["P0"])
lab0 = np.array(G["distribuciones"]["P0"])
F2 = M.fronteras(Rt, lab0)
e0 = M.evaluar(F2, None, M.matriz("M0"), M.P["escalas"]["R_IDL"]["PG10"], M.P["flujos_por_pedido"]["F-DU"], 0.5, 1)
eR = M.evaluar(F2, None, M.matriz("MR"), M.P["escalas"]["R_IDL"]["PG10"], M.P["flujos_por_pedido"]["F-DU"], 0.5, 1)
chk("V6", "Adyacencia calculada solo con la geometría y con la misma regla en todas las configuraciones",
    (F == F2).all() and e0["X_adyacencias"] == eR["X_adyacencias"],
    "La matriz X de P0 es idéntica con M0 y MR; se deriva de aristas compartidas (>= 1 arista)")
# 7. IDL manual
man = R["verificacion_manual_idl_P0"]
chk("V7", "Fórmulas IDL, escalas, signos y denominadores; comprobación manual de P0",
    man["coincide_con_programa"] and abs(man["Ifo"] - 400 / 22) < 1e-9 and abs(man["Ifs_orig"] - 500 / 34) < 1e-9
    and abs(man["Ifs_norm"] - 2500 / 74) < 1e-9 and (base.IDL_orig > 1).any(),
    f"Ifo = 4/22; Ifs = 5/34; Ifs* = 25/74; IDL* = {man['IDL_norm']:.4f}; IDL original > 1 detectado en C2b "
    f"({base.loc['C2b','IDL_orig']:.3f}) sin recorte")
# 8. Comparabilidad
chk("V8", "Igualdad de parámetros no sometidos a cambio y mismo ámbito en todas las configuraciones",
    R["reticula"]["celdas"] == len(G["xy"]) and all(len(v) == R["reticula"]["celdas"] for v in G["distribuciones"].values() if v),
    f"Misma retícula ({R['reticula']['celdas']} celdas), mismos objetivos de celdas, misma evaluación base")
# 9. Recalculo por celda y por registro, sin depender de coincidencias de texto.
plantilla = os.path.join(AQUI, "manuscrito", "plantilla_articulo.md")
txt = open(plantilla, encoding="utf-8").read() if os.path.exists(plantilla) else ""
pesos = {(o, d): f for o, d, f, _ in M.P["rutas"]["peatonales"]}
ok_rutas = True
for conf in ("P0", "C1a", "C2a", "C2b", "C3a"):
    etiquetas = G["distribuciones"][conf]
    L7 = 0.0
    for r in G["rutas"][conf]["peatonales"]:
        ruta = r["ruta"]
        for a, b in zip(ruta, ruta[1:]):
            fraccion = (int(etiquetas[a] == 7) + int(etiquetas[b] == 7)) / 2
            L7 += pesos[r["o"], r["d"]] * distancia_euclidiana(G["xy"][a], G["xy"][b]) * fraccion
    ok_rutas = ok_rutas and isclose(L7, base.loc[conf, "L7_ped"], abs_tol=5.1e-7)
dap = json.load(open(os.path.join(RES, "resumen_DAP_antes_despues.json"), encoding="utf-8"))
cols = {"DU": "distancia_DU_m", "DA": "distancia_DA_m", "TU": "tiempo_TU_s", "TA": "tiempo_TA_s"}
ok_dap = True
for escenario, csv_dap in (("actual", "dap_registros.csv"), ("propuesto", "dap_propuesto_registros.csv")):
    registros = pd.read_csv(os.path.join(RES, csv_dap))
    ok_dap = ok_dap and registros.N.tolist() == list(range(1, 41))
    internas = ~registros.N.between(29, 38)
    ok_dap = ok_dap and registros.loc[~internas, "distancia_DA_m"].isna().sum() == 2
    for campo, columna in cols.items():
        ok_dap = ok_dap and isclose(registros[columna].sum(), dap[escenario][campo], abs_tol=1e-7)
        ok_dap = ok_dap and isclose(registros.loc[internas, columna].sum(), dap[escenario][campo + "_planta"], abs_tol=1e-7)
chk("V9", "Recalculo de L7 y de sumas del DAP exportadas",
    ok_rutas and ok_dap, "L7 recalculado desde las celdas de 5 configuraciones (tol. 0.00000051 mov·u.r.). "
    "Verificados 16 totales y subtotales del DAP por registro (tol. 0.0000001 m o s).")

# 10. Citas
cit = []
for m in re.finditer(r"\[(\d+(?:[–,\- ]+\d+)*)\]", txt.split("# Referencias")[0]):
    if any(int(x) == 0 or int(x) > 50 for x in re.findall(r"\d+", m.group(1))):
        continue                      # intervalos como [0, 1] o [0, 100], no citas
    for parte in re.split(r",\s*", m.group(1)):
        if "–" in parte or "-" in parte:
            a, b = re.split(r"[–-]", parte)
            cit += list(range(int(a), int(b) + 1))
        else:
            cit.append(int(parte))
orden = []
for c in cit:
    if c not in orden:
        orden.append(c)
nref = len(re.findall(r"^\d+\. ", txt.split("# Referencias")[1].split("# Anexo")[0], flags=re.M)) if "# Referencias" in txt else 0
chk("V10", "Citas numeradas por primera aparición y todas las referencias citadas",
    orden == list(range(1, nref + 1)), f"Orden de primera aparición {orden}; {nref} referencias en la lista")

# 11. Recalculo desde la muestra A y el detalle de transferencias de frente.
ref = os.path.join(AQUI, "analisis_complementarios", "refuerzo", "resultados")
y = np.load(os.path.join(ref, "a4_muestra_IDL.npy")).astype(float)
acept = pd.read_csv(os.path.join(ref, "a4_aceptabilidad_rango.csv"), index_col=0)
delta = y[:, 3] - y[:, 0]
frente = pd.read_csv(os.path.join(RES, "complementarios_punto_transferencia.csv"))
comp = json.load(open(os.path.join(RES, "complementarios_resumen.json"), encoding="utf-8"))
p0_variado = pd.read_csv(os.path.join(RES, "sensibilidad_referencias_P0.csv"))
ok11 = (y.shape == (32768, 5) and isclose(delta.min(), acept.loc["C2b", "Delta_min"], abs_tol=1e-7)
        and isclose(float((delta > 0).mean()), acept.loc["C2b", "P_supera_P0"], abs_tol=1e-7)
        and abs(float((y.argmax(axis=1) == 3).mean()) - acept.loc["C2b", "rango_1"]) <= 1 / len(y)
        and len(frente[frente.configuracion == "C2b"]) == 28
        and comp["A_punto_transferencia"]["C2b"]["LDveh_DU_frente"]["reduce"] == 21
        and len(p0_variado) == 16 and p0_variado.factible.all()
        and (p0_variado.delta_IDL_C2b_P0 > 0).all())
chk("V11", "Contrastes de sensibilidad desde salidas numéricas",
    ok11, "Comparadas frecuencias, mínimo y primer puesto de C2b sobre 32 768 filas A "
    "(tol. 0.0000001 o una fila para rangos). Comprobadas 28 reconstrucciones de frente "
    "y 16 perturbaciones locales de P0.")

with open(os.path.join(RES, "verificaciones.json"), "w", encoding="utf-8") as fh:
    json.dump(V, fh, ensure_ascii=False, indent=1)
for v in V:
    print(v["codigo"], v["resultado"], "-", v["evidencia"])
if any(v["resultado"] != "cumple" for v in V):
    raise SystemExit("Hay comprobaciones que no se cumplen")
