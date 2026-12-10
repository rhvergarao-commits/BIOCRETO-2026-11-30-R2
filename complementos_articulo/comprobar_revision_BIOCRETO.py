"""Longitudes de evacuación y sensibilidad a los puntos de referencia de P0."""

import csv
import json
import sys
from math import dist, isclose
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
import modelo_corelap_BIOCRETO as modelo

RESULTADOS = RAIZ / "resultados"
CONF = {"P0": "P0", "C1a": "C1a", "C2a": "C2a", "C2b": "C2b", "C3a": "C3"}


def guardar(nombre, registros):
    with (RESULTADOS / nombre).open("w", encoding="utf-8", newline="") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=registros[0].keys())
        escritor.writeheader()
        escritor.writerows(registros)


def verificar_segmentos(reticula, datos):
    ruta = next(r["ruta"] for r in datos["rutas"]["P0"]["peatonales"] if len(r["ruta"]) >= 3)[:3]
    a, b, c = ruta
    etiquetas = np.ones(reticula.n, dtype=int)
    etiquetas[[a, b]] = 7
    l_ab = dist(reticula.xy[a], reticula.xy[b])
    l_bc = dist(reticula.xy[b], reticula.xy[c])
    longitud, en_patio, _ = modelo.longitudes(reticula, ruta, etiquetas)
    assert isclose(longitud, l_ab + l_bc)
    assert isclose(en_patio, l_ab + l_bc / 2)


def main():
    datos = json.loads((RESULTADOS / "geometria_y_distribuciones.json").read_text(encoding="utf-8"))
    reticula = modelo.Reticula(datos["h"])
    assert np.array_equal(reticula.ij, datos["ij"]), "La retícula no coincide con las rutas exportadas"
    verificar_segmentos(reticula, datos)

    evacuacion = []
    for clave, nombre in CONF.items():
        lab = np.asarray(datos["distribuciones"][clave])
        for registro in datos["rutas"][clave]["evacuacion"]:
            if registro["d"] != "8":
                continue
            ruta = registro["ruta"]
            longitud, en_patio, _ = modelo.longitudes(reticula, ruta, lab)
            independiente = sum(dist(datos["xy"][i], datos["xy"][j]) for i, j in zip(ruta, ruta[1:]))
            assert isclose(longitud, independiente)
            evacuacion.append(dict(configuracion=nombre, origen=registro["o"], destino="8",
                                   longitud_ur=round(longitud, 6), recorrido_en_patio_ur=round(en_patio, 6),
                                   cruza_patio=bool(en_patio)))
    guardar("evacuacion_rutas_base.csv", evacuacion)

    geometria = modelo.P["geometria"]
    particiones = geometria["participaciones"]["G-base"]
    referencias = geometria["referencias_rel"]
    objetivo = reticula.objetivos(particiones)
    matriz = modelo.matriz("M0")
    pesos = modelo.P["escalas"]["R_IDL"]["PG10"]
    intensidad = modelo.P["flujos_por_pedido"]["F-DU"]
    evalua = lambda frontera: modelo.evaluar(frontera, None, matriz, pesos, intensidad, 0.5, 1)
    c2b = evalua(np.asarray(datos["fronteras"]["C2b"]))["IDL_norm"]
    original = np.asarray(datos["distribuciones"]["P0"])
    paso = reticula.h
    desplazamientos = [(-paso, 0), (paso, 0), (0, -paso), (0, paso)]
    perturbaciones = []
    for area in ("1", "2", "5", "8"):
        for dx, dy in desplazamientos:
            x, y = referencias[area]
            ajustadas = dict(referencias, **{area: [x + dx, y + dy]})
            lab, _ = modelo.reconstruir_partida(reticula, particiones, ajustadas)
            rutas = modelo.rutas(reticula, lab)
            restricciones, fronteras = modelo.restricciones(reticula, lab, objetivo, rutas, 1)
            evaluacion = evalua(fronteras)
            perturbaciones.append(dict(area=area, dx_ur=dx, dy_ur=dy,
                                       factible=restricciones["factible"],
                                       restricciones_incumplidas="; ".join(k for k, v in restricciones.items() if not v and k != "factible"),
                                       celdas_distintas=int(np.count_nonzero(lab != original)),
                                       IDL_P0=round(evaluacion["IDL_norm"], 6),
                                       delta_IDL_C2b_P0=round(c2b - evaluacion["IDL_norm"], 6),
                                       aristas_1_2=int(fronteras[1, 2]), aristas_5_7=int(fronteras[5, 7]),
                                       aristas_7_8=int(fronteras[7, 8])))
    guardar("sensibilidad_referencias_P0.csv", perturbaciones)


if __name__ == "__main__":
    main()
