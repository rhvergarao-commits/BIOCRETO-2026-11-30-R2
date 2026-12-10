# -*- coding: utf-8 -*-
"""Arma articulo_BIOCRETO.md (texto completo con anexos), articulo_BIOCRETO.docx y articulo_BIOCRETO.pdf,
maquetados a dos columnas (maquetacion_BIOCRETO.py).
Requiere pandoc y LibreOffice (soffice, con el modulo Math y el diccionario de separacion silabica en espanol,
paquetes libreoffice-math e hyphen-es). Ejecutar despues del modelo, las figuras y las verificaciones.
Con --optimizar recalcula la posicion de las figuras y tablas anchas (requiere PyMuPDF); si no, usa
manuscrito/posiciones_bandas.json.
"""
import csv
import json
import os
import shutil
import subprocess

import numpy as np

import maquetacion_BIOCRETO as MQ
import modelo_corelap_BIOCRETO as M

AQUI = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(AQUI, "resultados")
G = json.load(open(os.path.join(RES, "geometria_y_distribuciones.json"), encoding="utf-8"))
V = json.load(open(os.path.join(RES, "verificaciones.json"), encoding="utf-8"))
POSICIONES = os.path.join(AQUI, "manuscrito", "posiciones_bandas.json")


def tabla_md(cab, filas, alin=None):
    alin = alin or ["---"] * len(cab)
    out = ["| " + " | ".join(cab) + " |", "|" + "|".join(alin) + "|"]
    out += ["| " + " | ".join(str(x) for x in f) + " |" for f in filas]
    return "\n".join(out)


def leer_resultados(nombre):
    with open(os.path.join(RES, nombre), encoding="utf-8-sig", newline="") as archivo:
        return list(csv.DictReader(archivo))


def tabla_comparacion_base():
    nombre = {"P0": "P0", "C1a": "C1a", "C2a": "C2a", "C2b": "C2b", "C3a": "C3"}
    with open(os.path.join(AQUI, "resultados_BIOCRETO.csv"), encoding="utf-8", newline="") as archivo:
        base = [r for r in csv.DictReader(archivo) if r["configuracion"] in nombre]
    filas = []
    for r in base:
        clave = r["configuracion"]
        filas.append([nombre[clave], r["A_cumplidas"], r["X_presentes"], f"{float(r['IDL_norm']):.3f}",
                      f"{float(r['LD_veh_DU']):.2f}", f"{float(r['LD_ped']):.2f}",
                      f"{float(r['d_8_acceso']):.2f}", "—" if clave == "P0" else
                      str(sum(a != b for a, b in zip(G["distribuciones"]["P0"], G["distribuciones"][clave])))])
    return ("Table: Tabla 3. Comparación de P0 y las alternativas factibles del escenario base.\n\n" +
            tabla_md(["Config.", "A", "X", "IDL\\*", "LDveh", "LDped", "8–acceso", "Celdas reasignadas"], filas) +
            "\n\n*Nota.* A y X son recuentos de pares. LDveh (D-U) y LDped se expresan en mov·u.r. La distancia "
            "8–acceso se expresa en u.r. Las celdas reasignadas se cuentan respecto de P0, sobre 1302 (Anexo B).")


def tabla_resumen_dap():
    r = json.load(open(os.path.join(RES, "resumen_DAP_antes_despues.json"), encoding="utf-8"))
    actual, estimado = r["actual"], r["propuesto"]
    campos = [("DU_planta", "Distancias internas D-U (m)"), ("DA_planta", "Distancias internas D-A (m)"),
              ("TU_planta", "Duraciones internas T-U (s)"), ("TA_planta", "Duraciones internas T-A (s)"),
              ("DU", "Distancias disponibles D-U (m)"), ("DA", "Distancias disponibles D-A (m)"),
              ("TU", "Duraciones de los 40 registros T-U (s)"), ("TA", "Duraciones de los 40 registros T-A (s)")]
    filas = [[rotulo, f"{actual[k]:.1f}", f"{estimado[k]:.1f}", f"{100 * (estimado[k] / actual[k] - 1):.1f} %".replace("-", "−")]
             for k, rotulo in campos]
    return ("Table: Tabla 4. Sumas del DAP registrado y del DAP proyectado para C2b.\n\n" +
            tabla_md(["Suma de registros", "Actual", "Proyectada", "Variación"], filas, ["---", "--:", "--:", "--:"]) +
            "\n\n*Nota.* Los subtotales internos excluyen los registros 29–38. Las sumas de distancias disponibles "
            "incluyen 33 m consignados en obra y carecen de distancias de ida y retorno. Las duraciones son sumas "
            "aritméticas de actividades. Los 40 registros conservan sus 24 operaciones, 11 transportes, cuatro "
            "inspecciones y un almacenamiento, con sus cantidades respectivas (Anexo D).")


def tabla_evacuacion():
    rutas = leer_resultados("evacuacion_rutas_base.csv")
    filas = []
    for clave in ("P0", "C1a", "C2a", "C2b", "C3"):
        grupo = {r["origen"]: r for r in rutas if r["configuracion"] == clave}
        longitudes = [float(grupo[str(a)]["longitud_ur"]) for a in (3, 4, 5, 6)]
        filas.append([clave, *[f"{n:.2f}" for n in longitudes], f"{max(longitudes):.2f}",
                      sum(r["cruza_patio"] == "True" for r in grupo.values())])
    return ("Table: Tabla B5. Rutas modeladas de evacuación al punto de encuentro (área 8), escenario base, en u.r.\n\n" +
            tabla_md(["Config.", "3 a 8", "4 a 8", "5 a 8", "6 a 8", "Máxima", "Cruzan patio"], filas))


def sensibilidad_referencias():
    filas = leer_resultados("sensibilidad_referencias_P0.csv")
    factibles = [r for r in filas if r["factible"] == "True"]
    deltas = [float(r["delta_IDL_C2b_P0"]) for r in factibles]
    celdas = [int(r["celdas_distintas"]) for r in filas]
    intervalo = (f"fue de {min(deltas):.3f} en todas" if min(deltas) == max(deltas) else
                 f"varió entre {min(deltas):.3f} y {max(deltas):.3f}")
    return ("Se desplazó una referencia a la vez en cuatro direcciones ortogonales, por un lado de celda (2.5 u.r.), "
            "para las áreas 1, 2, 5 y 8. Se conservaron el contorno, las cuotas y el acceso. Se reconstruyó P0 con el "
            "mismo algoritmo y se mantuvo fija C2b. Las 16 perturbaciones modificaron entre "
            f"{min(celdas)} y {max(celdas)} celdas. Entre las {len(factibles)} referencias reconstruidas factibles, "
            f"la diferencia de IDL\\* C2b − P0 {intervalo}. "
            "El ensayo mide la sensibilidad local a las referencias estimadas dentro del modelo. "
            "El CSV sensibilidad_referencias_P0.csv conserva los 16 escenarios, "
            "incluidas las faltas de factibilidad y las fronteras 1–2, 5–7 y 7–8.")


def anexo_a():
    M0 = M.matriz("M0")
    t = []
    nombres = {"P0": "P0", "C1a": "C1a", "C1b": "C1b (no factible)", "C2a": "C2a", "C2b": "C2b", "C3a": "C3"}
    for k, nom in nombres.items():
        F = np.array(G["fronteras"][k])
        pares = [f"{i}–{j} ({M0[(i, j)]})" for i in M.AREAS for j in M.AREAS if i < j and F[i, j] >= 1]
        t.append([nom, len(pares), ", ".join(pares)])
    return ("Table: Tabla B4. Pares adyacentes por configuración (escenario base).\n\n" +
            tabla_md(["Configuración", "Pares adyacentes", "Lista (relación en M0)"], t, ["---", "--:", "---"]))


def anexo_b():
    t = [[v["codigo"], v["comprobacion"], v["resultado"], v["evidencia"]] for v in V]
    return ("Las comprobaciones V1–V11 se ejecutan con verificaciones_BIOCRETO.py y se guardan en resultados/verificaciones.json. "
            "Documentan la verificación de la implementación y de sus cifras exportadas para los escenarios del estudio.\n\n"
            "Table: Tabla E1. Verificaciones del programa y del manuscrito.\n\n" +
            tabla_md(["Código", "Comprobación", "Resultado", "Evidencia"], t))


def anexo_d():
    return """La versión del paquete BIOCRETO-2026-11-30-R2 contiene los parámetros en parametros_BIOCRETO.json y el entorno de referencia en requirements.txt. LEEME_BIOCRETO.md detalla el orden de ejecución, las versiones usadas en esta revisión y los archivos que sustentan cada resultado principal. El modelo principal es determinista. Las poblaciones de referencia y la sensibilidad global usan la semilla 20261117. Los programas de complementos_articulo generan las figuras principales, el resumen del DAP y las comprobaciones de rutas y referencias de P0.

Table: Tabla F1. Archivos del paquete de reproducibilidad.

| Archivo | Contenido |
|---|---|
| articulo_BIOCRETO.docx / .pdf / .md | Manuscrito completo |
| base_datos_BIOCRETO.xlsx | Registros, escenarios, matrices, parámetros, resultados y sensibilidad, con procedencia |
| modelo_corelap_BIOCRETO.py | Datos del proceso, CORELAP, rutas, restricciones, IDL y sensibilidad |
| parametros_BIOCRETO.json | Áreas, matrices, escalas, geometría, intensidades y escenarios |
| resultados_BIOCRETO.csv | Indicadores del escenario base por configuración |
| resultados/ | Registros de construcción, sensibilidad, verificaciones, geometría, indicadores clave y DAP propuesto |
| figuras/ | Figuras 1–5 (flujo del programa, extracto del código, distribuciones, desglose de indicadores y DAP antes y después) y figuras de los anexos A–D |
| complementos_articulo/ | Generadores de figuras y DAP. comprobar_revision_BIOCRETO.py exporta las rutas de evacuación (Tabla B5) y la sensibilidad local de P0 (Anexo C.7) |
| evidencia/ | DAP, DOP y boceto de la distribución actual en Word y PDF; comparación del DAP actual y propuesto en Word, PDF y Excel con fórmulas |
| analisis_complementarios_BIOCRETO.py | Sensibilidad a las definiciones (punto de transferencia, tolerancia de adyacencia, escala R semántica, PR en potencias de 4, actividad 8, penalización peatonal) |
| comprobacion_independiente_BIOCRETO.py | Recalculo independiente de índices y rutas vehiculares |
| analisis_complementarios/ | Auditoría independiente, informe de respaldo bibliográfico y refuerzo cuantitativo (poblaciones de referencia, Pareto, Sobol, SMAA, robustez de secuencias), con su código y resultados |
| maquetacion_BIOCRETO.py, optimizar_maquetacion_BIOCRETO.py | Maquetación a dos columnas del Word y del PDF y ubicación de las figuras de ancho completo (manuscrito/posiciones_bandas.json) |
| LEEME_BIOCRETO.md | Instrucciones de reproducción y alcance |

El paquete contiene transcripciones, parámetros y recursos derivados de las fuentes del caso. Los originales del plan, el DOP, el Excel del DAP y el mapa de riesgos se describen en el Anexo A. La Figura A2 reproduce el diagrama incluido en el plan."""


def anexo_dap():
    import csv
    def leer(nombre):
        with open(os.path.join(RES, nombre), encoding="utf-8-sig") as fh:
            return list(csv.DictReader(fh))

    def num(x):
        if x in ("", None):
            return "—"
        v = float(x)
        return f"{v:.0f}" if v == int(v) else f"{v:.1f}"
    clase = {"O": "O", "T": "T", "I": "I", "A": "A", "D": "D"}
    t1 = []
    for f in leer("tabla_recorridos_DAP_antes_despues.csv"):
        t1.append([f["N"], f["actividad"], f["clase"], f["par_de_areas"], f"{float(f['ruta_P0_ur']):.2f}",
                   f"{float(f['ruta_C2b_ur']):.2f}", f"{float(f['razon']):.3f}",
                   f"{num(f['distancia_actual_m'])} → {num(f['distancia_propuesta_m'])}",
                   f"{num(f['tiempo_actual_s'])} → {num(f['tiempo_propuesto_s'])}"
                   if f["tiempo_actual_s"] != f["tiempo_propuesto_s"] else f"{num(f['tiempo_actual_s'])} (sin cambio)"])
    act = {int(f["N"]): f for f in leer("dap_registros.csv")}
    pro = leer("dap_propuesto_registros.csv")
    t2 = []
    for f in pro:
        a = act[int(f["N"])]
        assert a["clasificacion"] == f["clasificacion"] and a["cantidad"] == f["cantidad"]
        t2.append([f["N"], f["descripcion"], clase[f["clasificacion"]], f["cantidad"],
                   num(a["distancia_registrada_m"]), num(f["distancia_propuesta_m"]),
                   num(a["tiempo_registrado_s"]), num(f["tiempo_propuesto_s"])])
    R = json.load(open(os.path.join(RES, "resumen_DAP_antes_despues.json"), encoding="utf-8"))
    ac, pr = R["actual"], R["propuesto"]
    # los totales del resumen deben salir de los registros
    sum_a = sum(float(a["distancia_DA_m"] or 0) for a in act.values())
    sum_p = sum(float(f["distancia_DA_m"] or 0) for f in pro)
    assert abs(sum_a - ac["DA"]) < 1e-6 and abs(sum_p - pr["DA"]) < 1e-6
    t2.append(["", "**Total con repeticiones del cargador (D-U, T-U)**", "", "", num(ac["DU"]), num(pr["DU"]),
               num(ac["TU"]), num(pr["TU"])])
    t2.append(["", "**Total con valores registrados (D-A, T-A)**", "", "", num(ac["DA"]), num(pr["DA"]),
               num(ac["TA"]), num(pr["TA"])])
    return ("Table: Tabla D1. Recorridos entre áreas del DAP ajustados con las rutas del modelo (valores por registro).\n\n" +
            tabla_md(["N.º", "Actividad", "Clase", "Par", "Ruta P0 (u.r.)", "Ruta C2b (u.r.)", "Razón",
                      "Distancia (m)", "Tiempo (s)"], t1, ["--:", "---", ":-:", ":-:", "--:", "--:", "--:", ":-:", ":-:"]) +
            "\n\n*Nota:* rutas de Dijkstra del modelo con puntos de transferencia en el centroide (escenario base). "
            "Razón = ruta C2b / ruta P0. La actividad 8 es una operación: se ajusta su distancia, que corresponde al "
            "retorno del cargador, y se conserva su tiempo. Los valores propuestos se redondean a 0.1 por registro.\n\n"
            "Table: Tabla D2. DAP actual y DAP propuesto (distribución C2b), por actividad (valores por registro).\n\n" +
            tabla_md(["N.º", "Actividad", "Clase", "Cant.", "Distancia actual (m)", "Distancia propuesta (m)",
                      "Tiempo actual (s)", "Tiempo propuesto (s)"], t2,
                     ["--:", "---", ":-:", "--:", "--:", "--:", "--:", "--:"]) +
            "\n\n*Nota:* clase O: operación; T: transporte; I: inspección; A: almacenamiento. Los valores propuestos "
            "solo cambian en los recorridos entre áreas de la Tabla D1. Las actividades 8–10 tienen cantidad 7; en los "
            "totales D-U y T-U se multiplican por siete (8–9 en distancia; 8–10 en tiempo). Las actividades 29–38 forman "
            "el ciclo externo y no cambian. Propuesto = estimación del modelo, no medición.")


def construir_md():
    s = open(os.path.join(AQUI, "manuscrito", "plantilla_articulo.md"), encoding="utf-8").read()
    for k, f in (("ANEXO_A_TABLA", anexo_a), ("ANEXO_B_TABLA", anexo_b), ("ANEXO_D_TEXTO", anexo_d),
                 ("ANEXO_DAP_TABLAS", anexo_dap), ("TABLA_COMPARACION_BASE", tabla_comparacion_base),
                 ("TABLA_RESUMEN_DAP", tabla_resumen_dap), ("RUTAS_EVACUACION_BASE", tabla_evacuacion),
                 ("SENSIBILIDAD_REFERENCIAS_P0", sensibilidad_referencias)):
        s = s.replace(k, f())
    out = os.path.join(AQUI, "articulo_BIOCRETO.md")
    open(out, "w", encoding="utf-8").write(s)
    return out


def ecuaciones_a_imagen(md_texto):
    """Para la version PDF: sustituye cada bloque $$...$$ por una imagen de la ecuacion (mathtext, STIX).
    El Word conserva las ecuaciones editables (OMML). La imagen se inserta a su tamano natural (10 pt),
    limitada al ancho de columna."""
    import re
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from PIL import Image
    plt.rcParams["mathtext.fontset"] = "stix"
    carpeta = os.path.join(AQUI, "figuras", "ecuaciones")
    os.makedirs(carpeta, exist_ok=True)
    for f in os.listdir(carpeta):
        if f.startswith("ecuacion_"):
            os.remove(os.path.join(carpeta, f))
    k = [0]

    def rep(m):
        k[0] += 1
        tex = m.group(1).strip().replace("\\qquad", "\\quad\\quad").replace("\\frac", "\\dfrac")
        fig = plt.figure(figsize=(0.01, 0.01))
        fig.text(0, 0, f"${tex}$", fontsize=10)
        base = os.path.join(carpeta, f"ecuacion_{k[0]}")
        fig.savefig(base + ".png", dpi=600, bbox_inches="tight", pad_inches=0.03)
        fig.savefig(base + ".svg", bbox_inches="tight", pad_inches=0.03)
        plt.close(fig)
        w = Image.open(base + ".png").size[0] / 600 * 2.54
        return f"![](figuras/ecuaciones/ecuacion_{k[0]}.png){{width={min(w, MQ.ANCHO_COL - 0.3):.2f}cm}}"
    return re.sub(r"\$\$(.+?)\$\$", rep, md_texto, flags=re.S)


def pandoc(md, docx):
    subprocess.run(["pandoc", md, "-o", docx, "--resource-path", AQUI, "-f", "markdown+tex_math_dollars"],
                   check=True, cwd=AQUI)


def main(optimizar=False, solo_word=False):
    md = construir_md()
    tmp_dir = os.path.join(AQUI, "manuscrito", "pdf_tmp")
    os.makedirs(tmp_dir, exist_ok=True)
    # Word: ecuaciones editables (OMML)
    docx_crudo = os.path.join(tmp_dir, "crudo_word.docx")
    pandoc(md, docx_crudo)
    # PDF: mismas paginas con las ecuaciones como imagen (LibreOffice dibuja mal el OMML)
    md_pdf = os.path.join(AQUI, "manuscrito", "articulo_para_pdf.md")
    open(md_pdf, "w", encoding="utf-8").write(ecuaciones_a_imagen(open(md, encoding="utf-8").read()))
    docx_crudo_pdf = os.path.join(tmp_dir, "crudo_pdf.docx")
    pandoc(md_pdf, docx_crudo_pdf)
    # Posicion de las figuras y tablas de ancho completo (desplazamiento en parrafos desde su cita)
    if optimizar or not os.path.exists(POSICIONES):
        import optimizar_maquetacion_BIOCRETO as OPT
        OPT.optimizar(docx_crudo_pdf, salida_json=POSICIONES)
    despl = json.load(open(POSICIONES, encoding="utf-8"))
    docx_path = os.path.join(AQUI, "articulo_BIOCRETO.docx")
    MQ.maquetar(docx_crudo, docx_path, despl)
    docx_pdf = os.path.join(tmp_dir, "articulo_BIOCRETO.docx")
    MQ.maquetar(docx_crudo_pdf, docx_pdf, despl)
    if not solo_word:
        subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", AQUI, docx_pdf], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    shutil.rmtree(tmp_dir)
    print("listo:", md, docx_path, docx_path.replace(".docx", ".pdf"))


if __name__ == "__main__":
    import sys
    if "--solo-markdown" in sys.argv:
        construir_md()
    else:
        main(optimizar="--optimizar" in sys.argv, solo_word="--solo-word" in sys.argv)
