# -*- coding: utf-8 -*-
"""Imagenes del DAP actual y del DAP propuesto para el Anexo D (Figuras D1-D4).

Convierte en PNG (250 ppp, sin margenes blancos ni pie de pagina) las hojas del formato
evidencia/Anexo_DAP_actual_y_propuesto_BIOCRETO.pdf, que genera dap_antes_despues_BIOCRETO.py:
paginas 2-3 = DAP actual, paginas 4-5 = DAP propuesto. Requiere PyMuPDF.
Uso: python complementos_articulo/imagenes_dap.py [carpeta del paquete]
"""
import os
import sys
import subprocess
from io import BytesIO

import numpy as np
try:
    import pymupdf as fitz
except ModuleNotFoundError:
    fitz = None
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
PAQ = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.normpath(os.path.join(AQUI, ".."))
PDF = os.path.join(PAQ, "evidencia", "Anexo_DAP_actual_y_propuesto_BIOCRETO.pdf")
SALIDA = os.path.join(PAQ, "figuras")
HOJAS = {"fig_DAP_actual_hoja1": 1, "fig_DAP_actual_hoja2": 2,
         "fig_DAP_propuesto_hoja1": 3, "fig_DAP_propuesto_hoja2": 4}

if fitz is None:
    from pypdf import PdfReader
    pdf = PdfReader(PDF)

for nombre, i in HOJAS.items():
    if fitz is not None:
        with fitz.open(PDF) as doc:
            pag = doc[i]
            pie = [b[1] for b in pag.get_text("blocks") if "gina" in b[4] and b[1] > pag.rect.height * 0.85]
            clip = fitz.Rect(0, 0, pag.rect.width, min(pie) - 2 if pie else pag.rect.height)
            pix = pag.get_pixmap(dpi=250, clip=clip)
            im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    else:
        pagina = str(i + 1)
        limites = ["-f", pagina, "-l", pagina]
        imagen = subprocess.check_output(["pdftoppm", *limites, "-r", "250", "-singlefile", "-png", PDF])
        im = Image.open(BytesIO(imagen)).convert("RGB")
        pag = pdf.pages[i]
        alto = float(pag.mediabox.height)
        pie = []
        def texto(fragmento, matriz, local, fuente, tamano):
            y = local[4] * matriz[1] + local[5] * matriz[3] + matriz[5]
            if "gina" in fragmento and 0 < y < alto * 0.15:
                pie.append(alto - y - tamano)
        pag.extract_text(visitor_text=texto)
        if pie:
            im = im.crop((0, 0, im.width, round(im.height * (min(pie) - 2) / alto)))
    a = np.asarray(im.convert("L")) < 245
    filas = np.where(a.any(axis=1))[0]
    cols = np.where(a.any(axis=0))[0]
    m = 20
    im = im.crop((max(cols[0] - m, 0), max(filas[0] - m, 0),
                  min(cols[-1] + m, im.width), min(filas[-1] + m, im.height)))
    im.save(os.path.join(SALIDA, nombre + ".png"), dpi=(250, 250))
    print(nombre, im.size, "alto/ancho = %.2f" % (im.height / im.width))

# Lámina comparativa de las cuatro hojas (Figura D5).
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

CM = 1 / 2.54
hojas = [Image.open(os.path.join(SALIDA, n + ".png")) for n in HOJAS]
alto = max(h.height / h.width for h in hojas)
fig = plt.figure(figsize=(17.4 * CM, (17.4 / 4.25) * alto * CM + 0.55 * CM))
anch = 0.235
x0 = [0.0, anch + 0.006, 0.5 + 0.012, 0.5 + anch + 0.018]
for k, (h, x) in enumerate(zip(hojas, x0)):
    ax = fig.add_axes([x, 0, anch, 1 - 0.55 / ((17.4 / 4.25) * alto + 0.55)])
    ax.imshow(h, interpolation="lanczos")
    ax.set_xlim(0, h.width); ax.set_ylim(h.width * alto, 0)
    ax.axis("off")
fig.text(0.24, 0.985, "(a) DAP registrado", ha="center", va="top", fontsize=8, fontweight="bold")
fig.text(0.76, 0.985, "(b) DAP propuesto (C2b)", ha="center", va="top", fontsize=8, fontweight="bold")
fig.add_artist(plt.Line2D([0.5 + 0.006, 0.5 + 0.006], [0.02, 0.95], color="0.6", lw=0.6))
fig.savefig(os.path.join(SALIDA, "fig_DAP_antes_despues.png"), dpi=600)
print("fig_DAP_antes_despues", fig.get_size_inches() / CM)
