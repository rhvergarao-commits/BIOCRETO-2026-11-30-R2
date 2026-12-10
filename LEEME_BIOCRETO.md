# LEEME: modelo CORELAP e IDL de BIOCRETO S.A.C.

## Paquete BIOCRETO 2026 11 30 R2

La versión R2 delimita el estudio como comparación computacional y conserva los cálculos de la revisión R1. La fuente editable es `manuscrito/plantilla_articulo.md`. Los archivos siguientes respaldan las cifras vigentes.

| Resultado | Archivo de respaldo |
|---|---|
| Comparación base y reasignación | `resultados_BIOCRETO.csv`, `resultados/geometria_y_distribuciones.json` |
| Sensibilidad a frentes y referencias de P0 | `resultados/complementarios_punto_transferencia.csv`, `resultados/sensibilidad_referencias_P0.csv` |
| Evacuación hacia el punto de encuentro | `resultados/evacuacion_rutas_base.csv` |
| Sumas del DAP | `resultados/resumen_DAP_antes_despues.json`, `resultados/tabla_resumen_DAP_antes_despues.csv`, `evidencia/DAP_comparacion_BIOCRETO.xlsx` |
| Sobol, rangos y C2e | `a4_sobol.csv`, `a4_aceptabilidad_rango.csv` y `a5_resumen.csv` en `analisis_complementarios/refuerzo/resultados/` |
| Verificación y auditoría | `resultados/verificaciones.json`, `analisis_complementarios/auditoria/salida/comprobaciones.csv` |

1. Instale `requirements.txt` en el entorno de referencia. En R1 se verificaron los cálculos con Python 3.12.14, NumPy 2.5.5, SciPy 1.18.1, Matplotlib 3.11.2, pandas 3.1.1 y networkx 3.7. El DOCX se generó con Pandoc 3.9 y se exportó a PDF con Microsoft Word.
2. Desde la raíz ejecute `python modelo_corelap_BIOCRETO.py`, `python analisis_complementarios_BIOCRETO.py` y `python complementos_articulo/comprobar_revision_BIOCRETO.py`.
3. Para regenerar los análisis de referencia, actualice en `analisis_complementarios/refuerzo/codigo/modelo_base/` el modelo, parámetros y tres CSV del escenario base y sensibilidades. En `codigo/` ejecute `a2_poblacion_referencia.py`, `a3_analisis_poblacion.py`, `a4_sensibilidad_global.py` y `a5_mejor_orden_reconstrucciones.py 4-2-5-3-6-8-1`. La enumeración tarda. `figuras_refuerzo.py` regenera sus figuras.
4. Ejecute `figuras_BIOCRETO.py` y use los generadores de `complementos_articulo/`. Copie las figuras y CSV/JSON regenerados a `figuras/` y `resultados/`. El generador del DAP también produce el DOCX y el XLSX para `evidencia/`. `imagenes_dap.py` toma el PDF del anexo del DAP, con dos páginas por versión. Para generar los PDF se puede usar LibreOffice o, en Windows, generar primero el DOCX con `--solo-word` y exportarlo desde Word.
5. Ejecute `python base_excel_BIOCRETO.py`, `python verificaciones_BIOCRETO.py` y `python construir_articulo_BIOCRETO.py`. El último genera Markdown, DOCX y PDF. `--solo-markdown` y `--solo-word` permiten regenerar versiones concretas. La auditoría independiente se puede ejecutar con `--solo-paquete`.

R1 cuenta con su longitud completa los segmentos peatonales interiores al patio. En el escenario base, L7 pasa a 61.21 mov·u.r. en P0 y 18.02 en C1a. C2a, C2b y C3 conservan L7 = 0. Se agregaron 20 recorridos de evacuación y 16 perturbaciones locales de las referencias de P0. Las fronteras y los puntos de transferencia son parámetros del modelo. Los radios de giro y costos quedan fuera del alcance.

En la población auxiliar se corrigió L7 en 3222 filas positivas. Se registraron siete valores sin verificar en configuraciones no factibles de la familia MUES_BLK. Las huellas de esas configuraciones difirieron al reconstruirlas. Se dejó L7 vacío y se documentaron los casos en `analisis_complementarios/refuerzo/resultados/a2_L7_sin_verificar.csv`.

Los apartados fechados y los informes de fases previas documentan la trayectoria histórica. Use las salidas arriba indicadas para citar las cifras vigentes.

## Contenido

| Archivo | Qué es |
|---|---|
| `articulo_BIOCRETO.docx` | Manuscrito editable completo, maquetado a dos columnas (ecuaciones editables de Word) |
| `articulo_BIOCRETO.pdf` | Versión de lectura de R2. Cuerpo a dos columnas y anexos A–F |
| `articulo_BIOCRETO.md` | Respaldo en texto del manuscrito completo, con tablas, referencias y anexos |
| `base_datos_BIOCRETO.xlsx` | 35 hojas: DAP transcrito con fórmulas, escenarios T-U/T-A y D-U/D-A, matrices M0 y MR, escalas, geometría, intensidades, resultados, restricciones, sensibilidad, registro de CORELAP, verificación manual del IDL, asignación de celdas, sensibilidad complementaria, poblaciones de referencia, Sobol, probabilidades de rango y robustez de secuencias. Archivo nuevo; no modifica el Excel original |
| `modelo_corelap_BIOCRETO.py` | Datos del proceso, CORELAP, rutas, restricciones, IDL y sensibilidad |
| `parametros_BIOCRETO.json` | Todos los parámetros, separados del código y etiquetados por naturaleza |
| `resultados_BIOCRETO.csv` | Indicadores del escenario base por configuración |
| `resultados/` | Registro paso a paso de CORELAP, sensibilidad completa (1260 + 196 filas), resúmenes, verificaciones, geometría, indicadores clave y DAP propuesto |
| `figuras/` | Figuras del artículo en SVG, PDF y PNG de 300 ppp (la correspondencia entre archivos y figuras del artículo está en la Tabla F1 del Anexo F: Figuras 1–4 = `figP1_diagrama_flujo_programa`, `figP2_codigo_corelap`, `fig_layout_P0_C2b_pagina` y `fig_indicadores_clave`); DOP (`fig04_DOP`) y boceto de la distribución actual (`boceto_distribucion_actual_P0`), usados en `evidencia/` y fuera del manuscrito; ecuaciones en SVG y PNG; Figura A2 (`E1_SLP_original_plan.png`, copia sin recompresión del diagrama SLP del plan) |
| `figuras_BIOCRETO.py`, `base_excel_BIOCRETO.py`, `verificaciones_BIOCRETO.py`, `construir_articulo_BIOCRETO.py` | Scripts de salida |
| `maquetacion_BIOCRETO.py`, `optimizar_maquetacion_BIOCRETO.py` | Maquetación a dos columnas del Word y del PDF; ubicación de las figuras y tablas de ancho completo |
| `evidencia/` | DAP, DOP y boceto de la distribución actual en formato de presentación (Word y PDF); mismos datos que el manuscrito y la base, sin cambios de contenido. Incluye el DAP actual y el propuesto actividad por actividad (`Anexo_DAP_actual_y_propuesto_BIOCRETO`) y su libro Excel con fórmulas (`DAP_comparacion_BIOCRETO.xlsx`) |
| `complementos_articulo/` | Programas que generan las figuras de la programación (Figuras 1 y 2), el layout de P0 y C2b (Figura 3 y Figura B1), los indicadores clave (Tabla 3 y Figura 4) y el DAP propuesto (Tabla 4 y Anexo D; `imagenes_dap.py` produce la Figura 5 y las Figuras D1–D4, el DAP actual y el propuesto en formato de presentación) |
| `comprobacion_independiente_BIOCRETO.py` | Recalcula los índices de los 1260 escenarios y las distancias vehiculares sin usar el código del modelo, y los compara con los resultados exportados |
| `evidencia_BIOCRETO.py` | Genera la carpeta `evidencia/` |
| `manuscrito/plantilla_articulo.md` | Texto fuente del artículo antes de insertar los anexos generados |
| `manuscrito/posiciones_bandas.json` | Desplazamiento (en párrafos, desde su primera cita) de cada figura o tabla de ancho completo |
| `manuscrito/articulo_para_pdf.md` | Mismo manuscrito con las ecuaciones como imagen, fuente del PDF |

## Versiones usadas

Python 3.13.18; NumPy 2.5.3; SciPy 1.18.1; Matplotlib 3.11.2; pandas 3.0.5; openpyxl 3.1.5; python-docx 1.2.0; Pillow 12.3.0; PyMuPDF 2.2; pandoc 3.1.3; LibreOffice 24.2.7 (con libreoffice-math e hyphen-es 24.2). El modelo es determinista.

## Decisiones adoptadas

- **Título** en español, con resumen y palabras clave en español e inglés.
- **DAP**: 40 registros de un pedido (24 O, 11 T, 4 I, 1 A, 0 D); distancias no registradas (29 y 38) tratadas como desconocidas, no como cero.
- **Tiempo y distancia** como ejes independientes: T-U/T-A (8253/5373 s) y D-U/D-A (477/261 m). El resultado principal es espacial; los tiempos entran como intensidades alternativas (TM-TU, TM-TA) en la sensibilidad.
- **Ciclo externo** separado en los subtotales. El registro 29 permite inferir la salida interna del mixer para conteos y rutas, sin duración o distancia propia.
- **Ocho áreas** sin agregar ninguna; las instalaciones auxiliares (silos, agua, aditivos, mantenimiento, lavadero, etc.) son componentes de esas áreas (Tabla A2).
- **Matriz M0** del plan aprobado como matriz base; **MR** (3 cambios justificados) solo como sensibilidad.
- **Escalas separadas**: CR de CORELAP (6–1) para el TCR; PR exp5/lin4 para colocar; R del IDL adaptada de Pérez Gosende (A 10, E 5, I 3 interpolado, O 2, U 0, X −10); adyacencia = al menos una arista compartida, igual para todas las configuraciones.
- **Geometría**: contorno normalizado (ancho 100 u.r.), retícula de 2.5 u.r. (1302 celdas), participaciones supuestas G-base, G-patio y G-acopio. Nada se convierte a metros.
- **Variantes**: C1 clásica (área 7 como bloque), C2 (área 7 residual con acceso reservado) y C3 (núcleo 1-2-3 fijo), cada una con desempate por número o por superficie. C3a y C3b coinciden y se informan como C3.
- **IDL**: se informa el cálculo original y una normalización propia (Ifs\*, IDL\*) porque con penalizaciones negativas el original sale de [0, 1] (C2b: 1.190). α base = 0.5, con 0.25 y 0.75 en sensibilidad.
- **Criterio de selección** fijado antes de comparar: factibilidad, menos X, más A, mayor IDL\*, menor carga–distancia vehicular, menor recorrido peatonal en el área 7.

## Resultados principales (escenario base)

| | P0 | C1a | C2a | C2b | C3 |
|---|--:|--:|--:|--:|--:|
| IDL\* | 0.260 | 0.666 | 0.795 | 0.928 | 0.524 |
| A satisfechas / X presentes | 1 / 2 | 3 / 2 | 3 / 2 | 3 / 0 | 2 / 1 |
| Cambio de carga–distancia vehicular D-U | — | −64.6 % | −41.2 % | −56.7 % | +11.6 % |
| Recorrido peatonal en el área 7 (mov·u.r.) | 61.21 | 18.02 | 0 | 0 | 0 |

C1b no es factible. C2 y C3 superan a P0 en IDL\* en los 180 escenarios de evaluación y en las 28 reconstrucciones; la ausencia de X de C2b solo se reproduce en 2 de 28.

## Alcance de los resultados

- Los resultados corresponden a un experimento computacional sobre una representación relativa. Las verificaciones V1–V11 comprueban el programa y la coherencia de las cifras exportadas.
- Las intensidades del IDL son sintéticas (un pedido) y la matriz relacional es una hipótesis de modelado: el IDL está condicionado a esos escenarios.
- Los indicadores de rutas, cruces y evacuación son geométricos; no son tasas de accidente ni cumplimiento normativo.
- No se convierte ninguna distancia del modelo a metros ni se estiman costos, ahorros ni productividad.

## Archivos originales y recursos

Los originales del caso (plan aprobado, `DOP.docx`, `Formato_DAP_y_DOP (1).xlsx` y `EDIF-SSOMA-MP-001-MAPA DE RIESGO.pdf`) no se modificaron. Se usaron por la información transcrita en el encargo; la única extracción técnica fue la copia sin recompresión de la imagen PNG del diagrama SLP incluida en el plan (`figuras/E1_SLP_original_plan.png`, 3973 × 2442 px). La imagen JPEG del mapa incluida en el plan no se incorporó al artículo.

## Revisión visual

Se renderizaron y revisaron página a página el PDF a dos columnas y la conversión del Word con LibreOffice. LibreOffice dibuja las ecuaciones editables del Word (formato OMML, generadas por pandoc) sin algunos espacios, por eso el PDF usa una versión con las ecuaciones como imagen (`figuras/ecuaciones/`). No se pudo abrir el Word en Microsoft Word: conviene comprobar allí las ecuaciones de la sección 2.4 y del Anexo A y el corte de páginas, que puede variar ligeramente respecto del PDF porque Word y LibreOffice no componen el texto igual.

## Revisión editorial (17/11/2026)

Sin cambios de contenido técnico, cifras, ecuaciones ni conclusiones (comparación automática de todas las cifras del Markdown, del Word y del PDF con la versión anterior; verificaciones V1–V11 reejecutadas con el mismo resultado). Cambios:

- Citas: tres llamadas a Pérez Gosende que remitían por error a [9] (Lee y Moore) ahora remiten a [13].
- Maquetación: texto justificado, encabezado con título abreviado, numeración de páginas, rótulos «Tabla N.» y «Figura N.» en negrita, notas de tabla en cuerpo menor, espacio tras cada tabla.
- Tablas: ninguna tabla corta se parte entre páginas; las largas repiten la fila de encabezado y no parten filas; cifras del tipo «0.138 / 0.326» ya no se cortan; la tabla del Anexo F lleva rótulo (Tabla F1).
- Figuras: Figura 7 con «α» y rótulos «(a)/(b)» como las demás; Figura 6 con raya en «carga–distancia»; Figura 9 con leyendas que ya no tapan las curvas ni etiquetas superpuestas; Figura 10 con marcador visible en la leyenda y rótulo de C2e junto a su símbolo.
- Evidencia (DAP, DOP y boceto): pie con identificación del estudio y «Página N de M»; contenido idéntico.
- Propiedades del Word (título, autores, idioma es-PE).

## Bibliografía: estado de verificación

Las 14 referencias se contrastaron con fuentes externas en la revisión del 17/11/2026:

- Por registro Crossref o página editorial (autores, título, revista, año, volumen, número, páginas y DOI): Drira et al. (2007), Meller y Gau (1996), Kusiak y Heragu (1987), Sargent (2013), Hunter (2007) y Virtanen et al. (2020; se añadió el número 3 del volumen 17).
- Harris et al. (2020): contrastada con la página oficial de citación de SciPy/NumPy (Nature 585, 357–362; DOI 10.1038/s41586-020-2649-2); la ficha de PubMed no cargó.
- Lee y Moore (1967): contrastada con la lista de referencias del informe de McGinnis (1982), que la cita como Journal of Industrial Engineering, vol. 18, pp. 195–200; el artículo original no se consultó.
- Pérez Gosende (2016), Saisud y Kongkaew (2026), İnce y Taşdemir (2024) y McGinnis (1982): verificadas en fuentes editoriales o primarias en la primera entrega (escala R = 10, 5, 2, 0, −10; Xij binaria por frontera común; IDL entre 0 y 1; α > 0.5 en manufactura; vol. 295, art. 128766 y reducción de 39.68 %; 19(3), 6478–6509 y 2688 m²).
- Stephens (2019, 6.ª ed., ISBN 978-1-55753-859-8): corroborada en catálogos de librería, no en la ficha del editor.
- Muther (1961): se usa solo para la atribución histórica del método y no se consultó directamente; la edición vigente listada por el editor es la 4.ª (Muther y Hales, ISBN 978-0-933684-06-5).

Se omitieron del manuscrito las referencias del plan que no sostienen ninguna afirmación del artículo (Kosmatka y Wilson, Jacobs y Chase, Heragu, Freivalds y Niebel, Montalvo Delgado, Heizer et al. y Konz).

## Revisión completa del 17/11/2026

Se reejecutó todo desde cero (resultados idénticos byte a byte), se compararon los 40 registros del DAP, la matriz M0, el contorno y los puntos de referencia con el encargo y con el Excel original, se recalcularon a mano los índices y porcentajes de la Tabla 10 y se cotejaron las afirmaciones del texto con los archivos de resultados. Correcciones aplicadas:

1. Tabla 10: dos redondeos de P0 (LDveh D-A 325.82 → 325.81; LDped 365.14 → 365.13). Los porcentajes no cambian.
2. Sección 3.4: en C2b la administración y el punto de encuentro limitan con el almacén, los acopios y el laboratorio, no con la zona de carga.
3. Sección 3.5: «cinco alternativas factibles» → las cuatro alternativas distintas (C1a, C2a, C2b y C3); se detalla la variación de P0 y C2b con α; las columnas de la Tabla 11 pasan a R1–R6 para no confundirlas con las variantes C1–C3.
4. Discusión: la ganancia de C2b en Ifs\* se debe a que administración y punto de encuentro quedan contiguos y sin frontera con el patio (el almacén y el laboratorio sí limitan con él); C3 gana «sobre todo», no «casi exclusivamente», en Ifs\*.
5. Referencia 13: se añadió el número (17(3)).
6. Excel y Anexo D: se restituyeron las tildes en los textos.

Ningún resultado numérico del modelo cambió.

## Segunda revisión (17/11/2026): rigor del análisis cuantitativo

- **Recalculo independiente.** `comprobacion_independiente_BIOCRETO.py` reconstruye las fronteras desde las celdas y recalcula Ifo, Ifs, Ifs\*, IDL e IDL\* en los 1260 escenarios de evaluación, y las distancias vehiculares con otro algoritmo de rutas (SciPy). Diferencia máxima con los resultados exportados: 5 × 10⁻⁷ (redondeo de los CSV).
- **Coherencia entre documentos.** Todas las tablas, figuras, secciones, anexos, hojas del Excel y archivos citados en el manuscrito y en este LEEME existen; las cifras del manuscrito coinciden con los CSV y con el Excel.
- **Precisiones añadidas al manuscrito** (ningún resultado cambia): (1) Ifs\* conserva el orden de Ifs solo si ΣR > 0, condición que se cumple en las seis combinaciones de matriz y escala (ΣR de 14 a 48); (2) los dos decimales de las distancias sirven para reproducir el cálculo y no expresan exactitud, porque la resolución es el lado de celda (2.5 u.r.); (3) nueva limitación: P0 y las alternativas se generan con procedimientos distintos y difieren en el número de pares de áreas en contacto (12 en P0 frente a 13–17), lo que puede favorecer a las alternativas con la regla de adyacencia binaria.
- **Documentos de evidencia.** Se generó la carpeta `evidencia/` con el DAP, el DOP y el boceto de la distribución actual en formato presentable. No se modificó ningún dato.


## Versión integrada (17/11/2026): auditoría, respaldo científico y refuerzo cuantitativo

Esta versión cierra la integración de tres revisiones independientes. Sus informes y su código están en `analisis_complementarios/` (`auditoria/`, `informe_respaldo_cientifico.md`, `refuerzo/`). El modelo `modelo_corelap_BIOCRETO.py` no cambió y el escenario base es idéntico: todas las cifras de las Tablas 1–11 se conservan.

Cambios en el manuscrito:

- **Formulación (2.8.1):** el problema escrito como partición de un grafo con capacidades y conexión; espacio de búsqueda ≈ 10^1007 asignaciones (comprobado con los tamaños de área: 1302!/∏n_a!).
- **Atribuciones:** Ifs\* se identifica como la eficiencia de adyacencia de Goetschalckx (ya no «adaptación propia»); su uso dentro del IDL sí es propio. CORELAP se cita según McGinnis y se declaran las adaptaciones (contorno, primera área en el centroide, desempates, área 7 residual, anclajes). Dijkstra citado. La escala de colocación base 5 se justifica y se compara con la escala en potencias de 4 (64/16/4/1/0/−1024): da distribuciones idénticas celda a celda.
- **Sensibilidad a las definiciones (Tabla 12, `analisis_complementarios_BIOCRETO.py`):** punto de transferencia de frente (C2b reduce LDveh 34.2 % en D-U y 10.7 % en D-A; C2a pasa a aumentarla), adyacencia con contacto en esquina (C2b pasa a X = 1, IDL\* 0.896), escala R semántica, actividad 8 y penalización peatonal. Coincide con la auditoría en las 130 filas comparadas.
- **Sensibilidad global (Tablas 13–14, Figura 8)** y **poblaciones de referencia (sección 3.6, Tablas 15–16, Figuras 9–10)** del refuerzo cuantitativo.
- **Correcciones de afirmaciones:** reducción vehicular «entre 11 % y 57 %» según la definición de distancia; «ninguna relación X con frontera compartida (una al contar el contacto en esquina)»; robustez peatonal 26/28 para C2; 180/180 presentado como estabilidad de la evaluación; orden IDL\* frente a IDL original coincide en 140/180 (verificado aquí); división por 100 explicada; datos de Pérez Gosende precisados; umbral 0.6 con cautela.
- **Referencias:** de 14 a 27, renumeradas por primera aparición (V10 cumple). Nuevas: Pérez-Gosende et al. 2021, Hosseini-Nasab et al. 2018, Sahni y Gonzalez 1976, Anjos y Vieira 2017, Goetschalckx (s. f.), Foulds 1983, Dijkstra 1959, Saltelli et al. 2010, Sobol' 2001, Lahdelma y Salminen 2001, Kendall y Babington Smith 1939, Cliff 1993, Armour y Buffa 1963.
- **Verificaciones:** nueva V11 (cifras de los análisis complementarios y del refuerzo presentes en el texto); la revisión visual pasa a V12.

Pendiente de los autores:

- Stephens (2019): comprobar en el libro la página que sostiene la convención de símbolos del DOP y qué ISBN corresponde a la edición consultada (978-1-55753-859-8 o 9781612495729).
- Los DOI de Saltelli, Sobol', Lahdelma, Cliff y Kendall se transcribieron de fichas bibliográficas en línea, sin consulta a Crossref desde este entorno; los de las demás referencias nuevas sí se verificaron en Crossref.
- La afirmación de la auditoría de que la amplitud de Ifs con M0 es 213.6 puntos no se reproduce: con S_max = 54, S_min = −20 y ΣR = 34 la amplitud es 74/34 = 217.6 puntos, valor usado en el texto.
- Reproducir el refuerzo requiere además `networkx` (añadido a requirements.txt).

## Cambio de objetivos (26/11/2026)

Ningún resultado del modelo cambió (verificaciones V1–V11 reejecutadas: todas cumplen; las cifras de las tablas de resultados son idénticas a la versión anterior). Copia previa: `revision_BIOCRETO/cambio_objetivos/salida_BIOCRETO_antes_de_cambio_objetivos.zip`.

- **Objetivos:** el objetivo general se formula como pregunta de investigación y hay tres objetivos específicos: (1) formalizar las ocho áreas, la matriz relacional y la geometría relativa; (2) implementar CORELAP con variantes y restricciones explícitas; (3) comparar las alternativas con el IDL, las relaciones A y X, la carga–distancia y las rutas, con evaluación de sensibilidad.
- **Estructura:** la sección 2.3 («Registro del proceso») reúne lo que usa el modelo: ciclo externo excluido, escenarios T-U/T-A y D-U/D-A y el DOP como referencia cualitativa. Resultados en 3.1–3.5; Tablas 1–15; Figuras 1–8; Anexos A–D; Figura C1 (diagrama SLP del plan). La matriz M0 se presenta como la matriz del plan aprobado, tratada como hipótesis de modelado.
- **Verificaciones:** V1 comprueba las intensidades de la Tabla 6 desde el DAP; V3 se expresa con las intensidades.
- **Excel** con el nombre `base_datos_BIOCRETO.xlsx`.

## Redacción y maquetación a dos columnas (26/11/2026)

Pedido de Richard. Copia previa: `revision_BIOCRETO/maquetacion_dos_columnas/salida_BIOCRETO_antes_de_dos_columnas.zip`. Se partió de la versión del cambio de objetivos y se respetaron sus cambios.

- **Redacción:** corrección de estilo de todo el texto, sin cambiar contenido, cifras ni resultados. Se redujeron los dos puntos usados como recurso enfático (74 → 23), las cadenas de punto y coma (97 → 22) y la longitud media de las oraciones (34 → 24 palabras); se quitaron las negritas de énfasis dentro de los párrafos, las enumeraciones forzadas en prosa, los anuncios del tipo «los pasos son los siguientes» y los conectores repetidos. Una comparación automática párrafo por párrafo confirma que las cifras, las citas, las referencias cruzadas, las tablas y las ecuaciones son las mismas. Las verificaciones V1–V11 se reejecutaron y todas cumplen.
- **Maquetación:** formato de revista en A4, Times New Roman 10 pt, cuerpo a dos columnas (8.4 cm, separación 0.6 cm) con separación silábica en español. Título, autores, resumen y palabras clave a una columna; anexos a una columna en página nueva. Las tablas usan solo filetes horizontales y no se parten entre páginas; las leyendas tampoco.
- **Figuras y tablas:** las que caben en una columna (Figura 2 y las tablas estrechas) van en la columna, junto al párrafo que las cita. Las demás ocupan el ancho de la página en una franja entre los dos bloques de texto, lo más cerca posible de su primera cita. Su posición se eligió midiendo, sobre el PDF, el espacio en blanco que deja cada alternativa (`optimizar_maquetacion_BIOCRETO.py`); el resultado está en `manuscrito/posiciones_bandas.json`. Qué figura o tabla va a una columna o a todo el ancho, y con qué tamaño, se fija en `maquetacion_BIOCRETO.py` (diccionarios `FIGURAS` y `TABLAS_COLUMNA`).
- **Extensión:** de 29 páginas a una columna a 18 páginas a dos columnas.

## Revisión del paquete (26/11/2026)

Copia previa: `revision_BIOCRETO/limpieza_paquete/salida_BIOCRETO_antes_de_limpieza.zip`. Ningún resultado del modelo cambió (resultados idénticos byte a byte salvo `resumen_resultados.json`, que ya no incluye cálculos que el artículo no usa; verificaciones V1–V11: todas cumplen).

- **Trabajo posterior (sección 6):** queda en el registro de varios pedidos, el levantamiento de dimensiones de la planta y el trazado de rutas con dimensiones reales.
- **Archivos auxiliares:** contienen solo lo que usa el artículo. El Excel tiene una hoja `DAP` con los 40 registros, sus fórmulas y su uso en el modelo (33 hojas en total); el DAP exportado es `resultados/dap_registros.csv`; la figura del DOP es `figuras/fig04_DOP`; el DAP de `evidencia/` agrupa los registros por etapa del proceso. Se ajustaron en el mismo sentido `parametros_BIOCRETO.json` y los informes de `analisis_complementarios/` (la auditoría pasa a 241 comprobaciones).
- Word y PDF regenerados con la misma maquetación a dos columnas.

## Versión de 7 hojas (30/11/2026)

Pedido del asesor: artículo de máximo 7 hojas a dos columnas, con los indicadores más importantes, la programación, el layout generado por el código y la comparación del DAP antes y después. Copia previa: `revision_BIOCRETO/reduccion_7_hojas/salida_BIOCRETO_antes_de_7_hojas.zip`. Ningún resultado del modelo cambió (verificaciones V1–V11: todas cumplen; las figuras nuevas y la comparación del DAP se regeneraron con `complementos_articulo/` y coinciden con las del artículo).

- **Cuerpo (páginas 1–7):** Resumen, 1 Introducción (objetivo general y tres objetivos específicos), 2 Metodología (2.1 Diseño y datos; 2.2 Áreas, matriz relacional y geometría; 2.3 Programación de CORELAP en Python; 2.4 Flujo de materiales, IDL e indicadores; 2.5 Comparación del DAP y robustez), 3 Resultados (3.1 Alternativas generadas; 3.2 Layout generado por el programa; 3.3 Indicadores clave; 3.4 Comparación del DAP antes y después; 3.5 Robustez de la propuesta), 4 Discusión, 5 Conclusiones y 21 referencias.
- **Figuras del cuerpo:** Figura 1, diagrama de flujo del programa; Figura 2, extracto de la función `corelap()` con sus números de línea; Figura 3, plantas de P0 y C2b dibujadas por el programa, a todo el ancho; Figura 4, indicadores clave (flujo de materiales, IDL\* y circulación de personas), a todo el ancho. Figura 5, DAP actual y propuesto en pequeño, a todo el ancho (ampliados en las Figuras D1–D4).
- **Tablas del cuerpo:** Tabla 1, matriz relacional M0 con TCR y participaciones; Tabla 2, intensidades por pedido; Tabla 3, indicadores clave de P0 y C2b (flujo de materiales, relaciones e IDL, circulación y evacuación, factibilidad y robustez); Tabla 4, resumen del DAP actual y propuesto.
- **Anexos (no cuentan en las 7 hojas):** A, datos, supuestos y formulación; B, construcción y comparación de todas las alternativas; C, sensibilidad y poblaciones de referencia; D, DAP actual y propuesto en formato de presentación (Figuras D1–D4) y actividad por actividad (Tablas D1 y D2); E, verificaciones; F, archivos y reproducibilidad.
- **Verificaciones:** V1 comprueba ahora las intensidades de la Tabla 2 desde el DAP.
- **DAP propuesto:** es una estimación con las rutas del modelo, no una medición: cada recorrido entre áreas se multiplica por la razón entre la ruta en C2b y en P0, y el tiempo de ese transporte se ajusta con la misma razón. Las 40 actividades se conservan.
- **Maquetación:** la posición de las Figuras 3, 4 y 5 está fijada en `manuscrito/posiciones_bandas.json`; las figuras y tablas que van a una columna o a todo el ancho se definen en `maquetacion_BIOCRETO.py`. En Word el corte de páginas puede variar ligeramente; la página 7 deja margen para ello.
