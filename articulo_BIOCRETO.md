---
title: "Optimization of the Facility Layout Problem (FLP) via Constructive Algorithms in Python: A Case Study at BIOCRETO S.A.C."
author:
  - Richard Hernan Vergara Olaya
  - Anjeli Ariana Herquinio Yaranga
  - Rodolfo Antonio Chávez Castillo
lang: es
---

Ingeniería Industrial, Universidad Continental.

# Resumen

Este estudio de caso compara alternativas de redistribución para ocho áreas de la planta de concreto premezclado de BIOCRETO S.A.C. Se usaron el registro de un pedido (40 registros del proceso), un mapa sin cotas y una matriz de proximidad. Se reconstruyó el estado de partida (P0) en unidades relativas y se evaluaron seis variantes de CORELAP mediante restricciones de conectividad, rutas modeladas y un índice de desempeño de la distribución con componente relacional normalizada (IDL\*). La alternativa seleccionada, C2b, elevó el IDL\* de 0.260 a 0.928 en el escenario base y superó a P0 en los conjuntos de sensibilidad evaluados. Su carga–distancia vehicular bajó en 21 de 28 reconstrucciones con transferencias de frente y el escenario D-U. La ausencia de contactos indeseables se reprodujo en 2 de 28. En el escenario base, la suma de las distancias internas disponibles y proyectadas en el diagrama de actividades pasó de 444.0 a 226.8 m (−48.9 %) bajo la lectura unitaria del cargador. La comparación cuantifica el desempeño de las alternativas bajo los supuestos del modelo.

**Palabras clave:** distribución de planta, CORELAP, análisis de sensibilidad, concreto premezclado.

# Abstract

This case study compares relayout alternatives for eight areas of the BIOCRETO S.A.C. ready-mix concrete plant. A single order with 40 process records, an unscaled site map and a closeness matrix were used to reconstruct the baseline (P0) in relative units. Six CORELAP variants were evaluated using connectivity constraints, modeled routes and a layout performance index with a normalized closeness component (IDL\*). The selected variant, C2b, increased IDL\* from 0.260 to 0.928 in the base scenario and exceeded P0 throughout the sensitivity sets evaluated. With closest-front transfer points and the D-U scenario, vehicle load–distance decreased in 21 of 28 reconstructions. The absence of undesirable contacts held in 2 of 28. In the base scenario, the sum of available and projected within-plant process distances decreased from 444.0 to 226.8 m (−48.9%) when recorded loader distances were treated as per repetition. The comparison quantifies the performance of the alternatives under the model assumptions.

**Keywords:** facility relayout, CORELAP, sensitivity analysis, ready-mix concrete.

# 1. Introducción

El problema de distribución de instalaciones (*facility layout problem*, FLP) consiste en ubicar áreas dentro de un espacio de modo que se satisfagan requisitos de flujo, proximidad y restricciones físicas. Es un problema combinatorio difícil que suele abordarse con procedimientos heurísticos [1, 2]. En instalaciones existentes, la pregunta pasa a ser qué reubicaciones conviene estudiar y qué elementos deben tratarse como fijos.

Systematic Layout Planning (SLP) organiza ese análisis a partir del flujo del proceso, las relaciones de proximidad codificadas A, E, I, O, U y X, los requerimientos de espacio y las restricciones prácticas [3]. CORELAP (*Computerized Relationship Layout Planning*) convierte esa matriz de relaciones en una distribución. Ordena los departamentos por su índice total de cercanía (TCR) y los coloca sucesivamente junto a los ya ubicados según un puntaje de colocación [4, 5]. Como heurística constructiva, genera configuraciones que después se comprueban contra las restricciones del caso. CORELAP sigue vigente en estudios aplicados que lo combinan con otros métodos, como reglas de asociación y AHP difuso en una planta de contrachapado [6] o AHP y PROMETHEE en una de mobiliario [7].

Para evaluar distribuciones, Pérez Gosende propuso el IDL, que combina un índice de flujo entre áreas adyacentes con un índice de relaciones de cercanía, ponderados por un parámetro α [8].

La planta estudiada produce concreto premezclado por pedidos. Su núcleo comprende el acopio de agregados, la alimentación de tolvas con cargador frontal, la dosificación y la carga en la cuba del mixer. En la misma superficie conviven el patio de maniobra, las oficinas, el laboratorio y un punto de encuentro, por lo que la distribución debe juzgarse por la distancia que recorren los materiales y por si las personas atraviesan el patio. No existían planos acotados ni historiales de producción. El aporte aplicado es un procedimiento para comparar una redistribución amplia con otra que conserva el núcleo productivo cuando faltan cotas e históricos. El análisis identifica qué resultados se mantienen al cambiar la representación de la planta y cuáles dependen de los supuestos geométricos.

El objetivo general, formulado como pregunta de investigación, fue: ¿qué alternativas de distribución de las ocho áreas de BIOCRETO S.A.C., generadas con CORELAP en Python a partir del SLP, mejoran el IDL condicionado y los indicadores geométricos de flujo y circulación respecto del estado de partida reconstruido, y con qué estabilidad frente a los supuestos del modelo? Los objetivos específicos fueron: (1) formalizar las ocho áreas, su matriz relacional y su representación geométrica relativa; (2) implementar CORELAP con variantes documentadas y restricciones explícitas, y (3) comparar las alternativas con el IDL, indicadores de relaciones A y X, carga–distancia y rutas modeladas, incluida una evaluación de sensibilidad.

# 2. Metodología

## 2.1 Diseño y datos

Se realizó un estudio de caso exploratorio de ingeniería con tres componentes: el registro del proceso de un pedido observado, la revisión documental del mapa de riesgos y un experimento computacional de alternativas de distribución. La unidad de análisis es la distribución de la planta. No se implantó ninguna mejora y no se aplicaron pruebas de significancia. La evaluación se limitó a los escenarios computacionales. La verificación del programa [9] comprendió la reproducción de los indicadores y la comprobación de las restricciones del modelo.

Las fuentes fueron el diagrama de actividades del proceso (DAP) de un pedido, con 40 registros y sus cantidades, distancias y tiempos, el diagrama de operaciones (DOP) como referencia cualitativa [10], el mapa de riesgos vectorial sin cotas y la matriz relacional del plan (Anexo A). Los registros 29–38 se tratan como bloque externo para los subtotales del DAP. El registro 29 permite inferir un movimiento interno de salida del mixer hasta el acceso, sin distancia ni tiempo propios documentados. Los registros 8–10 tienen cantidad siete. En T-U y D-U se interpreta como unitario el tiempo o la distancia aplicable, mientras T-A y D-A usan el valor consignado. Los tiempos se interpretan como sumas de duraciones por actividad.

## 2.2 Áreas, matriz relacional y geometría

Se conservaron las ocho áreas aprobadas, con las instalaciones auxiliares del mapa como componentes (Anexo A, Tabla A2). La matriz relacional M0 (Tabla 1) se transcribió del plan aprobado y se trató como hipótesis de modelado. Tiene 28 pares (A = 3, E = 2, I = 2, O = 4, U = 15, X = 2). Una matriz alternativa (MR), que cambia los pares 1–7, 3–7 y 5–7, se usó solo como sensibilidad.

Table: Tabla 1. Matriz relacional de partida M0, TCR con la escala de CORELAP (A = 6, E = 5, I = 4, O = 3, U = 2, X = 1) y participación supuesta de cada área en la superficie (G, %).

| Área | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | TCR | G |
|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|--:|--:|
| 1 Agregados | — | A | U | U | U | U | I | U | 20 | 20 |
| 2 Tolvas, dosificación | A | — | A | U | U | U | E | U | 25 | 7 |
| 3 Mezclado, mixers | U | A | — | E | O | O | I | U | 25 | 8 |
| 4 Laboratorio | U | U | E | — | O | U | U | U | 18 | 5 |
| 5 Administración | U | U | O | O | — | O | X | A | 20 | 9 |
| 6 Almacén | U | U | O | U | O | — | U | U | 16 | 7 |
| 7 Patio, tránsito | I | E | I | U | X | U | — | X | 19 | 38 |
| 8 Punto de encuentro | U | U | U | U | A | U | X | — | 17 | 6 |

El contorno se tomó del trazado vectorial del mapa y se normalizó a 100 × 151.98 unidades relativas (u.r.), sin conversión a metros, porque la escala del plano no está calibrada. Se discretizó en una retícula de 1302 celdas de 2.5 u.r. Cada área recibió una participación supuesta (Tabla 1), convertida en número de celdas y sometida a sensibilidad con otros dos juegos. El estado de partida (P0) se reconstruyó mediante una asignación capacitada de las celdas a puntos de referencia estimados sobre el mapa (Anexo A, Figura A1). Las fronteras de P0 son inferidas. Se ensayó además la sensibilidad del índice al desplazar por separado las referencias de las áreas 1, 2, 5 y 8 (Anexo C.7).

## 2.3 Programación de CORELAP en Python

El modelo se programó en Python 3.13 con NumPy, SciPy y Matplotlib [11–13]. Sus parámetros se leen de un archivo separado del código y los resultados se guardan en CSV y JSON (Figura 1). La clase Reticula convierte el contorno en 1302 celdas, reconstruir_partida() genera P0 y corelap() construye cada variante. Dentro de corelap(), un bucle repite cuatro pasos hasta ubicar todas las áreas (Figura 2). Primero elige la siguiente área por su TCR y por su relación más fuerte con las ya colocadas, recorridas por orden de entrada [5]. Después ensaya como semilla cada celda libre contigua y hace crecer la huella del área. Luego descarta las colocaciones que dividen el espacio libre o que, en C2 y C3, incumplen H5 o H6. Por último, fija la de mayor puntaje de colocación (PR). Con cada distribución, rutas() calcula los recorridos con el algoritmo de Dijkstra [14], restricciones() comprueba H1–H9, y evaluar() y metricas_espaciales() obtienen el IDL\*, las relaciones A y X y la carga–distancia. Las mismas funciones dibujan las plantas de la Figura 3.

![Figura 1. Diagrama de flujo del programa en Python. En color, las funciones de modelo_corelap_BIOCRETO.py. Los pasos 1 a 4 se repiten para cada área y corresponden a los comentarios (1) a (4) del extracto de la Figura 2.](figuras/figP1_diagrama_flujo_programa.png){width=8.4cm}

![Figura 2. Extracto comentado del bucle de construcción de la función corelap(). A la izquierda, el número de línea en modelo_corelap_BIOCRETO.py. Los saltos de numeración y la línea «...» señalan líneas omitidas (registro de pasos, cálculo de semillas y comprobación de H5 y H6). Solo se modificaron la sangría, los saltos de línea y los comentarios.](figuras/figP2_codigo_corelap.png){width=8.4cm}

El código de cercanía, los pesos y la regla de adyacencia se definieron por separado (Anexo A, Tabla A3). El TCR usa la escala de CORELAP (A = 6 a X = 1) [4, 5]. El PR suma los pesos de las áreas colocadas que quedan adyacentes, con una escala de base 5 (A = 125, E = 25, I = 5, O = 1, U = 0, X = −125). La escala de potencias de 4 descrita para CORELAP [5, 15] produjo, celda a celda, las mismas distribuciones. Dos áreas son adyacentes (Xij = 1) si comparten al menos una arista de celda.

Se ejecutaron tres familias de variantes, cada una con dos desempates del primer paso: menor número de área (*a*) o mayor superficie (*b*) [15]. En C1 (CORELAP clásico), el patio (área 7) es un departamento más. En C2, el patio es una macroárea residual: se reserva la celda de acceso, se exige que 2 y 3 sean contiguas y el espacio libre final se asigna al área 7. C3 es igual que C2, pero mantiene las áreas 1, 2 y 3 en su posición de P0. El Anexo A detalla las adaptaciones al programa original.

Una configuración es factible si cumple nueve restricciones (Anexo A, Tabla A4): contorno y asignación completa (H1–H2), áreas conexas (H3), acceso en el área 7 (H4), patio contiguo a acopios y zona de carga (H5), contigüidad 2–3 (H6), rutas vehiculares (H7), evacuación sin cruzar el núcleo productivo (H8) y rutas peatonales (H9). Las rutas vehiculares solo usan las áreas 7 y 3, además del origen y el destino. En las peatonales, cada celda del patio cuesta el doble. Las distancias se miden entre los centroides de las áreas, y un punto de transferencia «de frente» se ensayó como sensibilidad.

## 2.4 Flujo de materiales, IDL e indicadores

Sin una matriz histórica, las intensidades por pedido se construyeron con los movimientos del DAP entre áreas (Tabla 2), y los índices que las usan se denominan IDL condicionado. F-DU agrega movimientos del cargador, mixer, faja y personal. El cargador representa 14 de los 22 movimientos. Ese conteo expresa viajes o transferencias por pedido y no incorpora masas transportadas.

Table: Tabla 2. Intensidades por pedido entre pares de áreas (Tij).

| Par | Origen en el DAP | F-DU (mov.) | F-DA (mov.) | TM-TU (s) | TM-TA (s) |
|---|---|--:|--:|--:|--:|
| 1–2 | 8–10: cargador, ida y retorno | 14 | 2 | 840 | 120 |
| 2–3 | 13: faja | 1 | 1 | 300 | 300 |
| 3–7 | 6 y 39: ingreso y retorno a lavado. 29: salida interna inferida | 3 | 3 | 35 | 35 |
| 2–5 | 19: ayudante a oficina | 1 | 1 | 20 | 20 |
| 3–5 | 21–22: retorno con la guía al operador | 1 | 1 | 20 | 20 |
| 3–4 | 23 y 26: personal de calidad | 2 | 2 | 60 | 60 |

*Nota:* F-DU-S añade un movimiento 1–7 y otro 2–7 de abastecimiento por pedido, solo como sensibilidad. La faja se cuenta como un movimiento por pedido. En TM, la intensidad es el tiempo registrado atribuible a los transportes. Para 3–7 se suman 15 + 20 s de los registros 6 y 39. El registro 29 aporta un movimiento a F, mientras su tiempo de traslado a obra se conserva en el DAP externo.

Las ecuaciones siguen la estructura publicada por Pérez Gosende [8], con sumas sobre los pares i < j de las ocho áreas:

$$I_{fo} = 100\,\frac{\sum_{i<j} T_{ij}X_{ij}}{\sum_{i<j} T_{ij}}$$

$$I_{fs} = 100\,\frac{S}{\sum_{i<j} R_{ij}},\qquad S = \sum_{i<j} R_{ij}X_{ij}$$

$$I_{fs}^{*} = 100\,\frac{S - S_{min}}{S_{max} - S_{min}}$$

$$IDL^{*} = \frac{\alpha\,I_{fo} + (1-\alpha)\,I_{fs}^{*}}{100}$$

R es el peso de cada relación (A = 10, E = 5, I = 3, O = 2, U = 0, X = −10), y S~max~ y S~min~ son la suma de los pesos positivos y la de los negativos. Con penalizaciones, el Ifs original puede salir de [0, 100] (con M0, de −58.8 % a 158.8 %). Por eso se compara con Ifs\*, que ordena igual que Ifs y equivale a la eficiencia de adyacencia de la distribución por bloques [15]. Se fijó α = 0.5 y se ensayaron 0.25 y 0.75. Como Ifs\* comparte M0 con el PR, la mejora del IDL\* es en parte esperable por construcción, y la comparación se apoya también en las rutas.

Los indicadores forman cuatro grupos. El flujo de materiales se mide con Ifo y con la carga–distancia vehicular LDveh = 3·d(acceso, 3) + 14·d(1, 2) en D-U (dos movimientos del cargador en D-A), donde d es la longitud de la ruta modelada. Las relaciones de cercanía, con las A satisfechas, las X presentes e Ifs\*. La circulación de personas, con la carga–distancia peatonal LDped = Σ f·d de los movimientos peatonales de la Tabla 2, el recorrido peatonal dentro del patio (L7), las rutas de evacuación que lo cruzan y la distancia del punto de encuentro al acceso. La robustez, con los análisis de la sección 2.5.

## 2.5 Comparación del DAP y robustez

El DAP propuesto conserva los 40 registros, su secuencia y sus cantidades. Cada distancia documentada que se asoció a un recorrido entre áreas se multiplicó por la razón de longitudes modeladas C2b/P0. Para estimar la duración de los transportes ajustados se aplicó la misma razón, lo que equivale a mantener la velocidad media del tramo. En el registro 8 se interpretó la distancia de 18 m como retorno del cargador y se conservó íntegra la duración de la operación. La salida interna asociada al registro 29 se modeló en las rutas y en F. El DAP conserva el registro 29 como un traslado externo, con distancia ausente y sin desagregar su duración (Anexo D).

Las seis variantes iniciales se ordenaron de forma lexicográfica. Primero se exigió factibilidad, luego se prefirieron menos relaciones X, más relaciones A, mayor IDL\*, menor LDveh (D-U) y menor L7. El análisis de sensibilidad usó 180 combinaciones de evaluación, 28 reconstrucciones y un diseño global por grupos con índices de Sobol [16, 17], aceptabilidad de rango (SMAA) [18] y W de Kendall [19]. Se examinaron también poblaciones de referencia mediante el delta de Cliff [20]. El Anexo C documenta las muestras, las comparaciones y sus supuestos.

# 3. Resultados

## 3.1 Alternativas generadas

En C1 y C2, las variantes a y b empezaron por las áreas 2 y 3, respectivamente, empatadas en TCR. Las dos variantes C3 produjeron la misma distribución. C1b incumplió cuatro restricciones en el escenario base (Anexo B). Se obtuvieron cuatro alternativas distintas y factibles en ese escenario. El orden de selección fue C2b, C3, C2a y C1a. C1a obtuvo la menor carga–distancia vehicular. C3 conservó el núcleo productivo y quedó por delante de C2a debido a su menor número de contactos X. La Tabla 3 muestra cada compensación.

Table: Tabla 3. Comparación de P0 y las alternativas factibles del escenario base.

| Config. | A | X | IDL\* | LDveh | LDped | 8–acceso | Celdas reasignadas |
|---|---|---|---|---|---|---|---|
| P0 | 1 | 2 | 0.260 | 1130.67 | 365.13 | 31.82 | — |
| C1a | 3 | 2 | 0.666 | 400.49 | 151.82 | 75.53 | 1133 |
| C2a | 3 | 2 | 0.795 | 664.80 | 110.36 | 70.96 | 1108 |
| C2b | 3 | 0 | 0.928 | 489.53 | 135.53 | 127.60 | 1154 |
| C3 | 2 | 1 | 0.524 | 1261.27 | 112.86 | 15.61 | 525 |

*Nota.* A y X son recuentos de pares. LDveh (D-U) y LDped se expresan en mov·u.r. La distancia 8–acceso se expresa en u.r. Las celdas reasignadas se cuentan respecto de P0, sobre 1302 (Anexo B).

## 3.2 Distribución generada por el programa

La Figura 3 muestra las plantas que dibuja el propio código. En P0, el patio separa los acopios (1) de las tolvas (2), y el cargador recorre 67.07 u.r. por viaje a través de él. La administración (5) y el punto de encuentro (8) limitan con el patio, de modo que P0 solo satisface la relación A 2–3 y presenta las dos relaciones X. En C2b, CORELAP coloca primero la zona de carga (3), luego las tolvas (2) y después los acopios (1). Así, esas tres áreas quedan contiguas y satisfacen las relaciones A 2–3 y 1–2. La administración y el punto de encuentro quedan contiguos entre sí y sin frontera con el patio, que queda al final como espacio libre conexo hacia el acceso. Respecto de P0, cambian de área 1154 de las 1302 celdas (88.6 %).

![Figura 3. Distribución actual reconstruida (a) y distribución propuesta C2b (b), generadas por el modelo en Python con el mismo contorno, origen, orientación y escala (unidades relativas, u.r.). Los números identifican las ocho áreas. La línea continua con flecha representa el flujo de materiales modelado: los agregados van del área 1 a las tolvas (2) con el cargador frontal y el concreto sale de la zona de carga (3) hacia el acceso en el mixer. Los trazos son las rutas peatonales operativas. Al centro se indican el orden de colocación de CORELAP y los indicadores del escenario base. LDveh es la carga–distancia vehicular en D-U, con puntos de transferencia en el centroide. Las huellas son supuestos geométricos del modelo y no corresponden a un plano ejecutivo.](figuras/fig_layout_P0_C2b_pagina.png){width=17.4cm}

## 3.3 Indicadores clave

La Figura 4 desglosa el resultado de P0 y C2b. En el flujo de materiales, la mejora procede del cargador: con el acopio contiguo a las tolvas, su recorrido baja de 67.07 a 22.07 u.r. y la carga–distancia vehicular cae de 1130.67 a 489.53 mov·u.r. (−56.7 %) con siete viajes de ida y vuelta del cargador por pedido, y un 31.0 % con uno solo. Con el punto de transferencia de frente (acopio y tolvas de P0 a 8.54 u.r.), la reducción baja a 34.2 % (D-U) y 10.7 % (D-A). La proporción del flujo que ocurre entre áreas contiguas (Ifo) pasa de 18.18 % a 90.91 %.

En el escenario base, C2b cumple las tres relaciones A y evita la frontera compartida de los dos pares X. El aumento de 0.668 en IDL\* se compone de 0.364 por flujo entre áreas adyacentes y 0.304 por relaciones de cercanía. La carga–distancia peatonal baja un 62.9 % y los recorridos operativos modelados dejan de entrar al patio. Ninguna de las cuatro rutas de evacuación hacia el punto de encuentro cruza el patio en C2b. La ruta más larga de esas cuatro pasa de 84.14 a 68.89 u.r. Por separado, la distancia desde el punto de encuentro al acceso pasa de 31.82 a 127.60 u.r. (Anexo B).

![Figura 4. Indicadores clave de P0 y C2b en el escenario base. (a) Flujo de materiales: carga–distancia vehicular por pedido (D-U), separada en el recorrido del cargador frontal entre acopio y tolvas (14 movimientos) y el del mixer entre el acceso y la zona de carga (3 movimientos). (b) IDL\* y su composición en flujo (α·Ifo) y relaciones de cercanía ((1 − α)·Ifs\*). (c) Carga–distancia peatonal por pedido y parte recorrida dentro del patio (L7). Entre paréntesis, el cambio respecto de P0. Distancias en u.r.](figuras/fig_indicadores_clave.png){width=17cm}

## 3.4 Comparación del DAP antes y después

En los registros internos disponibles, la suma de las distancias pasa de 444.0 a 226.8 m con D-U (−48.9 %) y de 228.0 a 156.0 m con D-A (−31.6 %). La suma de duraciones internas se reduce 11.7 % en T-U y 5.9 % en T-A. La Tabla 4 conserva también las sumas para los 40 registros. En estas se incluyen 33 m consignados para actividades en obra. Las distancias de ida a obra y retorno (29 y 38) siguen sin dato. Por ello, los totales de distancia se refieren a valores disponibles y los tiempos a duraciones por registro. La Figura 5 muestra el DAP actual y el propuesto en su formato de presentación. El Anexo D detalla cada actividad y reproduce cada hoja ampliada.

Table: Tabla 4. Sumas del DAP registrado y del DAP proyectado para C2b.

| Suma de registros | Actual | Proyectada | Variación |
|---|--:|--:|--:|
| Distancias internas D-U (m) | 444.0 | 226.8 | −48.9 % |
| Distancias internas D-A (m) | 228.0 | 156.0 | −31.6 % |
| Duraciones internas T-U (s) | 5378.0 | 4748.5 | −11.7 % |
| Duraciones internas T-A (s) | 2498.0 | 2351.5 | −5.9 % |
| Distancias disponibles D-U (m) | 477.0 | 259.8 | −45.5 % |
| Distancias disponibles D-A (m) | 261.0 | 189.0 | −27.6 % |
| Duraciones de los 40 registros T-U (s) | 8253.0 | 7623.5 | −7.6 % |
| Duraciones de los 40 registros T-A (s) | 5373.0 | 5226.5 | −2.7 % |

*Nota.* Los subtotales internos excluyen los registros 29–38. Las sumas de distancias disponibles incluyen 33 m consignados en obra y carecen de distancias de ida y retorno. Las duraciones son sumas aritméticas de actividades. Los 40 registros conservan sus 24 operaciones, 11 transportes, cuatro inspecciones y un almacenamiento, con sus cantidades respectivas (Anexo D).

![Figura 5. DAP actual (a) y DAP propuesto con la distribución C2b (b), dos hojas cada uno (ampliados en las Figuras D1–D4). En (b) se resaltan los valores que cambian, estimados con las rutas del modelo.](figuras/fig_DAP_antes_despues.png){width=17.4cm}

## 3.5 Robustez de la propuesta

C2b obtuvo mayor IDL\* que P0 en las 180 reevaluaciones de distribuciones fijas, las 28 reconstrucciones y las 32 768 observaciones de la muestra global A. En esta última, ocupó el primer puesto en el 97.1 % bajo los supuestos de muestreo y la mejora mínima fue 0.139. Los efectos totales de Sobol más altos para la mejora fueron los de la intensidad (0.48) y la escala R (0.28). C3 superó a P0 en las 28 reconstrucciones, aunque cayó por debajo en el 3.4 % de la muestra global. Dentro de la población aleatoria con patio residual, los percentiles de IDL\* de P0 y C2b fueron 2.1 y 99.0.

La ausencia de relaciones X de C2b se reprodujo en 2 de 28 reconstrucciones. Al contar el contacto por esquina, aparece el par 7–8 y el IDL\* de C2b baja a 0.896. Al admitir una tolerancia de 10 u.r., el IDL\* pasa a 0.646 en P0 y 0.896 en C2b. La diferencia baja de 0.668 a aproximadamente 0.251. Con transferencias de frente, la carga–distancia de C2b disminuyó en 21 de 28 reconstrucciones y llegó a aumentar 56.2 % en una de ellas.

# 4. Discusión

En P0, el modelo sitúa el patio entre el acopio y las tolvas y asigna fronteras comunes al patio con la administración y el punto de encuentro. Las fronteras son sensibles al método de reconstrucción y al umbral de adyacencia. La asignación capacitada en P0 y el crecimiento dirigido por CORELAP en las alternativas también generan formas distintas, con diferentes oportunidades de contacto. El percentil de P0 describe su desempeño frente al generador aleatorio en el escenario base. La interpretación depende de las fronteras inferidas entre acopio y tolvas y entre el patio y las áreas 5 y 8.

C1a, C2a y C2b mejoran Ifo al aproximar las áreas productivas. C2b suma una mejora relacional y C3 mejora Ifs\* al reorganizar las áreas de apoyo. Las familias C2 y C3 fueron factibles en las 28 reconstrucciones. El diseño de estas familias combina patio residual, reserva del acceso y comprobaciones durante la colocación, por lo que el experimento evalúa ese conjunto de decisiones. La prioridad de las relaciones X explica la selección de C2b en el escenario base. La enumeración posterior identificó a C2e, que domina a C2b en cuatro indicadores del escenario base y es factible en 22 de 28 reconstrucciones. En las 22 comparables, C2e conserva mayor IDL\* en 17 y menor carga–distancia vehicular en seis (Tabla C6).

Los resultados vehiculares dependen de cómo se definen la actividad del cargador y los puntos de transferencia. Saisud y Kongkaew [6] informan un 39.68 % de reducción de distancias de manipulación en otro proceso industrial. En BIOCRETO, el indicador combina movimientos de un solo pedido con longitudes relativas. La comparación con Pérez Gosende [8] también depende de la definición: la normalización de Ifs\* modifica el peso efectivo de las relaciones y el umbral de 0.6 del IDL original carece de calibración para esta variante.

C2b modifica el 88.6 % de la asignación de celdas y supondría reubicar acopios, tolvas, silos e instalaciones hidráulicas. C3 conserva el núcleo, reduce la carga–distancia peatonal un 69.1 % y deja el punto de encuentro a 15.61 u.r. del acceso en el escenario base. En contrapartida, aumenta la carga–distancia vehicular un 11.6 % en D-U. La conectividad geométrica, la longitud de las rutas hacia el punto de encuentro y la distancia de este al acceso aportan información distinta. La comparación se basa en conectividad y distancias relativas. Los anchos de paso, radios de giro, costos y condiciones de parada quedan fuera del modelo.

# 5. Conclusiones

Entre las seis variantes iniciales, C2b fue la alternativa seleccionada con el orden lexicográfico declarado. En el escenario base su IDL\* pasó de 0.260 a 0.928 frente a P0. El IDL\* de C2b superó a P0 en las reevaluaciones, reconstrucciones y observaciones de la muestra global ensayadas. Con transferencias de frente, la carga–distancia vehicular se redujo en 21 de 28 reconstrucciones. El escenario de cero contactos X se reprodujo en 2 de 28.

C3 ofrece una comparación con el núcleo productivo fijo. En el escenario base reduce la carga–distancia peatonal y aumenta la vehicular. La factibilidad se refiere al cumplimiento de las restricciones del modelo y las reducciones del DAP son proyecciones condicionadas a las rutas de P0 y C2b. El experimento abarca la generación y comparación de alternativas. El refinamiento por intercambio de áreas mediante CRAFT [21] queda fuera de ese alcance.

# Referencias

1. DRIRA, Amine, PIERREVAL, Henri y HAJRI-GABOUJ, Sonia. Facility layout problems: A survey. *Annual Reviews in Control* [en línea]. 2007, **31**(2), 255–267. ISSN 1367-5788. DOI 10.1016/j.arcontrol.2007.04.001.
2. PÉREZ-GOSENDE, Pablo, MULA, Josefa y DÍAZ-MADROÑERO, Manuel. Facility layout planning. An extended literature review. *International Journal of Production Research* [en línea]. 2021, **59**(12), 3777–3816. ISSN 0020-7543. DOI 10.1080/00207543.2021.1897176.
3. MUTHER, Richard. *Systematic layout planning*. Boston: Industrial Education Institute, 1961.
4. LEE, Robert C. y MOORE, James M. CORELAP: Computerized relationship layout planning. *Journal of Industrial Engineering*. 1967, **18**, 195–200.
5. McGINNIS, Leon F. *Computer aided layout programs: A contemporary appraisal* [en línea]. PDRC Report Series 82-11. Atlanta: Georgia Institute of Technology, School of Industrial and Systems Engineering, Production and Distribution Research Center, 1982. DTIC ADA131216 [consulta: 17 noviembre 2026]. Disponible en: https://apps.dtic.mil/sti/tr/pdf/ADA131216.pdf
6. SAISUD, Duligar y KONGKAEW, Wanatchapong. A hybrid CORELAP-association rules and fuzzy AHP framework for plant layout optimization in the para rubber plywood industry. *Expert Systems with Applications* [en línea]. 2026, **295**, 128766. DOI 10.1016/j.eswa.2025.128766.
7. İNCE, Melike Nur y TAŞDEMİR, Çağatay. Facility location selection and layout planning through AHP, PROMETHEE, and CORELAP methods in the furniture industry. *BioResources* [en línea]. 2024, **19**(3), 6478–6509. DOI 10.15376/biores.19.3.6478-6509.
8. PÉREZ GOSENDE, Pablo Alberto. Evaluación de la distribución espacial de plantas industriales mediante un índice de desempeño. *RAE-Revista de Administração de Empresas* [en línea]. 2016, **56**(5), 533–546. ISSN 0034-7590. DOI 10.1590/S0034-759020160507.
9. SARGENT, Robert G. Verification and validation of simulation models. *Journal of Simulation* [en línea]. 2013, **7**(1), 12–24. DOI 10.1057/jos.2012.20.
10. STEPHENS, Matthew P. *Manufacturing facilities design & material handling*. 6.ª ed. West Lafayette: Purdue University Press, 2019. ISBN 978-1-55753-859-8.
11. HARRIS, Charles R. et al. Array programming with NumPy. *Nature* [en línea]. 2020, **585**(7825), 357–362. DOI 10.1038/s41586-020-2649-2.
12. VIRTANEN, Pauli et al. SciPy 1.0: fundamental algorithms for scientific computing in Python. *Nature Methods* [en línea]. 2020, **17**(3), 261–272. DOI 10.1038/s41592-019-0686-2.
13. HUNTER, John D. Matplotlib: A 2D graphics environment. *Computing in Science & Engineering* [en línea]. 2007, **9**(3), 90–95. DOI 10.1109/MCSE.2007.55.
14. DIJKSTRA, Edsger W. A note on two problems in connexion with graphs. *Numerische Mathematik* [en línea]. 1959, **1**(1), 269–271. ISSN 0029-599X. DOI 10.1007/BF01386390.
15. GOETSCHALCKX, Marc. Computer aided layout. En: *Logistics systems design* [en línea]. Atlanta: Georgia Institute of Technology, School of Industrial and Systems Engineering, s. f., cap. 17 [consulta: 17 noviembre 2026]. Disponible en: https://www2.isye.gatech.edu/~mgoetsch/cali/Logistics%20Systems%20Design/Full%20Text%20PDF/Computer%20Aided%20Layout.pdf
16. SALTELLI, Andrea, ANNONI, Paola, AZZINI, Ivano, CAMPOLONGO, Francesca, RATTO, Marco y TARANTOLA, Stefano. Variance based sensitivity analysis of model output. Design and estimator for the total sensitivity index. *Computer Physics Communications* [en línea]. 2010, **181**(2), 259–270. DOI 10.1016/j.cpc.2009.09.018.
17. SOBOL', Ilya M. Global sensitivity indices for nonlinear mathematical models and their Monte Carlo estimates. *Mathematics and Computers in Simulation* [en línea]. 2001, **55**(1–3), 271–280. DOI 10.1016/S0378-4754(00)00270-6.
18. LAHDELMA, Risto y SALMINEN, Pekka. SMAA-2: Stochastic multicriteria acceptability analysis for group decision making. *Operations Research* [en línea]. 2001, **49**(3), 444–454. DOI 10.1287/opre.49.3.444.11220.
19. KENDALL, Maurice G. y BABINGTON SMITH, B. The problem of m rankings. *The Annals of Mathematical Statistics* [en línea]. 1939, **10**(3), 275–287. DOI 10.1214/aoms/1177732186.
20. CLIFF, Norman. Dominance statistics: Ordinal analyses to answer ordinal questions. *Psychological Bulletin* [en línea]. 1993, **114**(3), 494–509. DOI 10.1037/0033-2909.114.3.494.
21. ARMOUR, Gordon C. y BUFFA, Elwood S. A heuristic algorithm and simulation approach to relative location of facilities. *Management Science* [en línea]. 1963, **9**(2), 294–309. ISSN 0025-1909. DOI 10.1287/mnsc.9.2.294.

# Anexo A. Datos, supuestos y formulación del modelo

## A.1 Fuentes y procedencia de los datos

La Tabla A1 resume las fuentes y el tratamiento dado a cada una. En los archivos de trabajo, cada dato se identificó como registro documental, confirmación de los autores, inferencia técnica, supuesto de simulación o resultado calculado. El detalle figura en la base de datos del estudio (hoja LEEME).

Table: Tabla A1. Procedencia de los datos y tratamiento adoptado.

| Fuente | Contenido utilizado | Limitación | Tratamiento |
|---|---|---|---|
| DAP (hoja DAP del Excel, B20:M59) | 40 registros con cantidad, distancia y tiempo de un pedido; fecha documental del archivo 03/10/2026 | Un pedido; volumen, fecha de observación e instrumentos no confirmados; tiempos de 8–10 ambiguos | Movimientos entre áreas para las intensidades; escenarios T-U/T-A y D-U/D-A (sección 2.1) |
| DOP.docx | Diagrama textual de cuatro ramas y 25 pasos posteriores | Sin tiempos ni distancias | Referencia cualitativa del proceso; sin uso cuantitativo |
| Mapa de riesgos (PDF vectorial, marzo de 2025) | Contorno, posiciones relativas, accesos y señalización | Sin cotas verificadas; escala nominal 1/50 no calibrada | Geometría relativa normalizada; sin conversión a metros |
| Matriz relacional del plan | Relaciones A–X entre ocho áreas | Valoración cualitativa, sin registros cuantitativos de apoyo | Matriz base (M0) y revisión técnica alternativa (MR) como sensibilidad |
| Confirmaciones de los autores | Un pedido observado; distribución vigente desde marzo de 2025; ida y retorno del cargador; repeticiones del cargador | Sin registro adicional | Tratadas como confirmación, no como medición |

El mapa contiene denominaciones societarias distintas en el título, las dependencias, los vehículos y los sellos. Para este trabajo se adoptó el nombre BIOCRETO S.A.C., confirmado por los autores. Las demás denominaciones se registran como procedencia documental, y ningún sello o firma del plano se interpreta como validación del estudio.

El DAP registra 40 actividades asociadas al despacho de un pedido, con tareas del mixer, del cargador frontal, del ayudante de planta, del personal de calidad y de los materiales. Las distancias registradas en operaciones e inspecciones (por ejemplo, 5 m en el encendido de la cuba) no se usaron como recorridos entre áreas porque su significado espacial no está documentado. Los tiempos de las actividades 8–10 (120, 120 y 240 s, con cantidad 7) intervienen solo en el análisis de sensibilidad, como intensidades alternativas (TM-TU y TM-TA). El DOP describe la secuencia de transformación y control del producto y, dado que muestra la carga de los componentes en la cuba del mixer, no se representó una mezcladora central.

## A.2 Áreas y componentes

Las instalaciones auxiliares visibles en el mapa se asignaron como componentes internos de las ocho áreas aprobadas, sin crear nuevas áreas principales (Tabla A2). Esta correspondencia es una inferencia técnica. Por ejemplo, el lavadero se asignó al área 3 porque el DAP lo vincula con el estacionamiento del mixer después del despacho.

Table: Tabla A2. Áreas aprobadas, componentes asignados y participación relativa supuesta.

| ID | Área | Componentes representados (inferencia) | Participación G-base (%) |
|---:|---|---|---:|
| 1 | Agregados | Acopios de agregados y frente de carga del cargador | 20 |
| 2 | Tolvas / dosificación | Tolvas, rampa, silos de cemento, faja, balanza y caseta de control, aditivos, pozo y bomba de agua | 7 |
| 3 | Mezclado, mixers | Zona de carga del mixer bajo tolva y silos; lavadero | 8 |
| 4 | Laboratorio | Laboratorio y poza de curado | 5 |
| 5 | Administración, oficina / comedor | Oficina, comedor, vestuarios, baños, guardianía, pozo séptico | 9 |
| 6 | Almacén | Almacén, almacén de materiales, mantenimiento y servicios, generador, residuos | 7 |
| 7 | Estacionamiento / tránsito vehicular | Patio de maniobra, estacionamiento y acceso vehicular | 38 |
| 8 | Punto de encuentro | Punto de encuentro y estación de emergencias | 6 |

La matriz M0 no contiene autorrelaciones en su diagonal. Los recuentos de la leyenda del diagrama original (Figura A2) corresponden a frecuencias de letras y no expresan pesos. Tras revisar las justificaciones, se propuso una matriz técnica alternativa (MR), usada solo como sensibilidad, con tres cambios. El par 1–7 pasa de I a E, porque el acopio recibe agregados por camión y el cargador opera desde él. El par 3–7 pasa igualmente de I a E, ya que todo mixer ingresa, se carga y sale por el patio (DAP 6, 28–29 y 39). El par 5–7 pasa de X a U, dado que la guía de remisión se entrega al operador del mixer y la segregación peatón–vehículo se evalúa con las rutas y no con la lejanía entre bloques. M0 se mantiene como matriz base.

## A.3 Geometría relativa y estado de partida

El polígono normalizado tiene un área de 8134.61 u.r.² (Figura A1). La retícula incluye las celdas cuadradas de 2.5 u.r. cuyo centro queda dentro del contorno. Las participaciones relativas son coherentes con la descripción del mapa, en la que el patio y los acopios ocupan la mayor parte de la superficie y las dependencias administrativas y de laboratorio forman una franja estrecha. Se convirtieron en número de celdas por el método del mayor residuo. G-patio asigna más superficie de maniobra y G-acopio, más superficie de agregados.

El estado de partida reconstruido (P0) se obtuvo mediante una asignación capacitada. Cada celda se asignó a un área minimizando la suma de las distancias euclidianas al cuadrado hasta los puntos de referencia estimados sobre el mapa, con el número de celdas de cada área fijado por su participación. El área 7 se representó con puntos equiespaciados del segmento entre la referencia del patio y la referencia de acceso, porque el acceso vehicular desemboca en el patio. Una celda que quedó aislada se intercambió con un área vecina sin alterar los totales.

![Figura A1. Contorno relativo, retícula de celdas, puntos de referencia aproximados de las ocho áreas y referencia de acceso. Unidades relativas; no son metros.](figuras/fig02_geometria_relativa.png){width=9cm}

## A.4 Escalas, pesos y regla de adyacencia

Se definieron por separado cuatro elementos que no deben confundirse (Tabla A3):

1. **Código cualitativo de cercanía**: las letras A, E, I, O, U y X de la matriz relacional.
2. **Peso para TCR**: la escala de CORELAP A = 6, E = 5, I = 4, O = 3, U = 2 y X = 1, cuya suma por fila da el TCR [4, 5]. Solo interviene en el orden de selección.
3. **Peso de colocación (PR)**: suma de los pesos de las áreas ya colocadas que quedan adyacentes. CORELAP deja la definición de estos pesos al usuario [5]. Aquí se definió una escala geométrica de base 5 (A = 125, E = 25, I = 5, O = 1, U = 0, X = −125) con la que, en las matrices M0 y MR, una relación A supera la suma de todas las demás relaciones de cualquier área (la mayor de esas sumas es 32 en M0 y 52 en MR). Esta escala es análoga a las de potencias de 4 descritas para CORELAP y ALDEP (A = 64, E = 16, I = 4, O = 1, U = 0, X = −1024) [5, 15]. Con esa escala bibliográfica se obtuvieron, celda a celda, las mismas distribuciones que con la base 5 en las seis variantes. Para la sensibilidad se usó además una escala lineal (A = 4 a X = −4). La penalización de X se fijó igual y opuesta al peso de A.
4. **Peso cualitativo del IDL (R)**: Pérez Gosende utiliza cinco categorías con valores E = 10 (extremadamente importante), I = 5 (importante), O = 2 (ordinaria), D = 0 (indiferente) y N = −10 (indeseable) [8]. Como la escala de Muther tiene seis letras, se estableció la correspondencia A → 10, E → 5, O → 2, U → 0 y X → −10, con I → 3 como único valor interpolado. Esta correspondencia conserva la posición ordinal de cada letra. La correspondencia por significado, en la que la I de Muther equivale a la I de la fuente y la E recibe el punto medio (A = 10, E = 7.5, I = 5, O = 2, U = 0, X = −10), se evaluó como sensibilidad y no altera el orden de las alternativas (Anexo C). Asimismo, se ensayaron una penalización doble de X (−20) y una escala lineal (A = 4 a X = −4).

Table: Tabla A3. Escalas y pesos adoptados por función.

| Código | CR para TCR | PR base (exp5) | PR alternativa (lin4) | R base (PG10) | R alternativa (PG10_X20) | R alternativa (lin4) |
|:-:|--:|--:|--:|--:|--:|--:|
| A | 6 | 125 | 4 | 10 | 10 | 4 |
| E | 5 | 25 | 3 | 5 | 5 | 3 |
| I | 4 | 5 | 2 | 3 | 3 | 2 |
| O | 3 | 1 | 1 | 2 | 2 | 1 |
| U | 2 | 0 | 0 | 0 | 0 | 0 |
| X | 1 | −125 | −4 | −10 | −20 | −4 |

La *regla de adyacencia* es geométrica e independiente de la matriz relacional. Según ella, dos áreas son adyacentes (Xij = 1) si comparten al menos una arista de celda, es decir, una frontera de longitud mínima de 2.5 u.r. Pérez Gosende admite una noción más amplia, en la que el límite común puede ser físico, como un pasillo o una pared, o imaginario [8]. La regla adoptada es más estricta y no considera adyacentes dos áreas que solo se tocan en una esquina. En la sensibilidad se exigieron dos aristas compartidas, también para todas las configuraciones, y se ensayó una tolerancia por distancia entre centros de celda (Anexo C).

## A.5 Restricciones y rutas

La Tabla A4 recoge las nueve restricciones que debe cumplir una configuración para considerarse factible en el modelo. Se distinguió entre lo visible en la fuente y la hipótesis de que un elemento sea fijo. Por ejemplo, la contigüidad 2–3 se deriva del DAP (transporte de agregados por faja y descarga de cemento por gravedad), mientras que fijar el núcleo productivo es una decisión de escenario.

Table: Tabla A4. Restricciones geométricas y funcionales del modelo.

| Código | Restricción | Base |
|---|---|---|
| H1 | Todas las celdas asignadas están dentro del contorno | Fuente (contorno del mapa) |
| H2 | Asignación completa, sin solapamientos y con el número de celdas de cada área | Supuesto de participaciones |
| H3 | Cada área es una región 4-conexa | Supuesto de modelado |
| H4 | La celda de acceso pertenece al área 7 | Mapa: el acceso desemboca en el patio |
| H5 | El área 7 limita con las áreas 1 y 3 | DAP: abastecimiento de agregados y entrada/salida del mixer |
| H6 | Las áreas 2 y 3 son contiguas | DAP 13 y 16: faja y descarga por gravedad |
| H7 | Existen rutas vehiculares acceso–3, acceso–1, acceso–2 y 1–2 | DAP y mapa |
| H8 | Desde el área 8 se llega al acceso sin cruzar las áreas 1, 2 y 3 | Supuesto de evacuación |
| H9 | Existen todas las rutas peatonales operativas y de evacuación | Supuesto de modelado |

Las rutas se calcularon sobre la retícula con el algoritmo de Dijkstra [14], con movimientos ortogonales y diagonales que no cortan esquinas. Las peatonales no atraviesan acopios ni el núcleo de tolvas y silos (áreas 1 y 2) salvo en sus extremos. Cada segmento interior al patio aporta toda su longitud a L7 y un segmento con un extremo en el patio aporta la mitad. La penalización del área 7 en las rutas peatonales (2) se ensayó entre 1 y 5. Las distancias se informan como la longitud geométrica de la ruta entre puntos de transferencia (la celda de cada área más cercana a su centroide) o la referencia de acceso. El punto de transferencia «de frente» se definió como la ruta más corta entre cualquier celda de un área y cualquier celda de la otra, o entre el acceso y la celda más próxima del área 3. Este criterio representa una carga en el borde del acopio y no en su centro. Las rutas modeladas no equivalen a recorridos medidos de vehículos reales.

## A.6 Implementación de CORELAP

La implementación sigue CORELAP [4] según la descripción de McGinnis [5] y conserva sus reglas de selección y colocación, con varias adaptaciones declaradas. El contorno irregular se discretizó en celdas, en lugar de usar el área rectangular del programa original. La primera área se coloca junto al centroide del polígono y se añadieron criterios de desempate. En C2 y C3, durante la construcción se reserva la celda de acceso, se exige la contigüidad 2–3 y el área 7 se trata como espacio residual. En C3 se fijan también las áreas 1–3. El programa original no permitía fijar departamentos ni especificar la forma del edificio [5]. C1 es la variante más próxima a él. El procedimiento comprende tres pasos:

1. **Selección.** La primera área es la de mayor TCR. Para elegir cada área siguiente se recorren las ya colocadas por orden de entrada y se busca una no colocada que tenga relación A con alguna de ellas. Si no existe, la búsqueda se repite sucesivamente con E, I, O, U y X. Los empates se resuelven por TCR y, después, por una regla de desempate documentada: menor número de área (variante *a*) o mayor superficie (variante *b*). El recorrido por orden de entrada sigue la descripción de McGinnis. Una lectura alternativa, que elige entre todas las candidatas la de relación más fuerte con cualquier área colocada, solo cambia la secuencia de C1b (3, 2, 1, 7, 4…), que sigue siendo no factible.
2. **Colocación.** La primera área se coloca en la celda más cercana al centroide del polígono. Para las siguientes, cada celda libre contigua a lo ya colocado se ensaya como semilla, y la huella crece desde ella hacia las celdas libres más cercanas hasta completar su número de celdas. Entre las colocaciones válidas se elige la de mayor PR. Los empates se resuelven por la frontera ponderada (suma de pesos por aristas compartidas), el menor perímetro y el menor índice de semilla. La regla original desempata por la frontera común más larga [5], y los dos últimos criterios la complementan para que el resultado sea determinista.
3. **Validez de una colocación.** El espacio libre restante debe quedar conexo para no aislar celdas.

En C1, H1–H9 se comprueban después de la construcción. En C2, durante la construcción se exige además que 1 y 3 conserven frontera con el espacio libre y, en el cálculo del PR, el espacio libre actúa como área 7 provisional. En C3 no se reubican acopios, tolvas, silos ni instalaciones hidráulicas. C1 y C2 suponen reubicar el núcleo productivo y son exploratorias, mientras que C3 es conservadora. Cada paso de construcción quedó registrado (archivo registro_construccion_corelap.json y hoja Registro_CORELAP).

## A.7 Formulación del problema y espacio de búsqueda

Sea N = {1, …, 8} el conjunto de áreas y P el de sus 28 pares i < j. La planta se representa con el grafo de retícula G = (C, E), cuyos vértices son las 1302 celdas y cuyas aristas unen celdas que comparten un lado. Una distribución es una asignación ℓ: C → N que cumple

$$\left|\ell^{-1}(a)\right| = n_a \quad \mathrm{y} \quad G\left[\ell^{-1}(a)\right]\ \mathrm{conexo}, \qquad a \in N$$

donde n~a~ es el número de celdas del área a. La longitud de frontera b~ij~(ℓ) es el número de aristas de E con un extremo en i y otro en j. La adyacencia binaria es X~ij~(ℓ) = 1 si b~ij~(ℓ) ≥ k y 0 en otro caso, con k = 1 en el caso base y k = 2 en la sensibilidad. Las restricciones funcionales se escriben ℓ(c~acc~) = 7 (H4); b~17~ ≥ k y b~37~ ≥ k (H5), y b~23~ ≥ k (H6). H7–H9 exigen la existencia de un camino en el subgrafo de celdas permitidas a cada tipo de ruta. Con el IDL\* de la sección 2.4, la maximización aislada del índice sirve como referencia para la búsqueda

$$\max_{\ell \in \mathcal{L}}\ IDL^{*}(\ell),$$

$$\mathcal{L} = \left\{\ell : \mathrm{asignaci\acute{o}n\ conexa\ y\ H1{-}H9}\right\}$$

Se trata de un problema de partición de un grafo con capacidades y conexión, de la misma familia combinatoria que las formulaciones discretas del FLP [1]. Aun sin exigir conexión, el número de asignaciones posibles es el coeficiente multinomial 1302!/∏~a~ n~a~! ≈ 10^1007^. CORELAP explora una parte mínima de ese espacio. Fija un orden de selección (a lo sumo 7! = 5040 órdenes con el área 7 residual y 8! = 40 320 con el área 7 como bloque) y produce para cada orden una única colocación determinista. La selección principal se realiza sobre las variantes iniciales factibles y sigue el orden lexicográfico de la sección 2.5. La maximización aislada del IDL\* y la dominancia en varios indicadores describen comparaciones adicionales.

## A.8 Detalles del IDL

En este estudio, Ifo e Ifs se expresan en porcentaje y el IDL en escala fraccionaria, con tres decimales. El IDL\* queda entre 0 y 1 por construcción. La división por 100 sigue el texto de la fuente, que sitúa el IDL entre cero y uno y propone un umbral de 0.6, aunque su ecuación omite ese factor y su ejemplo numérico informa el índice en porcentaje [8]. Cuando R contiene penalizaciones negativas, el denominador de Ifs es una suma algebraica (en M0 con la escala base, ΣR = 30 + 10 + 6 + 8 − 20 = 34) y el cociente puede salir del intervalo [0, 100]. El cálculo original se conservó y se informa como IDL original. En Ifs\*, S~max~ = Σ R~ij~ sobre los pares con R~ij~ > 0 y S~min~ = Σ R~ij~ sobre los pares con R~ij~ < 0.

Ifs\* vale 100 cuando todos los pares de peso positivo son adyacentes y ningún par negativo lo es, y 0 en el caso contrario. Para una misma matriz y escala, ordena las configuraciones igual que Ifs original siempre que ΣR sea positiva, porque en ese caso es una transformación lineal creciente de S. Esa condición se cumple en las seis combinaciones evaluadas (ΣR entre 14 y 48). Si PA es la suma de los pesos positivos de pares adyacentes y NS la de los pesos negativos de pares no adyacentes, entonces S − S~min~ = PA − NS y S~max~ − S~min~ = Σ|R~ij~|, por lo que Ifs\* = 100 (PA − NS)/Σ|R~ij~|, que es la eficiencia de adyacencia de la planificación de distribuciones por bloques con relaciones positivas y negativas [15]. La incorporación de Ifs\* al IDL de Pérez Gosende es propia de este estudio. Las cotas S~max~ y S~min~ son teóricas. Una distribución factible del conjunto de referencia alcanzó IDL\* = 1.000, lo que demuestra que la cota superior se alcanzó en ese caso. El par 1–2 concentra 14 de los 22 movimientos de F-DU.

Pérez Gosende recomienda valores de α superiores a 0.5 en sistemas de manufactura [8], pero aquí ninguna de las dos componentes es empírica (T es sintética y R es una hipótesis), por lo que no había base para privilegiar una de ellas. Los valores 0.75 y 0.25 representan, respectivamente, un predominio cuantitativo y uno cualitativo. Como indicadores complementarios se midieron también el número de entradas peatonales al área 7 y las rutas conectadas sobre doce. Las rutas de evacuación evaluadas van desde las áreas 3, 4, 5 y 6 hacia el área 8. Estos indicadores describen la representación geométrica y no son mediciones de cruces reales ni probabilidades de accidente. Las distancias se informan con dos decimales para que puedan reproducirse, pero esos decimales no expresan exactitud física.

## A.9 Diagrama relacional de partida incluido en el plan

![Figura A2. Diagrama relacional de partida tal como figura en el plan aprobado (recurso del plan reproducido sin modificación). Los números de la leyenda son recuentos de pares, no pesos.](figuras/E1_SLP_original_plan.png){width=15cm}

# Anexo B. Construcción y comparación de todas las alternativas

## B.1 Estado de partida

En P0, la única relación A satisfecha es 2–3. Los acopios (1) no limitan con las tolvas (2), porque sus referencias en el mapa están separadas por el patio, y el punto de encuentro (8) no limita con la administración (5). Las dos relaciones X del modelo están presentes, ya que la administración y el punto de encuentro limitan con el patio de maniobra. P0 cumple las nueve restricciones. Su IDL\* es 0.260 (Ifo = 18.18 %, Ifs\* = 33.78 %) y su IDL original, 0.164 (Ifs = 14.71 %).

La comprobación manual de P0 (hoja Verif_IDL_P0) reproduce esos valores. Los pares adyacentes con intensidad son 2–3 (T = 1) y 3–7 (T = 3), con lo cual Ifo = 100 × 4/22 = 18.18 %. Los pares adyacentes con peso no nulo son 2–3 (10), 1–7 (3), 2–7 (5), 3–6 (2), 3–7 (3), 4–5 (2), 5–7 (−10) y 7–8 (−10), cuya suma es S = 5. Por tanto, Ifs = 100 × 5/34 = 14.71 % e Ifs\* = 100 × (5 + 20)/(54 + 20) = 33.78 %. Con α = 0.5, IDL\* = (0.5 × 18.18 + 0.5 × 33.78)/100 = 0.260. En P0, los recorridos peatonales operativos entran cuatro veces al área 7 por pedido y suman 61.21 mov·u.r. dentro de ella.

## B.2 Secuencias y factibilidad

La Tabla B1 resume el orden de construcción de cada variante. En C3, los anclajes eliminan el empate inicial, por lo que la secuencia fue la misma con ambos desempates y las dos variantes produjeron la misma distribución. Por ello, se informan como una sola alternativa, C3.

Table: Tabla B1. Secuencia de selección de CORELAP por variante (área y motivo).

| Variante | Secuencia de colocación |
|---|---|
| C1a | 2 (mayor TCR) → 3 (A con 2) → 1 (A con 2) → 7 (E con 2) → 4 (E con 3) → 5 (O con 3) → 8 (A con 5) → 6 (O con 3) |
| C1b | 3 (mayor TCR) → 2 (A con 3) → 1 (A con 2) → 4 (E con 3) → 7 (E con 2) → 5 (O con 3) → 8 (A con 5) → 6 (O con 3) |
| C2a | 2 → 3 → 1 → 4 → 5 → 8 → 6; 7 como espacio residual |
| C2b | 3 → 2 → 1 → 4 → 5 → 8 → 6; 7 como espacio residual |
| C3 (a y b) | 1, 2, 3 anclados → 4 (E con 3) → 5 (O con 3) → 8 (A con 5) → 6 (O con 3); 7 como espacio residual |

La comprobación de restricciones (Tabla B2) muestra que C1b no es factible. En esta variante, el área 7, colocada como bloque, no contiene el acceso ni permite rutas vehiculares al área 3 y al núcleo de silos. El punto de encuentro, por su parte, queda sin una salida que no cruce el área productiva. C1a cumplió las restricciones en el escenario base, pero solo en 10 de 28 reconstrucciones de sensibilidad. C1b las cumplió en 8 de 28. Respecto de P0, cambian de área 1133 de las 1302 celdas en C1a, 1108 en C2a, 1154 en C2b y 525 en C3. La Figura B1 muestra los ocho pasos con que el programa construye C2b, y la Figura B2, todas las distribuciones del escenario base.

Table: Tabla B2. Comprobación de restricciones en el escenario base (sí: cumple; no: no cumple).

| Configuración | H1 | H2 | H3 | H4 | H5 | H6 | H7 | H8 | H9 | Factible |
|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| P0 | sí | sí | sí | sí | sí | sí | sí | sí | sí | Sí |
| C1a | sí | sí | sí | sí | sí | sí | sí | sí | sí | Sí |
| C1b | sí | sí | sí | no | sí | sí | no | no | no | No |
| C2a | sí | sí | sí | sí | sí | sí | sí | sí | sí | Sí |
| C2b | sí | sí | sí | sí | sí | sí | sí | sí | sí | Sí |
| C3 | sí | sí | sí | sí | sí | sí | sí | sí | sí | Sí |

![Figura B1. Construcción de la distribución C2b con CORELAP en Python. En cada paso se coloca el área indicada (contorno negro) según su relación con las áreas ya colocadas. El rayado es el espacio aún libre, que al final se asigna al patio de maniobra (área 7). En el primer paso, las áreas 2 y 3 empatan en TCR y el empate se resuelve por mayor superficie (variante b).](figuras/fig_layout_construccion_C2b.png){width=17.4cm}

![Figura B2. Estado de partida reconstruido y alternativas simuladas con el mismo contorno, origen, orientación y escala (unidades relativas). Línea continua: rutas vehiculares modeladas; trazos: rutas peatonales operativas; puntos: rutas de evacuación hacia el punto de encuentro. Los números identifican las ocho áreas; la estrella señala la referencia de acceso. Las huellas son supuestos geométricos del modelo y no corresponden a un plano ejecutivo.](figuras/fig05_distribuciones_comparadas.png){width=15.5cm}

## B.3 Indicadores de todas las configuraciones

La Tabla B3 y la Figura B3 comparan todas las configuraciones en el escenario base. Todas las alternativas factibles aumentaron el IDL\* respecto de P0. C2b obtuvo el mayor valor (0.928; +0.668 respecto de 0.260), con las tres relaciones A satisfechas y ninguna relación X adyacente. En ella, la administración y el punto de encuentro quedaron contiguos entre sí y rodeados por el almacén, los acopios y el laboratorio, sin frontera con el patio. C2a alcanzó 0.795 y C1a, 0.666, ambas con tres A y dos X. El IDL\* de C3 fue 0.524. Esta alternativa satisfizo 2–3 y 5–8 y redujo las X a una (7–8), pero no pudo satisfacer 1–2 porque los acopios y las tolvas se mantuvieron en sus posiciones de partida.

Table: Tabla B3. Indicadores del escenario base (α = 0.5, R = PG10, intensidad F-DU, matriz M0, adyacencia ≥ 1 arista). Distancias en unidades relativas (u.r.); mov·u.r. = movimientos por pedido × u.r.

| Indicador | P0 | C1a | C2a | C2b | C3 |
|---|--:|--:|--:|--:|--:|
| Relaciones A satisfechas (de 3) | 1 | 3 | 3 | 3 | 2 |
| Relaciones X presentes (de 2) | 2 | 2 | 2 | 0 | 1 |
| Ifo (%) | 18.18 | 81.82 | 95.45 | 90.91 | 31.82 |
| Ifs original (%) | 14.71 | 52.94 | 79.41 | 147.06 | 100.00 |
| Ifs\* normalizado (%) | 33.78 | 51.35 | 63.51 | 94.59 | 72.97 |
| IDL original (escala fraccionaria) | 0.164 | 0.674 | 0.874 | 1.190 | 0.659 |
| IDL\* (0–1) | 0.260 | 0.666 | 0.795 | 0.928 | 0.524 |
| Distancia acceso–3 (u.r.) | 63.89 | 32.50 | 122.60 | 60.18 | 107.43 |
| Distancia del cargador 1–2 (u.r.) | 67.07 | 21.64 | 21.21 | 22.07 | 67.07 |
| LDveh, D-U (mov·u.r.) | 1130.67 | 400.49 | 664.80 | 489.53 | 1261.27 |
| Cambio de LDveh D-U respecto de P0 (%) | — | −64.6 | −41.2 | −56.7 | +11.6 |
| LDveh, D-A (mov·u.r.) | 325.81 | 140.78 | 410.24 | 224.68 | 456.42 |
| Cambio de LDveh D-A respecto de P0 (%) | — | −56.8 | +25.9 | −31.0 | +40.1 |
| LDped (mov·u.r.) | 365.13 | 151.82 | 110.36 | 135.53 | 112.86 |
| Cambio de LDped respecto de P0 (%) | — | −58.4 | −69.8 | −62.9 | −69.1 |
| Recorrido peatonal operativo en el área 7, L7 (mov·u.r.) | 61.21 | 18.02 | 0.00 | 0.00 | 0.00 |
| Entradas peatonales al área 7 por pedido | 4 | 4 | 0 | 0 | 0 |
| Rutas de evacuación a 8 que cruzan el área 7 (de 4) | 2 | 1 | 0 | 0 | 0 |
| Distancia del área 8 al acceso (u.r.) | 31.82 | 75.53 | 70.96 | 127.60 | 15.61 |
| Rutas modeladas conectadas (de 12) | 12 | 12 | 12 | 12 | 12 |

![Figura B3. Indicadores principales en el escenario base. P0 en gris; alternativas simuladas en azul.](figuras/fig06_indicadores_base.png){width=17cm}

Los indicadores de distancia muestran compensaciones. C2b redujo la carga–distancia vehicular en 56.7 % (D-U) y 31.0 % (D-A) al acercar acopios y tolvas, pero alejó el punto de encuentro del acceso (127.60 u.r. frente a 31.82). C2a redujo LDveh en D-U, pero la aumentó en D-A porque su ruta de acceso a la zona de carga es más larga (122.60 u.r.). Su ventaja vehicular depende, en consecuencia, de suponer siete viajes de ida y retorno del cargador. C3 mantuvo la ruta del cargador de P0 y aumentó la distancia del acceso a la zona de carga, con lo que su carga–distancia vehicular creció 11.6 % (D-U) y 40.1 % (D-A). A cambio, redujo 69.1 % la carga–distancia peatonal, sacó del patio todos los recorridos peatonales operativos y de evacuación y dejó el punto de encuentro a 15.61 u.r. del acceso. Con el punto de transferencia de frente, C2a pasa a aumentar LDveh (+31.7 % en D-U) porque su zona de carga queda lejos del acceso (Tabla C2).


## B.4 Pares adyacentes

Pares adyacentes (Xij = 1) según la regla de una arista compartida. Las relaciones de la matriz M0 se indican entre paréntesis. Las matrices completas, con la longitud de frontera en aristas, están en resultados/geometria_y_distribuciones.json, y la verificación por pares de P0 en la hoja Verif_IDL_P0.

Table: Tabla B4. Pares adyacentes por configuración (escenario base).

| Configuración | Pares adyacentes | Lista (relación en M0) |
|---|--:|---|
| P0 | 12 | 1–4 (U), 1–7 (I), 2–3 (A), 2–7 (E), 3–6 (O), 3–7 (I), 3–8 (U), 4–5 (O), 4–7 (U), 5–7 (X), 6–8 (U), 7–8 (X) |
| C1a | 13 | 1–2 (A), 1–3 (U), 1–7 (I), 2–3 (A), 3–7 (I), 4–5 (O), 4–7 (U), 4–8 (U), 5–7 (X), 5–8 (A), 6–7 (U), 6–8 (U), 7–8 (X) |
| C1b (no factible) | 14 | 1–2 (A), 1–3 (U), 1–4 (U), 1–7 (I), 2–3 (A), 3–4 (E), 3–7 (I), 4–7 (U), 5–6 (O), 5–7 (X), 5–8 (A), 6–7 (U), 6–8 (U), 7–8 (X) |
| C2a | 17 | 1–2 (A), 1–3 (U), 1–5 (U), 1–7 (I), 1–8 (U), 2–3 (A), 3–4 (E), 3–5 (O), 3–6 (O), 3–7 (I), 4–5 (O), 4–6 (U), 4–7 (U), 5–7 (X), 5–8 (A), 6–7 (U), 7–8 (X) |
| C2b | 15 | 1–2 (A), 1–3 (U), 1–5 (U), 1–7 (I), 1–8 (U), 2–3 (A), 2–7 (E), 3–4 (E), 3–7 (I), 4–5 (O), 4–7 (U), 5–6 (O), 5–8 (A), 6–7 (U), 6–8 (U) |
| C3 | 13 | 1–7 (I), 2–3 (A), 2–7 (E), 3–4 (E), 3–5 (O), 3–6 (O), 3–7 (I), 4–5 (O), 5–6 (O), 5–8 (A), 6–7 (U), 6–8 (U), 7–8 (X) |

## B.5 Rutas modeladas de evacuación

Table: Tabla B5. Rutas modeladas de evacuación al punto de encuentro (área 8), escenario base, en u.r.

| Config. | 3 a 8 | 4 a 8 | 5 a 8 | 6 a 8 | Máxima | Cruzan patio |
|---|---|---|---|---|---|---|
| P0 | 30.61 | 84.14 | 47.07 | 33.28 | 84.14 | 2 |
| C1a | 48.89 | 26.64 | 20.00 | 58.28 | 58.28 | 1 |
| C2a | 61.64 | 65.78 | 32.68 | 86.21 | 86.21 | 0 |
| C2b | 68.89 | 67.86 | 37.86 | 50.36 | 68.89 | 0 |
| C3 | 46.82 | 55.96 | 21.21 | 28.11 | 55.96 | 0 |

# Anexo C. Sensibilidad y poblaciones de referencia

## C.1 Diseño de los análisis

En el nivel de evaluación, cada configuración fija se calculó con 180 combinaciones: α (3) × escala R (3) × intensidad (F-DU, F-DA, TM-TU, TM-TA, F-DU-S) × matriz (M0, MR) × regla de adyacencia (una o dos aristas). En el de construcción, P0 y las seis variantes se regeneraron en 28 combinaciones de lado de celda (2.5 y 3.0 u.r. con los tres juegos de participaciones; 2.0 u.r. con G-base), escala PR (exp5, lin4) y matriz de construcción (M0, MR), y se compararon con el P0 del mismo escenario. Las mejoras relativas en las magnitudes que se minimizan se calcularon con P0 como denominador, y para los índices se informa la diferencia absoluta. Los resultados que solo se cumplen en el escenario base se declaran exploratorios.

La sensibilidad a las definiciones ensayó el punto de transferencia de frente (Anexo A) y una adyacencia por tolerancia, en la que dos áreas son adyacentes si alguna pareja de sus celdas tiene centros a una distancia no mayor que 3.6 u.r. (contacto en esquina), 5, 7.5 o 10 u.r. También se probaron la correspondencia semántica de la escala R, la escala de colocación en potencias de 4, la inclusión de la actividad 8 en las intensidades TM y la penalización peatonal del área 7 entre 1 y 5.

En la sensibilidad global se muestrearon a la vez sobre las distribuciones fijas α (uniforme entre 0.10 y 0.90), la escala R, las intensidades, la regla de adyacencia (una o dos aristas) y una perturbación de M0. La escala R se generó con pesos ordenados O ≤ I ≤ E ≤ A, U = 0 y X = −c·A, con c uniforme entre 0.2 y 2. En las intensidades, T~12~ se tomó uniforme entre 2 y 14 movimientos, los demás pares de la Tabla 2 se multiplicaron por un factor lognormal de parámetros 0 y 0.5 y el abastecimiento 1–7 y 2–7 varió entre 0 y 2. En la perturbación de M0, con probabilidad p uniforme entre 0 y 0.30, cada letra distinta de X sube o baja un nivel dentro de A–U y cada X pasa a U. Se generaron dos matrices A y B de 32 768 filas con uniformes pseudoaleatorias independientes y cinco matrices híbridas, cada una con las columnas de un grupo reemplazadas por las de B. El diseño contiene 229 376 filas evaluadas para cada configuración fija. Se usaron el estimador de Saltelli para el primer orden y el de Jansen para el efecto total [16, 17]. Para el intervalo del 95 % del contraste C2b − P0 se remuestrearon conjuntamente los índices de fila de A, B y las híbridas en 200 réplicas. Las frecuencias de rango y la W global se calcularon solo con las 32 768 filas de A [18, 19].

Las poblaciones de referencia se generaron con el mismo programa, las mismas huellas y las mismas restricciones. Se enumeraron exhaustivamente los 5040 órdenes de selección con el área 7 residual y los 24 órdenes con el núcleo fijo, se generaron dos poblaciones nulas de 3000 y 1000 distribuciones con orden y colocación aleatorios y se tomó una muestra de 3000 de los 40 320 órdenes con el área 7 como bloque (semilla fija). Cada configuración se expresó como percentil de la población factible y sin duplicados de su familia, y el efecto de la regla de colocación se resumió con el delta de Cliff [20]. Se identificaron también las distribuciones no dominadas en IDL\*, LDveh, LDped y distancia del área 8 al acceso, y se calculó la correlación de Spearman entre el IDL\* y los indicadores que no intervienen en la construcción. Por último, para comprobar la robustez de las secuencias, las de C2a, C2b y la de la mejor distribución hallada en la enumeración se aplicaron sin cambios a las 28 reconstrucciones.

## C.2 Sensibilidad de evaluación y de construcción

En la sensibilidad de evaluación (Tabla C1 y Figura C1a), todas las alternativas factibles (C1a, C2a, C2b y C3) superaron a P0 en IDL\* en las 180 combinaciones. La diferencia mínima fue 0.045 para C3 y 0.337 para C2b. C2b tuvo el mayor IDL\* en 176 de las 180 combinaciones, y C2a, en las 4 restantes. El IDL original quedó fuera de [0, 1] en el 70 % de las combinaciones para C2b y en el 14.4 % para P0. Esto confirma que la variante original no es comparable cuando R contiene penalizaciones. El orden completo de las cinco configuraciones según el IDL\* coincidió con el del IDL original en 140 de las 180 combinaciones, y P0 fue la última con ambos índices en las 180.

Table: Tabla C1. Resumen de sensibilidad. E1–E2: 180 escenarios de evaluación; R1–R6: 28 reconstrucciones (R2–R6 sobre las factibles). Diferencias respecto del P0 del mismo escenario; X media sobre dos relaciones.

| Config. | E1: IDL\* > P0 | E2: ΔIDL\* mín. / med. | R1: factibles | R2: ΔIDL\* mín. / med. | R3: X media | R4: X = 0 | R5: ΔLDveh med. (%) | R6: ΔLDped med. (%) |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| C1a | 180/180 | 0.138 / 0.326 | 10/28 | 0.088 / 0.474 | 1.20 | 0/10 | −66.3 | −44.9 |
| C2a | 180/180 | 0.191 / 0.403 | 28/28 | 0.100 / 0.527 | 1.61 | 3/28 | −58.3 | −67.6 |
| C2b | 180/180 | 0.337 / 0.562 | 28/28 | 0.100 / 0.534 | 1.46 | 2/28 | −60.3 | −67.6 |
| C3 | 180/180 | 0.045 / 0.191 | 28/28 | 0.147 / 0.260 | 1.21 | 0/28 | +11.2 | −70.5 |
| P0 | — | — | 28/28 | — | 2.00 | 0/28 | — | — |

![Figura C1. Diferencia de IDL\* respecto del estado de partida del mismo escenario: (a) 180 combinaciones de evaluación con distribuciones fijas; (b) 28 reconstrucciones con distinta retícula, participaciones, pesos de colocación y matriz. Las barras negras indican la mediana; la dispersión vertical de los puntos es solo gráfica.](figuras/fig07_sensibilidad_IDL.png){width=17cm}

El efecto de los factores de evaluación varió entre configuraciones. Al aumentar α, el IDL\* de C1a y C2a subió, el de C2b disminuyó ligeramente (de 0.937 a 0.918) y el de P0 bajó de 0.299 a 0.221. El de C3 descendió de 0.627 (α = 0.25) a 0.421 (α = 0.75), porque esta alternativa no satisface la relación 1–2, que concentra la intensidad del cargador. Por la misma razón, el IDL\* de C3 depende de la interpretación temporal y pasa de 0.528 con TM-TU a 0.739 con TM-TA. C2b se mantuvo entre 0.873 y 0.957 al variar por separado α, la intensidad y la escala R respecto del escenario base. Con la matriz MR, el número de X presentes bajó a una en P0, C1a y C2a, y el orden de las alternativas no cambió en el escenario base.

En la sensibilidad de construcción (Figura C1b), las alternativas C2 y C3 superaron a P0 en IDL\* en las 28 reconstrucciones, con diferencias medianas de 0.534 (C2b) y 0.260 (C3). C2b redujo la carga–distancia vehicular en las 28 reconstrucciones con puntos de transferencia en el centroide (mediana −60.3 %) y en 21 de 28 con el frente más cercano (mediana −27.3 %; intervalo de −55.2 % a +56.2 %). C3 la aumentó en todos los casos (medianas +11.2 % y +61.7 %). La ausencia de relaciones X adyacentes de C2b, en cambio, solo se reprodujo en 2 de las 28 reconstrucciones, ambas con la geometría base de 2.5 u.r. En las demás quedaron una o dos relaciones X presentes. El recorrido peatonal dentro del área 7 fue nulo en 26 de 28 reconstrucciones para C2a y C2b (máximo 8.49 mov·u.r.) y en las 28 para C3, frente a una mediana de 83.18 mov·u.r. en P0. En las variantes C2, alguna ruta de evacuación cruzó el patio en 4 de 28 reconstrucciones, y en C3, en 8 de 28.

## C.3 Sensibilidad a las definiciones

La Tabla C2 reúne la sensibilidad a las definiciones. El punto de transferencia es el supuesto que más cambia la carga–distancia vehicular. Con el frente más cercano, C1a y C2b la siguen reduciendo, mientras que C2a la aumenta y C3 la aumenta en mayor medida. Si se cuenta el contacto en esquina, C2b pasa a tener una relación X adyacente (7–8) y su IDL\* baja a 0.896. Con una tolerancia de 10 u.r., que admite separaciones del orden de un pasillo, P0 ya satisface la relación 1–2, su IDL\* sube a 0.646 y la brecha con C2b se reduce alrededor de un 62 %. La correspondencia semántica de la escala R, la escala de colocación en potencias de 4 y la inclusión de la actividad 8 no alteran el orden de las configuraciones. Con la escala semántica, todas las alternativas superaron a P0 en las 60 combinaciones aplicables, y C2b fue la primera en 59. Incluir la actividad 8 en el par 1–2 (1680 s en T-U y 240 s en T-A) cambia el IDL\* de P0 de 0.300 a 0.248 y el de C3 de 0.528 a 0.463 con TM-TU. La penalización peatonal solo cambia la magnitud de L7 en P0 y en C1a. En P0, L7 pasa de 169.51 a 52.07 mov·u.r. entre las penalizaciones 1 y 5, con cuatro entradas en todos los casos.

Table: Tabla C2. Sensibilidad a las definiciones del modelo (escenario base salvo indicación). Distancias en u.r.; cambios respecto de P0.

| Definición | P0 | C1a | C2a | C2b | C3 |
|---|--:|--:|--:|--:|--:|
| d(1, 2), centroide / frente | 67.07 / 8.54 | 21.64 / 2.50 | 21.21 / 2.50 | 22.07 / 2.50 | 67.07 / 8.54 |
| d(acceso, 3), centroide / frente | 63.89 / 47.25 | 32.50 / 18.54 | 122.60 / 103.03 | 60.18 / 45.61 | 107.43 / 87.86 |
| ΔLDveh D-U (%), centroide / frente | — | −64.6 / −65.3 | −41.2 / +31.7 | −56.7 / −34.2 | +11.6 / +46.6 |
| ΔLDveh D-A (%), centroide / frente | — | −56.8 / −61.8 | +25.9 / +97.8 | −31.0 / −10.7 | +40.1 / +76.7 |
| Reconstrucciones con LDveh D-U < P0, centroide / frente | — | 10/10 / 10/10 | 28/28 / 18/28 | 28/28 / 21/28 | 0/28 / 0/28 |
| IDL\* (A; X), contacto en esquina (3.6 u.r.) | 0.260 (1; 2) | 0.666 (3; 2) | 0.795 (3; 2) | 0.896 (3; 1) | 0.524 (2; 1) |
| IDL\* (A; X), tolerancia 10 u.r. | 0.646 (2; 2) | 0.806 (3; 2) | 0.851 (3; 2) | 0.896 (3; 1) | 0.865 (3; 2) |
| IDL\*, escala R semántica (A 10, E 7.5, I 5) | 0.281 | 0.662 | 0.800 | 0.930 | 0.539 |
| IDL\*, PR en potencias de 4 | 0.260 | 0.666 | 0.795 | 0.928 | 0.524 |
| IDL\* TM-TU, sin / con actividad 8 | 0.300 / 0.248 | 0.718 / 0.733 | 0.810 / 0.813 | 0.957 / 0.964 | 0.528 / 0.463 |
| L7 (mov·u.r.), penalización 1 / 5 | 169.51 / 52.07 | 22.50 / 12.07 | 0 / 0 | 0 / 0 | 0 / 0 |

*Nota:* C1a solo es factible en 10 de las 28 reconstrucciones. Con PR en potencias de 4, las distribuciones son idénticas celda a celda a las de la base 5.

## C.4 Sensibilidad global

La sensibilidad global abarcó 32 768 escenarios en los que varían a la vez α, la escala R, las intensidades, la regla de adyacencia y una perturbación aleatoria de M0 (Tabla C3 y Figura C2). C2b superó a P0 en todos ellos, con una mejora mínima de 0.139, y fue la configuración con mayor IDL\* en el 97.1 %. P0 fue la última en el 96.5 %. C3 quedó por debajo de P0 en el 3.4 % de los escenarios, y C1a y C2a, en menos del 0.4 %. La concordancia entre ordenamientos fue alta (W de Kendall = 0.901 en la rejilla de 180 escenarios y 0.876 en la muestra continua), aunque el orden completo del caso base solo se repitió en el 46.2 %. Los cambios se concentraron en los puestos intermedios. Según los índices de Sobol (Tabla C4), la mejora de C2b depende sobre todo de las intensidades supuestas (índice total 0.48) y de la escala R (0.28), y en menor medida de la perturbación de M0 (0.11). El efecto de primer orden estimado de α es compatible con cero y su efecto total es 0.15. La ventaja de C3 depende sobre todo de la regla de adyacencia y de α (0.40 y 0.37).

Table: Tabla C3. Probabilidad de rango e incertidumbre del IDL\* en 32 768 escenarios muestreados a la vez.

| Config. | P(primera) | P(última) | P(IDL\* > P0) | IDL\* p5–p95 | ΔIDL\* sobre P0: p5 / mediana / mínimo |
|---|--:|--:|--:|--:|--:|
| P0 | 0.000 | 0.965 | — | 0.260–0.480 | — |
| C1a | 0.000 | 0.000 | 0.9999 | 0.502–0.751 | 0.110 / 0.260 / −0.017 |
| C2a | 0.029 | 0.000 | 0.997 | 0.612–0.866 | 0.195 / 0.368 / −0.263 |
| C2b | 0.971 | 0.000 | 1.000 | 0.770–0.951 | 0.335 / 0.505 / 0.139 |
| C3 | 0.000 | 0.034 | 0.966 | 0.387–0.750 | 0.023 / 0.227 / −0.394 |

Table: Tabla C4. Índices de Sobol por grupo de supuestos (primer orden / total). Entre corchetes, intervalo bootstrap del 95 % del índice total para C2b − P0.

| Grupo | ΔIDL\* C2b − P0 | ΔIDL\* C3 − P0 | ΔIDL\* C2b − C3 |
|---|--:|--:|--:|
| Intensidades T | 0.43 / 0.48 [0.48; 0.49] | 0.17 / 0.25 | 0.36 / 0.48 |
| Escala R | 0.21 / 0.28 [0.28; 0.29] | 0.02 / 0.04 | 0.08 / 0.13 |
| Regla de adyacencia | 0.16 / 0.16 [0.15; 0.16] | 0.34 / 0.40 | 0.05 / 0.13 |
| Ponderación α | 0.00 / 0.15 [0.15; 0.16] | 0.30 / 0.37 | 0.23 / 0.40 |
| Perturbación de M0 | 0.07 / 0.11 [0.10; 0.11] | 0.05 / 0.08 | 0.05 / 0.08 |

*Nota:* el primer orden estimado para α en C2b − P0 es −0.02, un valor nulo dentro del error de estimación.

![Figura C2. Sensibilidad global en 32 768 escenarios. (a) Índices de Sobol de primer orden y totales por grupo de supuestos, con intervalos bootstrap del 95 %. (b) Diferencia de IDL\* de cada alternativa respecto de P0; cajas: cuartiles; bigotes: percentiles 1 y 99.](figuras/fig08_sensibilidad_global.png){width=17cm}

## C.5 Posición frente a poblaciones de referencia

Las poblaciones de referencia permiten valorar si un IDL\* es alto o bajo dentro del espacio de soluciones del modelo (Tabla C5 y Figura C3). Frente a 1756 distribuciones factibles construidas al azar con las mismas huellas y restricciones, P0 se situó en el percentil 2.1 del IDL\* y C2b, en el 99.0. Entre las 2148 distribuciones distintas que CORELAP genera con cualquiera de los 5040 órdenes de selección, C2b ocupó el percentil 96.0 (puesto 82) y C2a, el 47.3, mientras que P0 quedó por debajo de todas. El máximo alcanzado fue 0.986, con 22 órdenes distintos, y 160 distribuciones de la enumeración satisfacen las tres relaciones A sin ninguna X adyacente. De ello se desprende que el orden de selección de CORELAP no maximiza el índice. Con el núcleo productivo fijo, C3 superó a las 1000 distribuciones aleatorias y fue la segunda de las 22 que permite CORELAP (la primera alcanza 0.578). La regla de colocación por puntaje elevó el IDL\* respecto de la colocación aleatoria (δ de Cliff = 0.54) y, en menor medida, redujo las carga–distancias vehicular y peatonal (δ = 0.28 en ambas), indicadores que no intervienen en la construcción. En contrapartida, alejó el punto de encuentro del acceso (δ = −0.26). P0 queda por debajo del 98 % de las distribuciones aleatorias que respetan las mismas huellas y restricciones, un resultado condicionado al generador y a las restricciones. La posición de P0 en esa población no valida las fronteras ni las rutas de la planta.

Table: Tabla C5. Percentil de cada configuración en el escenario base dentro de su población de referencia (factible y sin duplicados). Mayor es mejor en todas las columnas.

| Config. | Población de referencia | IDL\* | LDveh | LDped | Distancia 8–acceso |
|---|---|--:|--:|--:|--:|
| P0 | Aleatoria, área 7 residual (n = 1756) | 2.1 | 33.7 | 6.6 | 89.2 |
| P0 | Enumeración, área 7 residual (n = 2148) | 0.0 | 17.6 | 2.7 | 90.5 |
| C1a | Muestra de órdenes, área 7 en bloque (n = 446) | 43.0 | 97.2 | 66.4 | 34.9 |
| C2a | Enumeración, área 7 residual | 47.3 | 67.1 | 89.3 | 58.1 |
| C2b | Aleatoria, área 7 residual | 99.0 | 96.0 | 79.2 | 3.9 |
| C2b | Enumeración, área 7 residual | 96.0 | 87.7 | 56.9 | 4.6 |
| C3 | Aleatoria, núcleo fijo (n = 1000) | 100.0 | 70.6 | 96.4 | 99.9 |
| C3 | Enumeración, núcleo fijo (n = 22) | 90.9 | 38.6 | 81.8 | 97.7 |

![Figura C3. Distribución acumulada del IDL\* (escenario base) en las poblaciones de referencia: (a) área 7 residual, con colocación aleatoria y con CORELAP en los 5040 órdenes de selección; (b) núcleo 1-2-3 fijo. Las líneas verticales señalan P0 y las alternativas.](figuras/fig09_poblacion_referencia.png){width=17cm}

Entre las 5372 distribuciones factibles y distintas de las cinco poblaciones, ninguna alternativa del artículo resultó no dominada en IDL\*, LDveh, LDped y distancia del área 8 al acceso. Aun así, C2b y C3 quedaron muy cerca de la frontera, pues solo 5 y 2 distribuciones, respectivamente, las dominan, frente a 273 que dominan a P0 (Figura C4). El IDL\* se asoció con una menor carga–distancia vehicular (ρ de Spearman = −0.55 en la población aleatoria), apenas con la peatonal (−0.14) y nada con la distancia de evacuación al acceso (0.07). Las cinco distribuciones que dominan a C2b proceden de la enumeración. La de mayor IDL\*, denominada aquí C2e (orden 4-2-5-3-6-8-1), alcanza 0.966 con tres A, ninguna X y menores distancias. Sin embargo, su ventaja no se conservó al variar la geometría (Tabla C6). La secuencia de C2e, aplicada a las 28 reconstrucciones, fue factible en 22 y quedó por debajo de P0 en 2, mientras que las de C2a y C2b fueron factibles y superiores a P0 en todas. Seleccionar una alternativa por su desempeño en un único escenario es arriesgado cuando la geometría es supuesta. Por eso la recomendación de C2b se apoya en su estabilidad, aunque no sea el máximo del índice, y C2e no se propone como alternativa.

![Figura C4. IDL\* frente a carga–distancia vehicular (D-U) de las 5372 distribuciones factibles y distintas de las poblaciones de referencia (gris), frontera de Pareto de ambos objetivos y configuraciones del estudio. C2e es la distribución de la enumeración que domina a C2b con mayor IDL\*. Unidades relativas.](figuras/fig10_pareto.png){width=12.5cm}

Table: Tabla C6. Secuencias de selección aplicadas sin cambios a las 28 reconstrucciones (evaluación base).

| Secuencia | Factibles | ΔIDL\* sobre P0: mín. / mediana | IDL\* > P0 | A = 3 | X = 0 | Cambio mediano de LDveh | LDveh < P0 |
|---|--:|--:|--:|--:|--:|--:|--:|
| C2a (2-3-1-4-5-8-6) | 28/28 | 0.113 / 0.535 | 28/28 | 28 | 5 | −58.3 % | 28/28 |
| C2b (3-2-1-4-5-8-6) | 28/28 | 0.100 / 0.534 | 28/28 | 22 | 3 | −60.4 % | 28/28 |
| C2e (4-2-5-3-6-8-1) | 22/28 | −0.101 / 0.582 | 20/22 | 20 | 4 | −43.8 % | 20/22 |

*Nota:* a diferencia de la Tabla C1, aquí la secuencia queda fija y no se recalcula en cada reconstrucción. Por eso C2b tiene X = 0 en 3 de 28, frente a 2 en aquella tabla. En las 22 reconstrucciones en que ambas son factibles, C2e tiene mayor IDL\* que C2b en 17, pero menor LDveh solo en 6.

## C.6 Alcance de los resultados

La geometría es relativa. Las superficies de las áreas, los puntos de referencia y el punto de acceso son estimaciones o supuestos. Los puntos de transferencia de la evaluación base se tomaron en los centroides, y la carga–distancia vehicular cambia sensiblemente con el frente más cercano (Tabla C2). Además, las distancias del DAP no son compatibles con una escala única de la geometría reconstruida, pues la razón implícita entre unidades relativas y metros varía entre 2.6 (mixer) y cerca de 5 (recorridos peatonales). La penalización peatonal del área 7 solo cambió la magnitud del recorrido de P0 y C1a dentro del patio. Las distribuciones de la sensibilidad global son supuestos explícitos de los autores. Cubren al menos el rango de la rejilla de evaluación, pero otro rango cambiaría los índices de Sobol. P0 y las alternativas se generaron con procedimientos distintos (asignación a puntos de referencia frente a crecimiento de CORELAP) y difieren en el número de pares de áreas en contacto (12 en P0; 13 en C1a y C3; 15 en C2b; 17 en C2a). Con una regla de adyacencia binaria, una distribución con más contactos tiene más oportunidades de satisfacer relaciones, de modo que parte de la diferencia de IDL\* puede deberse a la forma de las huellas en lugar de a la posición de las áreas. La regla de dos aristas, que reduce esos recuentos a 12, 11, 12, 14 y 15, controla solo en parte ese efecto. Tampoco se evaluaron costos de reubicación.

En cualquier aplicación con penalizaciones negativas, el cociente original del Ifs puede superar el 100 % o ser negativo, como ocurrió aquí en C2b (Ifs = 147.06 %) y en el 14.4 % de las evaluaciones de P0. Como Ifs\* reduce la amplitud de la componente cualitativa (de 217.6 a 100 puntos con M0 y la escala base), no conserva necesariamente el orden del IDL. Quien compare con valores publicados debe usar el cálculo original y señalar su intervalo.

## C.7 Sensibilidad a las referencias de P0

Se desplazó una referencia a la vez en cuatro direcciones ortogonales, por un lado de celda (2.5 u.r.), para las áreas 1, 2, 5 y 8. Se conservaron el contorno, las cuotas y el acceso. Se reconstruyó P0 con el mismo algoritmo y se mantuvo fija C2b. Las 16 perturbaciones modificaron entre 5 y 31 celdas. Entre las 16 referencias reconstruidas factibles, la diferencia de IDL\* C2b − P0 fue de 0.668 en todas. El ensayo mide la sensibilidad local a las referencias estimadas dentro del modelo. El CSV sensibilidad_referencias_P0.csv conserva los 16 escenarios, incluidas las faltas de factibilidad y las fronteras 1–2, 5–7 y 7–8.

# Anexo D. DAP actual y DAP propuesto

El DAP propuesto se derivó del DAP registrado y de las rutas del modelo, sin mediciones nuevas (sección 2.5). La Tabla D1 muestra los recorridos entre áreas que cambian y la razón aplicada a cada uno. La Tabla D2 compara, actividad por actividad, los valores registrados con los propuestos. Los archivos DAP_comparacion_BIOCRETO.xlsx y resultados/dap_propuesto_registros.csv contienen el cálculo completo. Las Figuras D1 y D2 reproducen el DAP actual y las Figuras D3 y D4 el DAP propuesto, en el formato de presentación del DAP; en el propuesto se resaltan los valores que cambian.

![Figura D1. DAP actual (hoja 1 de 2): datos del registro y actividades 1–31.](figuras/fig_DAP_actual_hoja1.png){width=14cm}

![Figura D2. DAP actual (hoja 2 de 2): actividades 32–40 y resumen.](figuras/fig_DAP_actual_hoja2.png){width=14cm}

![Figura D3. DAP propuesto con la distribución C2b (hoja 1 de 2): actividades 1–30. Valores estimados con las rutas del modelo; en amarillo, los que cambian.](figuras/fig_DAP_propuesto_hoja1.png){width=14cm}

![Figura D4. DAP propuesto con la distribución C2b (hoja 2 de 2): actividades 31–40 y resumen.](figuras/fig_DAP_propuesto_hoja2.png){width=14cm}


Table: Tabla D1. Recorridos entre áreas del DAP ajustados con las rutas del modelo (valores por registro).

| N.º | Actividad | Clase | Par | Ruta P0 (u.r.) | Ruta C2b (u.r.) | Razón | Distancia (m) | Tiempo (s) |
|--:|---|:-:|:-:|--:|--:|--:|:-:|:-:|
| 6 | Estacionamiento de mixer en zona de carga | T | acceso–3 | 63.89 | 60.18 | 0.942 | 25 → 23.5 | 15 → 14.1 |
| 8 | Carga de agregados con el cucharón del cargador | O | 1–2 | 67.07 | 22.07 | 0.329 | 18 → 5.9 | 120 (sin cambio) |
| 9 | Traslado del cargador a zona de cargado | T | 1–2 | 67.07 | 22.07 | 0.329 | 18 → 5.9 | 120 → 39.5 |
| 19 | Traslado del ayudante de planta a oficina | T | 2–5 | 84.32 | 56.21 | 0.667 | 16 → 10.7 | 20 → 13.3 |
| 21 | Retorno hacia producción | T | 5–3 | 68.89 | 37.25 | 0.541 | 14 → 7.6 | 20 → 10.8 |
| 23 | Traslado del personal de calidad con herramientas | T | 4–3 | 105.96 | 21.04 | 0.199 | 21 → 4.2 | 30 → 6 |
| 26 | Retorno del personal de calidad al laboratorio | T | 4–3 | 105.96 | 21.04 | 0.199 | 21 → 4.2 | 30 → 6 |
| 39 | Estacionamiento del mixer en zona de lavado | T | acceso–3 | 63.89 | 60.18 | 0.942 | 18 → 17 | 20 → 18.8 |

*Nota:* rutas de Dijkstra del modelo con puntos de transferencia en el centroide (escenario base). Razón = ruta C2b / ruta P0. La actividad 8 es una operación: se ajusta su distancia, que corresponde al retorno del cargador, y se conserva su tiempo. Los valores propuestos se redondean a 0.1 por registro.

Table: Tabla D2. DAP actual y DAP propuesto (distribución C2b), por actividad (valores por registro).

| N.º | Actividad | Clase | Cant. | Distancia actual (m) | Distancia propuesta (m) | Tiempo actual (s) | Tiempo propuesto (s) |
|--:|---|:-:|--:|--:|--:|--:|--:|
| 1 | Recepción de materias primas | O | 1 | 12 | 12 | 30 | 30 |
| 2 | Inspección de materias primas | I | 1 | 2 | 2 | 60 | 60 |
| 3 | Descarga de materias primas | O | 1 | 23 | 23 | 60 | 60 |
| 4 | Almacenamiento de materias | A | 1 | 2 | 2 | 60 | 60 |
| 5 | Orden al operador de mixer para la carga | O | 1 | 0 | 0 | 5 | 5 |
| 6 | Estacionamiento de mixer en zona de carga | T | 1 | 25 | 23.5 | 15 | 14.1 |
| 7 | Orden al operador de cargador frontal para el inicio | O | 1 | 0 | 0 | 5 | 5 |
| 8 | Carga de agregados con el cucharón del cargador | O | 7 | 18 | 5.9 | 120 | 120 |
| 9 | Traslado del cargador a zona de cargado | T | 7 | 18 | 5.9 | 120 | 39.5 |
| 10 | Vaciado del contenido del cucharón hacia la tolva | O | 7 | 0 | 0 | 240 | 240 |
| 11 | Encendido de revolución de cuba de mixer | O | 1 | 5 | 5 | 3 | 3 |
| 12 | Vaciado de agua y aditivo a cuba de mixer | O | 1 | 8 | 8 | 150 | 150 |
| 13 | Traslado de agregados a la cuba del mixer | T | 1 | 5 | 5 | 300 | 300 |
| 14 | Control de peso de las materias primas | I | 1 | 8 | 8 | 60 | 60 |
| 15 | Apertura de compuerta de los silos | O | 1 | 0 | 0 | 3 | 3 |
| 16 | Descarga del cemento | O | 1 | 0 | 0 | 100 | 100 |
| 17 | Cierre de compuerta de los silos | O | 1 | 0 | 0 | 3 | 3 |
| 18 | Regulación de la mezcla con agua | O | 1 | 0 | 0 | 60 | 60 |
| 19 | Traslado del ayudante de planta a oficina | T | 1 | 16 | 10.7 | 20 | 13.3 |
| 20 | Entrega de guía | O | 1 | 0 | 0 | 2 | 2 |
| 21 | Retorno hacia producción | T | 1 | 14 | 7.6 | 20 | 10.8 |
| 22 | Entrega de guía al operador de mixer | O | 1 | 0 | 0 | 2 | 2 |
| 23 | Traslado del personal de calidad con herramientas | T | 1 | 21 | 4.2 | 30 | 6 |
| 24 | Vaciado de concreto a carretilla | O | 1 | 1 | 1 | 5 | 5 |
| 25 | Verificación de asentamiento, ensayo slump | I | 1 | 1 | 1 | 60 | 60 |
| 26 | Retorno del personal de calidad al laboratorio | T | 1 | 21 | 4.2 | 30 | 6 |
| 27 | Colocación del precinto de seguridad al mixer | O | 1 | 2 | 2 | 10 | 10 |
| 28 | Señales al operador para iniciar su recorrido | O | 1 | 0 | 0 | 5 | 5 |
| 29 | Traslado a obra | T | 1 | — | — | 1200 | 1200 |
| 30 | Estacionamiento en el lugar del vaciado | T | 1 | 10 | 10 | 60 | 60 |
| 31 | Recepción de carga por el encargado de obra | O | 1 | 2 | 2 | 20 | 20 |
| 32 | Retiro del precinto de seguridad | O | 1 | 1 | 1 | 5 | 5 |
| 33 | Vaciado de concreto a carretilla | O | 1 | 1 | 1 | 5 | 5 |
| 34 | Verificación de asentamiento, ensayo slump | I | 1 | 1 | 1 | 60 | 60 |
| 35 | Orden de descarga | O | 1 | 4 | 4 | 5 | 5 |
| 36 | Descarga del producto | O | 1 | 6 | 6 | 300 | 300 |
| 37 | Limpieza de chute en obra | O | 1 | 8 | 8 | 20 | 20 |
| 38 | Retorno a planta | T | 1 | — | — | 1200 | 1200 |
| 39 | Estacionamiento del mixer en zona de lavado | T | 1 | 18 | 17 | 20 | 18.8 |
| 40 | Lavado de cuba | O | 1 | 8 | 8 | 900 | 900 |
|  | **Total con repeticiones del cargador (D-U, T-U)** |  |  | 477 | 259.8 | 8253 | 7623.5 |
|  | **Total con valores registrados (D-A, T-A)** |  |  | 261 | 189 | 5373 | 5226.5 |

*Nota:* clase O: operación; T: transporte; I: inspección; A: almacenamiento. Los valores propuestos solo cambian en los recorridos entre áreas de la Tabla D1. Las actividades 8–10 tienen cantidad 7; en los totales D-U y T-U se multiplican por siete (8–9 en distancia; 8–10 en tiempo). Las actividades 29–38 forman el ciclo externo y no cambian. Propuesto = estimación del modelo, no medición.

# Anexo E. Verificaciones realizadas

Las comprobaciones V1–V11 se ejecutan con verificaciones_BIOCRETO.py y se guardan en resultados/verificaciones.json. Documentan la verificación de la implementación y de sus cifras exportadas para los escenarios del estudio.

Table: Tabla E1. Verificaciones del programa y del manuscrito.

| Código | Comprobación | Resultado | Evidencia |
|---|---|---|---|
| V1 | Trazabilidad de conteos e intensidades temporales del DAP | cumple | TM-TU y TM-TA = tiempos de los transportes 6, 9, 13, 19, 21, 23, 26 y 39. El registro 29 aporta un movimiento interno inferido al par 3–7, sin duración propia; F-DU 1–2 = 2 × 7 = 14 movimientos; 22 movimientos en F-DU |
| V2 | 28 pares, simetría y diagonal sin autorrelaciones (M0 y MR) | cumple | Recuento M0: A = 3, E = 2, I = 2, O = 4, U = 15, X = 2 |
| V3 | T-U y T-A sin doble multiplicación; eje de distancia independiente | cumple | Par 1–2: 840 s en TM-TU (7 × 120 s, una sola multiplicación) y 120 s en TM-TA; F-DU y F-DA solo difieren en el par 1–2 (14 y 2 movimientos) y se combinan con ambos escenarios temporales |
| V4 | TCR, desempates, trazabilidad y diferencias reales entre alternativas | cumple | TCR 2 = TCR 3 = 25; C1a inicia en 2 y C1b en 3; C3a = C3b (0 celdas distintas, se informan como una); resto de pares con 525 a 1255 celdas distintas |
| V5 | Contorno, no solapamiento, totales, contigüidad y rutas según el modelo | cumple | Recomprobación independiente de celdas: P0, C1a, C2a, C2b, C3a y C3b factibles; C1b no factible |
| V6 | Adyacencia calculada solo con la geometría y con la misma regla en todas las configuraciones | cumple | La matriz X de P0 es idéntica con M0 y MR; se deriva de aristas compartidas (>= 1 arista) |
| V7 | Fórmulas IDL, escalas, signos y denominadores; comprobación manual de P0 | cumple | Ifo = 4/22; Ifs = 5/34; Ifs* = 25/74; IDL* = 0.2598; IDL original > 1 detectado en C2b (1.190) sin recorte |
| V8 | Igualdad de parámetros no sometidos a cambio y mismo ámbito en todas las configuraciones | cumple | Misma retícula (1302 celdas), mismos objetivos de celdas, misma evaluación base |
| V9 | Recalculo de L7 y de sumas del DAP exportadas | cumple | L7 recalculado desde las celdas de 5 configuraciones (tol. 0.00000051 mov·u.r.). Verificados 16 totales y subtotales del DAP por registro (tol. 0.0000001 m o s). |
| V10 | Citas numeradas por primera aparición y todas las referencias citadas | cumple | Orden de primera aparición [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21]; 21 referencias en la lista |
| V11 | Contrastes de sensibilidad desde salidas numéricas | cumple | Comparadas frecuencias, mínimo y primer puesto de C2b sobre 32 768 filas A (tol. 0.0000001 o una fila para rangos). Comprobadas 28 reconstrucciones de frente y 16 perturbaciones locales de P0. |

# Anexo F. Archivos y reproducibilidad

La versión del paquete BIOCRETO-2026-11-30-R2 contiene los parámetros en parametros_BIOCRETO.json y el entorno de referencia en requirements.txt. LEEME_BIOCRETO.md detalla el orden de ejecución, las versiones usadas en esta revisión y los archivos que sustentan cada resultado principal. El modelo principal es determinista. Las poblaciones de referencia y la sensibilidad global usan la semilla 20261117. Los programas de complementos_articulo generan las figuras principales, el resumen del DAP y las comprobaciones de rutas y referencias de P0.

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

El paquete contiene transcripciones, parámetros y recursos derivados de las fuentes del caso. Los originales del plan, el DOP, el Excel del DAP y el mapa de riesgos se describen en el Anexo A. La Figura A2 reproduce el diagrama incluido en el plan.
