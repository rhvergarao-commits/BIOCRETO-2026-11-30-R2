# -*- coding: utf-8 -*-
"""Busca, para cada banda de ancho completo, el desplazamiento (en parrafos) respecto de su cita
que deja menos espacio en blanco en las paginas. Mide sobre el PDF que produce LibreOffice."""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

import pymupdf
from docx import Document
from docx.oxml.ns import qn
import maquetacion_BIOCRETO as MQ

CM = 28.3465


def blanco_por_pagina(pdf):
    doc = pymupdf.open(pdf)
    top, bot = MQ.MARG_T * CM, (MQ.PAG_H - MQ.MARG_B) * CM
    xl0, xl1 = MQ.MARG_LR * CM, (MQ.MARG_LR + MQ.ANCHO_COL) * CM
    xr0, xr1 = (MQ.MARG_LR + MQ.ANCHO_COL + MQ.SEP_COL) * CM, (MQ.PAG_W - MQ.MARG_LR) * CM
    res = []
    for p in doc:
        cajas = [pymupdf.Rect(b[:4]) for b in p.get_text("blocks")]
        cajas += [pymupdf.Rect(i["bbox"]) for i in p.get_image_info()]
        cajas += [d["rect"] for d in p.get_drawings()]
        cajas = [c for c in cajas if c.y0 > top - 2 and c.y1 < bot + 4 and c.height < 2000]
        g = []
        for x0, x1 in ((xl0, xl1), (xr0, xr1)):
            ys = [c.y1 for c in cajas if c.x1 > x0 + 2 and c.x0 < x1 - 2]
            g.append(max(0.0, bot - max(ys)) / CM if ys else (bot - top) / CM)
        texto = p.get_text()
        res.append({"blanco": sum(g) / 2, "texto": texto, "solapes": solapes(p)})
    return res


def solapes(p):
    """Area (pt2) de lineas de texto superpuestas a imagenes o a otras lineas: indica maquetacion rota."""
    lineas = []
    for b in p.get_text("dict")["blocks"]:
        for ln in b.get("lines", []):
            if "".join(s["text"] for s in ln["spans"]).strip():
                lineas.append(pymupdf.Rect(ln["bbox"]))
    imgs = [pymupdf.Rect(i["bbox"]) for i in p.get_image_info()]
    total = 0.0
    for t in lineas:
        for im in imgs:
            r = t & im
            if not r.is_empty and r.get_area() > 30:
                total += r.get_area()
    for a in range(len(lineas)):
        for b in range(a + 1, len(lineas)):
            r = lineas[a] & lineas[b]
            if not r.is_empty and r.get_area() > 30:
                total += r.get_area()
    return total


def paginas_de(pags, rotulo):
    """Primera pagina con una linea que empieza por el rotulo (leyenda, no cita en el texto)."""
    for k, p in enumerate(pags):
        if any(l.strip().startswith(rotulo) for l in p["texto"].split("\n")):
            return k
    return None


def renderizar(docx_raw, despl, carpeta, n):
    out = os.path.join(carpeta, f"c{n}.docx")
    MQ.maquetar(docx_raw, out, despl)
    perfil = f"file://{carpeta}/perfil{n % 4}"
    return subprocess.Popen(["soffice", f"-env:UserInstallation={perfil}", "--headless", "--convert-to", "pdf",
                             "--outdir", carpeta, out], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL), \
        os.path.join(carpeta, f"c{n}.pdf")


def evaluar(docx_raw, candidatos, carpeta, contador):
    """Renderiza los candidatos (dicts de desplazamientos) de cuatro en cuatro y devuelve sus paginas."""
    salida = []
    for lote in range(0, len(candidatos), 4):
        procs = []
        for dd in candidatos[lote:lote + 4]:
            contador[0] += 1
            procs.append((dd,) + renderizar(docx_raw, dd, carpeta, contador[0]))
        for dd, pr, pdf in procs:
            pr.wait()
            salida.append((dd, blanco_por_pagina(pdf)))
    return salida


def firmas_tablas(docx_raw):
    """Texto de la ultima fila de cada tabla del cuerpo (sin espacios), para detectar tablas partidas."""
    hijos = list(Document(docx_raw).element.body)
    firmas = {}
    for i, h in enumerate(hijos[:-1]):
        if MQ._estilo(h) == "Heading1" and MQ._texto(h).startswith("Anexo"):
            break
        if MQ._estilo(h) == "TableCaption" and hijos[i + 1].tag == qn("w:tbl"):
            m = re.match(r"^(Tabla \d+)\.", MQ._texto(h))
            if m:
                firmas[m.group(1)] = re.sub(r"\s+", "", MQ._texto(hijos[i + 1].findall(qn("w:tr"))[-1]))
    return firmas


def tablas_partidas(pags, firmas, hasta=None):
    """Tablas cuya leyenda y ultima fila quedan en paginas distintas (LibreOffice parte las tablas
    de columna aunque todas sus filas lleven 'mantener con el siguiente')."""
    hasta = len(pags) if hasta is None else hasta
    textos = [re.sub(r"\s+", "", p["texto"]) for p in pags]
    malas = []
    for t, firma in firmas.items():
        pc = paginas_de(pags, t + ".")
        pf = next((k for k, tx in enumerate(textos) if firma in tx), None)
        if pc is not None and pf is not None and pc <= hasta and pf != pc:
            malas.append(t)
    return malas


def costo(pags, hasta, firmas=None):
    """Espacio en blanco (cm) de las paginas anteriores a 'hasta'; una superposicion o una tabla
    partida invalidan el caso."""
    c = sum(p["blanco"] for p in pags[:hasta])
    if sum(p["solapes"] for p in pags[:hasta + 1]) > 50:
        c += 1000
    if firmas and tablas_partidas(pags, firmas, hasta):
        c += 1000
    return c


def optimizar(docx_raw, rango=range(-3, 7), salida_json=None, verbose=True, pasadas=2):
    carpeta = tempfile.mkdtemp(prefix="maq_")
    inf = []
    MQ.maquetar(docx_raw, os.path.join(carpeta, "x.docx"), {}, informe=inf)
    flot = [ident for _, g in sorted(inf) for ident in g]      # en orden del documento
    despl = {}
    contador = [0]
    firmas = firmas_tablas(docx_raw)
    for pasada in range(pasadas):
        for i, ident in enumerate(flot):
            sig = flot[i + 1] if i + 1 < len(flot) else None
            cands = []
            for k in rango:
                dd = dict(despl)
                dd[ident] = k
                cands.append(dd)
            res = []
            for dd, pags in evaluar(docx_raw, cands, carpeta, contador):
                ref = paginas_de(pags, "Referencias") or len(pags)
                if pasada == 0 and sig:
                    lim = paginas_de(pags, f"{sig}.")
                    lim = min(lim if lim is not None else ref, ref)
                else:
                    lim = ref
                k = dd[ident]
                res.append((costo(pags, lim, firmas) + 0.3 * abs(k) + (0.3 if k < 0 else 0), k, dd, len(pags)))
            res.sort(key=lambda r: (r[0], abs(r[1])))
            c, k, dd, npag = res[0]
            despl = dd
            if verbose:
                print(pasada + 1, ident, "->", k, f"costo {c:.2f}", "pags", npag, " | ".join(
                    f"{r[1]}:{r[0]:.1f}" for r in sorted(res, key=lambda r: r[1])), flush=True)
    shutil.rmtree(carpeta, ignore_errors=True)
    if salida_json:
        json.dump(despl, open(salida_json, "w"), indent=1, ensure_ascii=False)
    return despl


if __name__ == "__main__":
    t = time.time()
    d = optimizar(sys.argv[1], salida_json=sys.argv[2] if len(sys.argv) > 2 else None)
    print(d, f"{time.time() - t:.0f} s")
