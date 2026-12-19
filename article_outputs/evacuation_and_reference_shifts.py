"""Evacuation lengths and sensitivity to the reference points of P0."""

import csv
import json
import sys
from math import dist, isclose
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import corelap_model_BIOCRETO as model

RESULTS = ROOT / "results"
CONF = {"P0": "P0", "C1a": "C1a", "C2a": "C2a", "C2b": "C2b", "C3a": "C3"}


def save(name, records):
    with (RESULTS / name).open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=records[0].keys())
        writer.writeheader()
        writer.writerows(records)


def check_segments(grid, data):
    route = next(r["route"] for r in data["routes"]["P0"]["pedestrian"] if len(r["route"]) >= 3)[:3]
    a, b, c = route
    labels = np.ones(grid.n, dtype=int)
    labels[[a, b]] = 7
    l_ab = dist(grid.xy[a], grid.xy[b])
    l_bc = dist(grid.xy[b], grid.xy[c])
    length, in_yard, _ = model.lengths(grid, route, labels)
    assert isclose(length, l_ab + l_bc)
    assert isclose(in_yard, l_ab + l_bc / 2)


def main():
    data = json.loads((RESULTS / "geometry_and_layouts.json").read_text(encoding="utf-8"))
    grid = model.Grid(data["h"])
    assert np.array_equal(grid.ij, data["ij"]), "The grid does not match the exported routes"
    check_segments(grid, data)

    evacuation = []
    for key, name in CONF.items():
        lab = np.asarray(data["layouts"][key])
        for record in data["routes"][key]["evacuation"]:
            if record["d"] != "8":
                continue
            route = record["route"]
            length, in_yard, _ = model.lengths(grid, route, lab)
            independent = sum(dist(data["xy"][i], data["xy"][j]) for i, j in zip(route, route[1:]))
            assert isclose(length, independent)
            evacuation.append(dict(configuration=name, origin=record["o"], destination="8",
                                   length_ru=round(length, 6), travel_in_yard_ru=round(in_yard, 6),
                                   crosses_yard=bool(in_yard)))
    save("evacuation_routes_base.csv", evacuation)

    geometry = model.P["geometry"]
    shares = geometry["area_shares"]["G-base"]
    references = geometry["references_rel"]
    target = grid.targets(shares)
    matrix = model.matrix("M0")
    weights = model.P["scales"]["R_LPI"]["PG10"]
    intensity = model.P["flows_per_order"]["F-DU"]
    evaluate_lpi = lambda edges: model.evaluate(edges, None, matrix, weights, intensity, 0.5, 1)
    c2b = evaluate_lpi(np.asarray(data["shared_edges"]["C2b"]))["LPI_norm"]
    original = np.asarray(data["layouts"]["P0"])
    step = grid.h
    shifts = [(-step, 0), (step, 0), (0, -step), (0, step)]
    perturbations = []
    for area in ("1", "2", "5", "8"):
        for dx, dy in shifts:
            x, y = references[area]
            shifted = dict(references, **{area: [x + dx, y + dy]})
            lab, _ = model.reconstruct_baseline(grid, shares, shifted)
            routes = model.routes(grid, lab)
            constraints, shared_edges = model.constraints(grid, lab, target, routes, 1)
            evaluation = evaluate_lpi(shared_edges)
            perturbations.append(dict(area=area, dx_ru=dx, dy_ru=dy,
                                      feasible=constraints["feasible"],
                                      violated_constraints="; ".join(k for k, v in constraints.items() if not v and k != "feasible"),
                                      cells_differing=int(np.count_nonzero(lab != original)),
                                      LPI_P0=round(evaluation["LPI_norm"], 6),
                                      delta_LPI_C2b_P0=round(c2b - evaluation["LPI_norm"], 6),
                                      edges_1_2=int(shared_edges[1, 2]), edges_5_7=int(shared_edges[5, 7]),
                                      edges_7_8=int(shared_edges[7, 8])))
    save("P0_reference_sensitivity.csv", perturbations)


if __name__ == "__main__":
    main()
