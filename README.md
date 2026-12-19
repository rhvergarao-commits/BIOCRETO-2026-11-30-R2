# BIOCRETO-2026-11-30-R2

Reproducible package of the article *Optimization of the Facility Layout Problem (FLP) via Constructive Algorithms in Python: A Case Study at BIOCRETO S.A.C.*

It contains the CORELAP model, its parameters, the transcribed data, the outputs, the scripts of the four figures, the sensitivity analyses and the complete flow process chart (FPC) sheets.

## Contents

| Path | Content |
|---|---|
| `corelap_model_BIOCRETO.py` | CORELAP model, routes, constraints H1–H9 and layout performance index (LPI) |
| `parameters_BIOCRETO.json` | Areas and shares, relationship matrix M0, outline and entrance, FPC records, intensities, scales and weights |
| `complementary_analyses_BIOCRETO.py` | Sensitivity to the definitions of the model: transfer point, adjacency rule, pedestrian penalty and scales |
| `global_analysis/` | Reference populations, Pareto front and global sensitivity analysis |
| `article_outputs/` | Figures, FPC comparison, evacuation routes and shifts of the P0 reference points |
| `independent_check_BIOCRETO.py` | Recomputation of the indices and vehicle routes without importing the model |
| `verification_BIOCRETO.py` | Checks V1–V10 |
| `results_BIOCRETO.csv`, `results/`, `global_analysis/results/` | Outputs |
| `figures/` | Figures 1–4 in SVG, PDF and PNG |
| `fpc/` | Current and proposed FPC sheets in Word, PDF and Excel |

## Source of each table and figure

| Article | Script | Output |
|---|---|---|
| Tables 1 and 2 | Inputs of the model | `parameters_BIOCRETO.json` |
| Table 3 | `corelap_model_BIOCRETO.py` | `results_BIOCRETO.csv`, `results/results_summary.json` |
| Table 4 | `article_outputs/fpc_before_after.py` | `results/table_fpc_before_after_summary.csv`, `fpc/` |
| Fig. 1 | `article_outputs/figure_program_flowchart.py` | `figures/fig01_program_flowchart` |
| Fig. 2 | `article_outputs/figure_layouts.py` | `figures/fig02_layouts_P0_C2b` |
| Fig. 3 | `article_outputs/figure_key_indicators.py` | `figures/fig03_key_indicators` |
| Fig. 4 | `article_outputs/figure_pareto.py` | `figures/fig04_pareto` |

## Run order

```
pip install -r requirements.txt

python corelap_model_BIOCRETO.py
python complementary_analyses_BIOCRETO.py

cd global_analysis
python a1_search_space.py
python a2_reference_population.py
python a3_population_analysis.py
python a4_global_sensitivity.py
python a5_best_order_reconstructions.py 4-2-5-3-6-8-1

cd ../article_outputs
python figure_program_flowchart.py
python figure_layouts.py
python evacuation_and_reference_shifts.py
python fpc_before_after.py
python figure_key_indicators.py
python figure_pareto.py

cd ..
python independent_check_BIOCRETO.py
python verification_BIOCRETO.py
```

- `a2_reference_population.py` is the only long step (15 to 45 min with four processes). It saves its progress and resumes if it is interrupted. The other scripts take from seconds to a few minutes.
- `fpc_before_after.py` uses LibreOffice to export the PDF; without it, add `--word-only`.
- The random seed is 20261117.

## Notation

- `P0`: current layout. `C1a` to `C3b`: the six initial variants; `C3a` and `C3b` give the same layout, called C3 in the article. `C2e`: the layout with the highest LPI* among those that dominate C2b.
- `LPI_norm` is LPI* and `Ifs_norm` is Ifs*. `DU` and `DA` are the distance readings D-U and D-A; `TU` and `TA` are the time readings T-U and T-A.
- Coordinates and distances are in relative units (r.u.), not in meters.

## Environment

The model was developed with Python 3.13. The outputs stored here were generated again with Python 3.14.10 and the versions listed in `requirements.txt`, and they match those of the article.

The reference populations (`a2_*`) are those of the run reported in the article, and the `a3_*` files are computed from them. Some layouts contain ties between equidistant cells, which floating-point rounding can resolve differently on another computer. In a second run, 12 of the 12 064 layouts changed shape and none changed its feasibility. The only figure cited in the article that changed is the number of layouts that dominate C3 without tolerance, from two to one; the article attributes the second one to rounding.
