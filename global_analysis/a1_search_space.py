# -*- coding: utf-8 -*-
"""A1. Size of the assignment space (without the connectivity condition) and ideal adjacency graph."""
from math import lgamma, log, factorial
import networkx as nx
import core as co

R, obj, _ = co.base()
n = [obj[a] for a in co.AREAS]
N = sum(n)
log10 = (lgamma(N + 1) - sum(lgamma(x + 1) for x in n)) / log(10)
print(f"cells = {N}; assignments = 10^{log10:.2f}; CORELAP orders: residual = {factorial(7)}, block = {factorial(8)}")
# ideal graph: all pairs with R>0 or T>0 adjacent, no X pair
ideal = [(1, 2), (2, 3), (5, 8), (2, 7), (3, 4), (1, 7), (3, 7), (3, 5), (3, 6), (4, 5), (5, 6), (2, 5)]
print("ideal graph is planar:", nx.check_planarity(nx.Graph(ideal))[0])
