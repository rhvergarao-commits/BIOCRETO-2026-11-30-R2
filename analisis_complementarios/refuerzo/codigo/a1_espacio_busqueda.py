# -*- coding: utf-8 -*-
"""A1. Tamano del espacio de asignaciones (sin condicion de conexion) y grafo ideal de adyacencias."""
from math import lgamma, log, factorial
import networkx as nx
import nucleo as nu

R, obj, _ = nu.base()
n = [obj[a] for a in nu.AREAS]
N = sum(n)
log10 = (lgamma(N + 1) - sum(lgamma(x + 1) for x in n)) / log(10)
print(f"celdas = {N}; asignaciones = 10^{log10:.2f}; ordenes CORELAP residual = {factorial(7)}, bloque = {factorial(8)}")
# grafo ideal: todos los pares con R>0 o T>0 adyacentes, ningun par X
ideal = [(1, 2), (2, 3), (5, 8), (2, 7), (3, 4), (1, 7), (3, 7), (3, 5), (3, 6), (4, 5), (5, 6), (2, 5)]
print("grafo ideal plano:", nx.check_planarity(nx.Graph(ideal))[0])
