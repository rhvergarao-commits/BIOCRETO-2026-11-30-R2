# -*- coding: utf-8 -*-
"""Current FPC versus proposed FPC (layout C2b) for BIOCRETO S.A.C.: Table 4 of the article and FPC sheets.

The proposed FPC is derived from the recorded FPC and from the routes of the model, without new measurements:
  - The layout does not change the sequence or the number of activities; it changes the length of the
    routes between areas.
  - Each recorded distance of a route between areas is multiplied by the ratio
    route(C2b) / route(P0) of the same pair of areas (Dijkstra routes of the model, transfer
    points at the centroid, base scenario). There is thus no need to convert r.u. to meters.
  - The time of these transports is adjusted with the same ratio (constant recorded speed).
  - Operations, inspections, storage, belt conveyor 2-3 (contiguous areas in both layouts)
    and external block 29-38 keep their values. Activity 8 adjusts only its distance.
  - The proposed values are rounded to 0.1 per record; the totals are computed from those values.

Usage:  python fpc_before_after.py [--word-only]
Writes the CSV and JSON files to results/ and the Word, PDF and Excel files to fpc/.
The PDF needs LibreOffice; with --word-only it is skipped and can be exported from Word.
"""
import csv
import json
import os
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RES, FPC_DIR = os.path.join(ROOT, "results"), os.path.join(ROOT, "fpc")
sys.path.insert(0, ROOT)

import numpy as np
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt
from openpyxl import Workbook
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

import corelap_model_BIOCRETO as M
import docx_helpers as E

PROPOSED = "C2b"
# Routes between areas of the FPC (Table 2 of the article) and their route in the model
ROUTE_OF = {6: "entrance-3", 8: "1-2", 9: "1-2", 19: "2-5", 21: "5-3", 23: "4-3", 26: "4-3", 39: "entrance-3"}
DISTANCE_ONLY = {8}   # operation with travel (return of the loader): its time is kept
PAIRS = [
    ("entrance-3", "Mixer: entrance to loading area and wash bay", "6 and 39", "vehicle"),
    ("1-2", "Front-end loader: stockpile to hopper", "8 and 9", "vehicle"),
    ("2-5", "Plant assistant: production to office", "19", "pedestrian"),
    ("5-3", "Return with the delivery note to the mixer operator", "21", "pedestrian"),
    ("4-3", "Quality staff: laboratory to loading area", "23 and 26", "pedestrian"),
]
SYMBOLS = [("O", "●", "Operation"), ("T", "➔", "Transport"), ("I", "■", "Inspection"),
           ("D", "D", "Delay"), ("S", "▼", "Storage")]
PAIR_NAME = {"entrance-3": "entrance–3", "1-2": "1–2", "2-5": "2–5", "5-3": "5–3", "4-3": "4–3"}


def fmt(x, nd=1):
    if x is None:
        return "n.r."
    if abs(x - round(x)) < 1e-9:
        return str(int(round(x)))
    return f"{x:.{nd}f}"


# ------------------------------------------------------------------ computation
def model_routes():
    with open(os.path.join(RES, "geometry_and_layouts.json"), encoding="utf-8") as fh:
        g = json.load(fh)
    R = M.Grid(g["h"])
    assert R.n == g["n_cells"]
    L = {}
    for k in ("P0", PROPOSED):
        rt = M.routes(R, np.array(g["layouts"][k]))
        spatial = M.spatial_metrics(rt)
        for t in ("vehicle", "pedestrian"):
            for x in rt[t]:
                L[(k, f'{x["o"]}-{x["d"]}')] = x["L"]
        L[(k, "LD_veh_DU")], L[(k, "LD_ped")] = spatial["LD_veh_DU"], spatial["LD_ped"]
    return L


def summary(rows):
    """Same sums as fpc_summary() of the model, for any set of records."""
    def s(key, sel=lambda f: True):
        return round(sum(f[key] for f in rows if sel(f) and f[key] is not None), 6)
    res = dict(n_records=len(rows), sum_of_quantities=s("quantity"),
               DU=s("distance_DU_m"), DA=s("distance_DA_m"), TU=s("time_TU_s"), TA=s("time_TA_s"),
               DU_plant=s("distance_DU_m", lambda f: not 29 <= f["N"] <= 38),
               DA_plant=s("distance_DA_m", lambda f: not 29 <= f["N"] <= 38),
               TU_plant=s("time_TU_s", lambda f: not 29 <= f["N"] <= 38),
               TA_plant=s("time_TA_s", lambda f: not 29 <= f["N"] <= 38))
    res["by_class"] = {c: dict(n=sum(1 for f in rows if f["classification"] == c),
                               TU_s=s("time_TU_s", lambda f, c=c: f["classification"] == c),
                               TA_s=s("time_TA_s", lambda f, c=c: f["classification"] == c),
                               DU_m=s("distance_DU_m", lambda f, c=c: f["classification"] == c),
                               DA_m=s("distance_DA_m", lambda f, c=c: f["classification"] == c))
                       for c in "OTIDS"}
    return res


def compute():
    L = model_routes()
    factor = {p: L[(PROPOSED, p)] / L[("P0", p)] for p, *_ in PAIRS}
    current, _ = M.fpc_summary()
    prop = []
    for f in current:
        n = f["N"]
        pair = ROUTE_OF.get(n)
        kd = factor[pair] if pair else 1.0
        kt = kd if (pair and n not in DISTANCE_ONLY) else 1.0
        d0, t0, q = f["recorded_distance_m"], f["recorded_time_s"], f["quantity"]
        d1 = None if d0 is None else round(d0 * kd, 1)
        t1 = round(t0 * kt, 1)
        g = dict(f)
        g.update(pair=pair, distance_ratio=kd, time_ratio=kt,
                 recorded_distance_m=d1, recorded_time_s=t1,
                 distance_DU_m=None if d1 is None else round(d1 * q if n in (8, 9) else d1, 1),
                 distance_DA_m=d1,
                 time_TU_s=round(t1 * q if n in M.REPEATED else t1, 1), time_TA_s=t1)
        prop.append(g)
    return L, factor, current, prop, summary(current), summary(prop)


# ------------------------------------------------------------------ output tables
def summary_rows(r0, r1):
    out = []
    for c, s, label in SYMBOLS:
        a, b = r0["by_class"][c]["n"], r1["by_class"][c]["n"]
        out.append((f"{label}", s, a, b))
    out.append(("Total records", "", r0["n_records"], r1["n_records"]))
    for k, label in (("DU", "Available distances D-U (m)"), ("DA", "Available distances D-A (m)"),
                     ("TU", "Sum of durations T-U (s)"), ("TA", "Sum of durations T-A (s)")):
        out.append((label, "", r0[k], r1[k]))
    return out


def var(a, b):
    return None if a == 0 else 100 * (b - a) / a


def write_csv(L, factor, current, prop, r0, r1):
    with open(os.path.join(RES, "table_fpc_before_after_summary.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["activity", "current", "proposed_C2b", "savings", "change_pct"])
        for label, _, a, b in summary_rows(r0, r1):
            v = var(a, b)
            w.writerow([label, fmt(a), fmt(b), fmt(round(a - b, 1)), "" if v is None else f"{v:.1f}"])
        for k, label in (("DU_plant", "Within-plant distance D-U (m)"), ("DA_plant", "Within-plant distance D-A (m)"),
                         ("TU_plant", "Within-plant time T-U (s)"), ("TA_plant", "Within-plant time T-A (s)")):
            a, b = r0[k], r1[k]
            w.writerow([label, fmt(a), fmt(b), fmt(round(a - b, 1)), f"{var(a, b):.1f}"])
    with open(os.path.join(RES, "table_fpc_before_after_routes.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["N", "activity", "class", "quantity", "area_pair", "route_P0_ru", "route_C2b_ru", "ratio",
                    "current_distance_m", "proposed_distance_m", "current_time_s", "proposed_time_s"])
        for f, g in zip(current, prop):
            if g["pair"]:
                p = g["pair"]
                w.writerow([f["N"], E.FPC_TEXT[f["N"]][0], f["classification"], f["quantity"], PAIR_NAME[p],
                            f'{L[("P0", p)]:.2f}', f'{L[(PROPOSED, p)]:.2f}', f"{factor[p]:.3f}",
                            fmt(f["recorded_distance_m"]), fmt(g["recorded_distance_m"]),
                            fmt(f["recorded_time_s"]), fmt(g["recorded_time_s"])])
    with open(os.path.join(RES, "fpc_proposed_records.csv"), "w", newline="", encoding="utf-8") as fh:
        cols = ["N", "description", "quantity", "classification", "pair", "distance_ratio", "time_ratio",
                "recorded_distance_m", "recorded_time_s", "time_TU_s", "time_TA_s", "distance_DU_m", "distance_DA_m"]
        w = csv.writer(fh)
        w.writerow(["N", "description", "quantity", "classification", "area_pair", "distance_ratio", "time_ratio",
                    "proposed_distance_m", "proposed_time_s", "time_TU_s", "time_TA_s", "distance_DU_m", "distance_DA_m"])
        for g in prop:
            w.writerow([g["N"], E.FPC_TEXT[g["N"]][0], g["quantity"], g["classification"],
                        PAIR_NAME.get(g["pair"], ""), f'{g["distance_ratio"]:.4f}', f'{g["time_ratio"]:.4f}',
                        "" if g["recorded_distance_m"] is None else fmt(g["recorded_distance_m"]),
                        fmt(g["recorded_time_s"]), fmt(g["time_TU_s"]), fmt(g["time_TA_s"]),
                        "" if g["distance_DU_m"] is None else fmt(g["distance_DU_m"]),
                        "" if g["distance_DA_m"] is None else fmt(g["distance_DA_m"])])


# ------------------------------------------------------------------ Word
BLUE = E.BLUE
C = WD_ALIGN_PARAGRAPH.CENTER


def title(d, txt, size=10.5):
    p = d.add_paragraph(); p.paragraph_format.space_after = Pt(3); p.paragraph_format.space_before = Pt(4)
    r = p.add_run(txt); r.bold = True; r.font.size = Pt(size)


def simple_table(d, head, rows, widths, bold_last=0, shaded_rows=()):
    t = d.add_table(rows=1, cols=len(head)); E.borders(t); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for c, h in zip(t.rows[0].cells, head):
        E.cell(c, h, bold=True, size=8, align=C, color="FFFFFF"); E.shade(c, BLUE)
    E.repeat_header(t.rows[0])
    for i, row in enumerate(rows):
        r = t.add_row().cells
        is_bold = i >= len(rows) - bold_last
        for k, (c, v) in enumerate(zip(r, row)):
            sym = isinstance(v, str) and v in ("●", "➔", "■", "D", "▼")
            E.cell(c, v, bold=is_bold, size=9 if sym else 8.5, align=None if k == 0 else C,
                   font="DejaVu Sans" if sym else None)
            if i in shaded_rows:
                E.shade(c, "F3F5F9")
    E.widths(t, widths)
    return t


def fpc_table(d, rows, res, proposed):
    head = ["No.", "Description of the activity"] + [s for _, s, _ in SYMBOLS] + ["Qty.", "Dist. (m)", "Time (s)", "Remarks"]
    t = d.add_table(rows=1, cols=len(head)); E.borders(t); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for c, h in zip(t.rows[0].cells, head):
        E.cell(c, h, bold=True, size=8, align=C, color="FFFFFF", font="DejaVu Sans" if len(h) == 1 else None)
        E.shade(c, BLUE)
    E.repeat_header(t.rows[0])
    STAGES = {1: "Supply of raw materials (1–4)", 5: "Loading and internal dispatch (5–28)",
              29: "External cycle: construction site and return, outside the plant (29–38)", 39: "Internal return and washing (39–40)"}
    for f in rows:
        if f["N"] in STAGES:
            r = t.add_row().cells; m = r[0].merge(r[-1]); E.cell(m, STAGES[f["N"]], bold=True, size=8); E.shade(m, "E9EDF4")
        r = t.add_row().cells
        E.cell(r[0], f["N"], size=8, align=C)
        E.cell(r[1], E.FPC_TEXT[f["N"]][0], size=8)
        for k, (cl, s, _) in enumerate(SYMBOLS):
            if f["classification"] == cl:
                E.cell(r[2 + k], s, size=9, align=C, font="DejaVu Sans", bold=(s == "D")); E.shade(r[2 + k], "DCE6F5")
            else:
                E.cell(r[2 + k], "", size=8)
        E.cell(r[7], f["quantity"], size=8, align=C)
        changed = proposed and f.get("pair")
        time_changed = bool(changed and f["time_ratio"] != 1.0)
        E.cell(r[8], f'{f["recorded_distance_m"]:.1f}' if changed else fmt(f["recorded_distance_m"]), size=8, align=C, bold=bool(changed))
        E.cell(r[9], f'{f["recorded_time_s"]:.1f}' if time_changed else fmt(f["recorded_time_s"]), size=8, align=C, bold=time_changed)
        remark = E.FPC_TEXT[f["N"]][1]
        if changed:
            q = "distance × " if f["N"] in DISTANCE_ONLY else "distance and time × "
            remark = f'{q}{f["distance_ratio"]:.3f} (route {PAIR_NAME[f["pair"]]})'
            for k in (8, 9):
                E.shade(r[k], "FFF2CC")
        E.cell(r[10], remark, size=7.5)
    r = t.add_row().cells
    m = r[0].merge(r[1]); E.cell(m, "Total of the 40 records (not weighted by quantity)", bold=True, size=8)
    for k, (cl, s, _) in enumerate(SYMBOLS):
        E.cell(r[2 + k], res["by_class"][cl]["n"], bold=True, size=8, align=C)
    E.cell(r[7], res["sum_of_quantities"], bold=True, size=8, align=C)
    E.cell(r[8], fmt(res["DA"]), bold=True, size=8, align=C)
    E.cell(r[9], fmt(res["TA"]), bold=True, size=8, align=C)
    E.cell(r[10], "2 unrecorded distances (29 and 38)", size=7.5)
    for c in r:
        E.shade(c, "F3F5F9")
    E.widths(t, [0.8, 5.4, 0.75, 0.75, 0.75, 0.75, 0.75, 1.1, 1.2, 1.4, 3.75])
    if proposed:
        E.note(d, "Symbols: ● operation; ➔ transport; ■ inspection; D delay; ▼ storage. n.r. = distance not recorded (not equal to zero). "
                  "Highlighted cells: values estimated with the model (ratio between the modeled route in the proposed layout and in the current one, "
                  "for the same pair of areas). The other values are kept from the record. Distance and time per record, not multiplied by the quantity.")
    else:
        E.note(d, "Symbols: ● operation; ➔ transport; ■ inspection; D delay; ▼ storage. n.r. = distance not recorded (not equal to zero). "
                  "Distance and time are transcribed as they appear in the record, not multiplied by the quantity.")
    d.add_paragraph()
    title(d, "Summary")
    head2 = ["Activity", "Symbol", "Records", "Time T-U (s)", "Time T-A (s)", "Distance D-U (m)", "Distance D-A (m)"]
    rows2 = [[label, s] + [fmt(res["by_class"][cl][k]) for k in ("n", "TU_s", "TA_s", "DU_m", "DA_m")] for cl, s, label in SYMBOLS]
    rows2.append(["Total", "", res["n_records"], fmt(res["TU"]), fmt(res["TA"]), fmt(res["DU"]), fmt(res["DA"])])
    simple_table(d, head2, rows2, [3.2, 1.6, 2.0, 2.6, 2.6, 2.7, 2.7], bold_last=1, shaded_rows=(5,))
    if proposed:
        notes = [
            "T-U: the times of activities 8, 9 and 10 (quantity 7) are interpreted per repetition and multiplied by seven. "
            "T-A: they are interpreted as already accumulated. The same two readings are applied as in the current FPC.",
            "D-U: the distances of activities 8 and 9 are multiplied by seven (seven outbound and seven return trips of the loader). D-A: they are added as recorded.",
            "The sums are arithmetic: they are neither observed cycle times nor labor hours. Zero recorded delays does not prove that there is no waiting.",
        ]
    else:   # notes of the recorded FPC
        notes = [
            "T-U: the times of activities 8, 9 and 10 (120, 120 and 240 s, quantity 7) are interpreted per repetition and multiplied by seven. "
            "T-A: they are interpreted as already accumulated. The record does not allow choosing between the two readings, so both are presented.",
            "D-U: the 18 m of activities 8 and 9 are multiplied by seven (seven outbound and seven return trips of the loader). D-A: they are added as recorded.",
            "The sums are arithmetic: they are neither observed cycle times nor labor hours. Zero recorded delays does not prove that there is no waiting.",
        ]
    for s in notes:
        E.note(d, "• " + s)


def word(L, factor, current, prop, r0, r1):
    d = E.new_document()
    W = 17.4
    E.header_block(d, "CURRENT FPC AND PROPOSED FPC: COMPARISON", [
        (("Company", "BIOCRETO S.A.C."), ("Process", "Production and dispatch of ready-mix concrete")),
        (("Current", "Recorded FPC (one order)"), ("Proposed", "Layout C2b, selected among the six initial variants")),
        (("Nature", "Model estimate; the proposal has been neither implemented nor measured"), ("Unit", "One order")),
        (("Authors", E.AUTHORS), ("Program", "School of Industrial Engineering, Universidad Continental")),
    ], W)
    title(d, "1. Comparative summary")
    rows = []
    for label, s, a, b in summary_rows(r0, r1):
        v = var(a, b)
        rows.append([label, s, fmt(a), fmt(b), fmt(round(a - b, 1)), "—" if v is None else f"{v:+.1f}%".replace("+0.0", "0.0")])
    simple_table(d, ["Activity", "Symbol", "Current", "Proposed", "Savings", "Change"], rows,
                 [5.2, 1.6, 2.4, 2.4, 2.4, 2.4], shaded_rows=(5,))
    E.note(d, "Savings = current − proposed. Block 29–38 includes 33 m recorded at the construction site and 2875 s. "
              "The distances of the outbound and return trips have no data. "
              f"Without this block, the distance falls by {abs(var(r0['DU_plant'], r1['DU_plant'])):.1f}% (D-U) and {abs(var(r0['DA_plant'], r1['DA_plant'])):.1f}% (D-A), "
              f"and the time by {abs(var(r0['TU_plant'], r1['TU_plant'])):.1f}% (T-U) and {abs(var(r0['TA_plant'], r1['TA_plant'])):.1f}% (T-A).")
    title(d, "2. Routes between areas that change")
    rows = []
    for f, g in zip(current, prop):
        if g["pair"]:
            p = g["pair"]
            rows.append([f'{f["N"]}. {E.FPC_TEXT[f["N"]][0]}', PAIR_NAME[p], f'{L[("P0", p)]:.2f}', f'{L[(PROPOSED, p)]:.2f}',
                         f"{factor[p]:.3f}", f'{fmt(f["recorded_distance_m"])} → {g["recorded_distance_m"]:.1f}',
                         (f'{fmt(f["recorded_time_s"])} → {g["recorded_time_s"]:.1f}' if g["time_ratio"] != 1.0
                          else f'{fmt(f["recorded_time_s"])} (no change)')])
    simple_table(d, ["FPC activity", "Pair of areas", "Current route (r.u.)", "Proposed route (r.u.)", "Ratio",
                     "Distance (m)", "Time (s)"], rows, [5.2, 2.0, 1.8, 1.9, 1.3, 2.6, 2.6])
    for s in [
        "Routes: length of the path computed by the model on the grid (Dijkstra's algorithm, transfer points at the centroid of each area, "
        "base scenario). Ratio = proposed route / current route. Relative units (r.u.) are not converted to meters: the ratio is applied to the distance recorded in the FPC.",
        "The time of the transports is adjusted with the same ratio, at the recorded speed. Activity 8 is an operation (loading with the bucket): "
        "its distance, which corresponds to the return of the loader, is adjusted and its time is kept. Activities 8 and 9 are repeated seven times per order.",
        "The values of the other activities are kept. Record 29 is used to infer the internal exit of the mixer in the model, with its own distance and time unknown.",
        "The proposal neither removes nor adds activities. The proposed values are model estimates and depend on its geometric assumptions (transfer point and area shares).",
    ]:
        E.note(d, "• " + s)
    d.add_page_break()
    E.header_block(d, "FLOW PROCESS CHART (FPC) — CURRENT", [
        (("Company", "BIOCRETO S.A.C."), ("Method", "Current (no changes implemented)")),
        (("Process", "Production and dispatch of ready-mix concrete"), ("Unit observed", "One order")),
        (("Starts", "Receipt of raw materials (1)"), ("Ends", "Washing of the drum (40)")),
        (("Source", "Original FPC worksheet of the plant, cells B20:M59"),
         ("Dates", "File: Oct. 3, 2026. Observation: not confirmed")),
        (("Authors", E.AUTHORS), ("Program", "School of Industrial Engineering, Universidad Continental")),
    ], W)
    fpc_table(d, current, r0, proposed=False)
    d.add_page_break()
    E.header_block(d, "FLOW PROCESS CHART (FPC) — PROPOSED", [
        (("Company", "BIOCRETO S.A.C."), ("Method", "Proposed: layout C2b (not implemented)")),
        (("Process", "Production and dispatch of ready-mix concrete"), ("Unit", "One order")),
        (("Starts", "Receipt of raw materials (1)"), ("Ends", "Washing of the drum (40)")),
        (("Source", "Current FPC and routes of the CORELAP model (P0 and C2b)"),
         ("Values", "Estimated; no on-site measurement")),
        (("Authors", E.AUTHORS), ("Program", "School of Industrial Engineering, Universidad Continental")),
    ], W)
    fpc_table(d, prop, r1, proposed=True)
    path = os.path.join(FPC_DIR, "Current_and_proposed_FPC_BIOCRETO.docx")
    d.save(path)
    if "--word-only" not in sys.argv:
        subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", FPC_DIR, path], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


# ------------------------------------------------------------------ Excel (with formulas)
AR = "Arial"
F_TITLE = Font(name=AR, size=12, bold=True, color="1C2B4A")
F_HEAD = Font(name=AR, size=9, bold=True, color="FFFFFF")
F_TXT = Font(name=AR, size=9)
F_IN = Font(name=AR, size=9, color="0000FF")          # input data (record or model)
F_LNK = Font(name=AR, size=9, color="008000")         # link to another sheet
F_TOT = Font(name=AR, size=9, bold=True)
FILL_HEAD = PatternFill("solid", fgColor="1C2B4A")
FILL_TOT = PatternFill("solid", fgColor="F3F5F9")
FILL_EST = PatternFill("solid", fgColor="FFF2CC")
SIDE = Side(style="thin", color="8A8A8A")
BORDER = Border(left=SIDE, right=SIDE, top=SIDE, bottom=SIDE)
WRAP = Alignment(wrap_text=True, vertical="top")
CEN = Alignment(horizontal="center", vertical="top")


def table_head(ws, row, texts, widths=None):
    for k, h in enumerate(texts, 1):
        c = ws.cell(row, k, h); c.font = F_HEAD; c.fill = FILL_HEAD; c.border = BORDER
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    if widths:
        for k, w in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(k)].width = w


def put(ws, row, col, v, font=F_TXT, fmt_=None, fill=None, al=None):
    c = ws.cell(row, col, v); c.font = font; c.border = BORDER
    if fmt_:
        c.number_format = fmt_
    if fill:
        c.fill = fill
    c.alignment = al or (CEN if col > 2 else WRAP)
    return c


def excel(L, current):
    wb = Workbook()
    # ---- Model factors
    wf = wb.active; wf.title = "Model_factors"
    wf["A1"] = "Routes of the model and proposed/current ratio by pair of areas"; wf["A1"].font = F_TITLE
    table_head(wf, 3, ["Pair of areas", "Route", "FPC activities", "Route type", "Current route P0 (r.u.)",
                       "Proposed route C2b (r.u.)", "Ratio (proposed/current)"], [13, 42, 18, 13, 16, 18, 16])
    for i, (p, desc, acts, kind) in enumerate(PAIRS, start=4):
        put(wf, i, 1, p, al=CEN); put(wf, i, 2, desc); put(wf, i, 3, acts); put(wf, i, 4, kind)
        put(wf, i, 5, L[("P0", p)], F_IN, "0.00"); put(wf, i, 6, L[(PROPOSED, p)], F_IN, "0.00")
        put(wf, i, 7, f"=F{i}/E{i}", F_TXT, "0.000")
    wf["E4"].comment = Comment("Source: corelap_model_BIOCRETO.py, function routes(), on results/geometry_and_layouts.json "
                               "(Dijkstra, centroid, base scenario). Values in r.u. with full precision.", "BIOCRETO")
    n = 4 + len(PAIRS)
    wf.cell(n + 1, 1, "Routes computed by the model (blue text = input data). The ratio is applied to the distance recorded in the FPC; "
                      "r.u. are not converted to meters.").font = F_TXT
    # ---- Current FPC
    wa = wb.create_sheet("FPC_current")
    wa["A1"] = "Current FPC (recorded, one order)"; wa["A1"].font = F_TITLE
    table_head(wa, 3, ["No.", "Description of the activity", "Class", "Quantity", "Distance (m)", "Time (s)",
                       "Distance D-U (m)", "Distance D-A (m)", "Time T-U (s)", "Time T-A (s)", "Remarks"],
               [6, 46, 7, 9, 11, 10, 13, 13, 12, 12, 30])
    for i, f in enumerate(current, start=4):
        put(wa, i, 1, f["N"], al=CEN); put(wa, i, 2, E.FPC_TEXT[f["N"]][0]); put(wa, i, 3, f["classification"], al=CEN)
        put(wa, i, 4, f["quantity"], F_IN); put(wa, i, 5, f["recorded_distance_m"], F_IN, "0.0")
        put(wa, i, 6, f["recorded_time_s"], F_IN, "0.0")
        put(wa, i, 7, f'=IF(E{i}="","",IF(OR(A{i}=8,A{i}=9),E{i}*D{i},E{i}))', fmt_="0.0")
        put(wa, i, 8, f'=IF(E{i}="","",E{i})', fmt_="0.0")
        put(wa, i, 9, f'=IF(OR(A{i}=8,A{i}=9,A{i}=10),F{i}*D{i},F{i})', fmt_="0.0")
        put(wa, i, 10, f"=F{i}", fmt_="0.0")
        put(wa, i, 11, E.FPC_TEXT[f["N"]][1] or ("distance not recorded" if f["recorded_distance_m"] is None else ""))
    ua = 3 + len(current)
    t = ua + 1
    put(wa, t, 2, "Total", F_TOT, fill=FILL_TOT)
    for col in range(4, 11):
        L_ = get_column_letter(col)
        put(wa, t, col, f"=SUM({L_}4:{L_}{ua})", F_TOT, "0.0", FILL_TOT)
    # ---- Proposed FPC
    wp = wb.create_sheet("FPC_proposed")
    wp["A1"] = "Proposed FPC (layout C2b; estimated with the model, not implemented)"; wp["A1"].font = F_TITLE
    table_head(wp, 3, ["No.", "Description of the activity", "Class", "Quantity", "Pair of areas", "Adjustment",
                       "Distance ratio", "Time ratio", "Distance (m)", "Time (s)",
                       "Distance D-U (m)", "Distance D-A (m)", "Time T-U (s)", "Time T-A (s)"],
               [6, 46, 7, 9, 12, 18, 10, 10, 11, 10, 13, 13, 12, 12])
    for i, f in enumerate(current, start=4):
        n_ = f["N"]; pair = ROUTE_OF.get(n_)
        adj = "no change" if not pair else ("distance only" if n_ in DISTANCE_ONLY else "distance and time")
        put(wp, i, 1, f"=FPC_current!A{i}", F_LNK, al=CEN); put(wp, i, 2, f"=FPC_current!B{i}", F_LNK)
        put(wp, i, 3, f"=FPC_current!C{i}", F_LNK, al=CEN); put(wp, i, 4, f"=FPC_current!D{i}", F_LNK)
        put(wp, i, 5, pair or "—", al=CEN); put(wp, i, 6, adj, al=CEN)
        put(wp, i, 7, f'=IF(E{i}="—",1,INDEX(Model_factors!$G$4:$G${n - 1},MATCH(E{i},Model_factors!$A$4:$A${n - 1},0)))', fmt_="0.000")
        put(wp, i, 8, f'=IF(F{i}="distance and time",G{i},1)', fmt_="0.000")
        est_fill = FILL_EST if pair else None
        put(wp, i, 9, f'=IF(FPC_current!E{i}="","",ROUND(FPC_current!E{i}*G{i},1))', fmt_="0.0", fill=est_fill)
        put(wp, i, 10, f"=ROUND(FPC_current!F{i}*H{i},1)", fmt_="0.0", fill=est_fill if adj == "distance and time" else None)
        put(wp, i, 11, f'=IF(I{i}="","",IF(OR(A{i}=8,A{i}=9),I{i}*D{i},I{i}))', fmt_="0.0")
        put(wp, i, 12, f'=IF(I{i}="","",I{i})', fmt_="0.0")
        put(wp, i, 13, f"=IF(OR(A{i}=8,A{i}=9,A{i}=10),J{i}*D{i},J{i})", fmt_="0.0")
        put(wp, i, 14, f"=J{i}", fmt_="0.0")
    put(wp, t, 2, "Total", F_TOT, fill=FILL_TOT)
    for col in (4, 9, 10, 11, 12, 13, 14):
        L_ = get_column_letter(col)
        put(wp, t, col, f"=SUM({L_}4:{L_}{ua})", F_TOT, "0.0", FILL_TOT)
    wp.cell(t + 2, 1, "Yellow cells: estimated values (ratio of the pair of areas × recorded value, rounded to 0.1). "
                      "The other activities keep the record.").font = F_TXT
    # ---- Summary (CURRENT / PROPOSED / SAVINGS)
    wr = wb.create_sheet("Summary", 0)
    wr["A1"] = "Summary of the FPC: current versus proposed (layout C2b)"; wr["A1"].font = F_TITLE
    table_head(wr, 3, ["Activity", "Symbol", "Current", "Proposed", "Savings", "Change"], [34, 9, 12, 12, 12, 12])
    rows = [(label, s, f'=COUNTIF(FPC_current!$C$4:$C${ua},"{c}")', f'=COUNTIF(FPC_proposed!$C$4:$C${ua},"{c}")', "0")
            for c, s, label in SYMBOLS]
    rows.append(("Total records", "", "=SUM(C4:C8)", "=SUM(D4:D8)", "0"))
    for label, ca, cp in (("Available distances D-U (m)", "G", "K"), ("Available distances D-A (m)", "H", "L"),
                          ("Sum of durations T-U (s)", "I", "M"), ("Sum of durations T-A (s)", "J", "N")):
        rows.append((label, "", f"=SUM(FPC_current!{ca}4:{ca}{ua})", f"=SUM(FPC_proposed!{cp}4:{cp}{ua})", "0.0"))
    plant = [("Within-plant distance D-U (m)", "G", "K"), ("Within-plant distance D-A (m)", "H", "L"),
             ("Within-plant time T-U (s)", "I", "M"), ("Within-plant time T-A (s)", "J", "N")]
    i0, i1 = 4 + 28, 4 + 37          # rows of records 29 to 38 (external cycle)
    for label, ca, cp in plant:
        rows.append((label, "", f"=SUM(FPC_current!{ca}4:{ca}{ua})-SUM(FPC_current!{ca}{i0}:{ca}{i1})",
                     f"=SUM(FPC_proposed!{cp}4:{cp}{ua})-SUM(FPC_proposed!{cp}{i0}:{cp}{i1})", "0.0"))
    for i, (label, s, fa, fp, nf) in enumerate(rows, start=4):
        tot = label.startswith("Total")
        put(wr, i, 1, label, F_TOT if tot else F_TXT, fill=FILL_TOT if tot else None)
        put(wr, i, 2, s, Font(name="DejaVu Sans", size=9), al=CEN)
        put(wr, i, 3, fa, F_LNK, nf); put(wr, i, 4, fp, F_LNK, nf)
        put(wr, i, 5, f"=C{i}-D{i}", F_TXT, nf)
        put(wr, i, 6, f'=IF(C{i}=0,"—",(D{i}-C{i})/C{i})', F_TXT, "0.0%")
    k = 4 + len(rows) + 1
    notes = [
        "Savings = current − proposed; change = (proposed − current) / current.",
        "Within plant: excludes the external cycle 29–38 (trip to the site, discharge and return), which does not depend on the layout.",
        "The totals of available distances include 33 m at the construction site. The outbound and return trips (29 and 38) have no recorded distance.",
        "D-U/T-U: activities 8 and 9 (distance) and 8–10 (time) are multiplied by their quantity (7). D-A/T-A: they are added as recorded.",
        "Proposed: each route between areas is multiplied by the ratio of the model routes (sheet Model_factors). "
        "The other activities keep the record. It is a model estimate: the proposal has been neither implemented nor measured.",
        "The sums are arithmetic: they are neither observed cycle times nor labor hours.",
    ]
    for j, s in enumerate(notes):
        c = wr.cell(k + j, 1, "• " + s); c.font = F_TXT
    for ws in wb.worksheets:
        ws.sheet_view.showGridLines = False
        ws.freeze_panes = "A4"
    path = os.path.join(FPC_DIR, "FPC_comparison_BIOCRETO.xlsx")
    wb.save(path)
    return path


# ------------------------------------------------------------------ main
def main():
    os.makedirs(FPC_DIR, exist_ok=True)
    L, factor, current, prop, r0, r1 = compute()
    # checks: the current FPC matches the package and the routes reproduce the article
    assert (r0["DU"], r0["DA"], r0["TU"], r0["TA"]) == (477, 261, 8253, 5373)
    assert abs(L[("P0", "LD_veh_DU")] - 1130.67) < 0.01 and abs(L[(PROPOSED, "LD_veh_DU")] - 489.53) < 0.01
    assert abs(L[("P0", "LD_ped")] - 365.13) < 0.01 and abs(L[(PROPOSED, "LD_ped")] - 135.53) < 0.01
    assert r1["n_records"] == 40 and all(r0["by_class"][c]["n"] == r1["by_class"][c]["n"] for c in "OTIDS")
    write_csv(L, factor, current, prop, r0, r1)
    excel(L, current)
    word(L, factor, current, prop, r0, r1)
    with open(os.path.join(RES, "fpc_before_after_summary.json"), "w", encoding="utf-8") as fh:
        json.dump(dict(ratios={p: round(v, 6) for p, v in factor.items()},
                       routes_ru={f"{k}|{p}": round(v, 4) for (k, p), v in L.items()},
                       current={k: v for k, v in r0.items()}, proposed={k: v for k, v in r1.items()}),
                  fh, ensure_ascii=False, indent=1)
    for k in ("DU", "DA", "TU", "TA", "DU_plant", "DA_plant", "TU_plant", "TA_plant"):
        print(f"{k:10s} current {r0[k]:8.1f}  proposed {r1[k]:8.1f}  savings {r0[k] - r1[k]:7.1f}  ({var(r0[k], r1[k]):+.1f}%)")
    print("outputs in", RES, "and", FPC_DIR)


if __name__ == "__main__":
    main()
