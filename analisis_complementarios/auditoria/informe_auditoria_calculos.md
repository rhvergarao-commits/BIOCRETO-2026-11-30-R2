# Auditoría independiente de fórmulas y cálculos: artículo BIOCRETO

> Informe histórico. R1 corrige el cómputo de segmentos dentro del patio. La auditoría vigente de las salidas se encuentra en salida/comprobaciones.csv. Los cotejos con fuentes externas corresponden a la auditoría original.

Revisión del análisis cuantitativo de `salida_BIOCRETO/` (versión del 17/11/2026, 07:33). No se modificó nada dentro de `salida_BIOCRETO/`: todo se hizo sobre copias. El código de comprobación y sus salidas están en esta carpeta.

## 1. Resultado en una frase

La aritmética es correcta y coherente en todas partes, pero tres afirmaciones de resultados no resisten un cambio razonable de definición (punto de transferencia, regla de adyacencia) y una frase de la Discusión contradice los propios datos. Ninguna corrección exige rehacer el modelo; sí exige reformular cifras y añadir dos sensibilidades.

## 2. Qué se comprobó y cómo

| Comprobación | Método | Resultado |
|---|---|---|
| Reproducibilidad | Reejecución de `modelo_corelap_BIOCRETO.py` con las versiones de `requirements.txt` | Salidas idénticas byte a byte |
| DAP, matriz, TCR, secuencia CORELAP, geometría, adyacencias, Ifo, Ifs, Ifs\*, IDL, IDL\*, rutas, carga–distancia, restricciones H2–H9, sensibilidad (Tablas 7–11, Anexos A–C, texto de 3.1–3.5) | Código propio (`auditoria_independiente.py`) que no importa el modelo: DAP leído del encargo y del Excel original; celdas por *ray casting* propio; adyacencias y Dijkstra reimplementados con SciPy; las 1260 filas de sensibilidad de evaluación recalculadas | **255 comprobaciones, 0 discrepancias** (`salida/comprobaciones.csv`) |
| DAP del encargo frente al Excel original (D20:F59) | Lectura celda a celda | Coinciden los 40 registros; los «-» de 29 y 38 se tratan como no registrados |
| Excel de la base de datos | Recalculado con LibreOffice y comparado con los valores guardados | 3588 fórmulas; 0 diferencias. Las 4 celdas vacías (M/N de los registros 29 y 38) son vacías a propósito |
| Manuscrito: md, docx y pdf | 31 cifras clave contadas en los tres formatos | Mismo número de apariciones en los tres |
| Fórmulas de Pérez Gosende | Lectura del PDF editorial (periodicos.fgv.br) | Ver hallazgo M2 |

Las cifras ya correctas no se repiten aquí: el detalle de cada una está en `salida/comprobaciones.csv`.

## 3. Hallazgos

Gravedad: **Alta** cambia una cifra o afirmación principal; **Media** afecta la interpretación o lo que un revisor exigiría; **Baja** precisión o redacción.

### A1. La reducción de carga–distancia vehicular depende de usar centroides (Alta)

**Dónde.** Sección 2.7 (último párrafo: «puntos de transferencia (la celda de cada área más cercana a su centroide)»); 2.9; Tabla 10 (filas LDveh); 3.4 (segundo párrafo); 3.5 (línea «C2 redujo la carga–distancia vehicular en las 28 reconstrucciones»); Resumen («56.7 % menos carga–distancia vehicular»); Conclusiones (cuarto objetivo); Discusión (párrafos 4 y 7).

**Problema.** El área 1 ocupa el 20 % de la planta. Medir el viaje del cargador entre los centroides de 1 y 2 equivale a suponer que carga en el centro del acopio. En P0 las celdas de 1 y 2 están a solo **8.5 u.r.** por la ruta vehicular (7.9 u.r. en línea recta), pero la distancia entre centroides es **67.1 u.r.** Como el término del cargador pesa el 83 % de LDveh en P0, la mejora de C2b procede sobre todo de esa convención. Con el frente más cercano (ruta mínima entre cualquier celda de 1 y cualquiera de 2, y del acceso a la celda más cercana de 3):

| Escenario base | P0 | C1a | C2a | C2b | C3 |
|---|--:|--:|--:|--:|--:|
| d(1,2), centroide / frente (u.r.) | 67.07 / 8.54 | 21.64 / 2.50 | 21.21 / 2.50 | 22.07 / 2.50 | 67.07 / 8.54 |
| d(acceso,3), centroide / frente (u.r.) | 63.89 / 47.25 | 32.50 / 18.54 | 122.60 / 103.03 | 60.18 / 45.61 | 107.43 / 87.86 |
| ΔLDveh D-U, centroide (publicado) | — | −64.6 % | −41.2 % | **−56.7 %** | +11.6 % |
| ΔLDveh D-U, frente | — | −65.3 % | **+31.7 %** | **−34.2 %** | +46.6 % |
| ΔLDveh D-A, centroide (publicado) | — | −56.8 % | +25.9 % | −31.0 % | +40.1 % |
| ΔLDveh D-A, frente | — | −61.8 % | +97.8 % | **−10.7 %** | +76.7 % |

En las 28 reconstrucciones, con frente: C2b reduce LDveh D-U en 21 de 28 (mediana −27.3 %, rango −55.2 % a +56.2 %); C2a en 18 de 28 (mediana −26.3 %); C3 la aumenta en las 28 (mediana +61.7 %). Con D-A y frente, C2b reduce solo en 17 de 28 (mediana −1.8 %).

Además, las distancias del DAP no son compatibles con la geometría de P0: la razón u.r./m implícita va de 2.56 (mixer, 25 m) a 3.73 (cargador, 18 m) y a cerca de 5 (recorridos peatonales). En el DAP el viaje del cargador es más corto que la entrada del mixer; en P0 con centroides es más largo.

**Corrección propuesta.**
1. Mantener el centroide como definición base, pero informar el frente más cercano como sensibilidad (tabla anterior; archivo `salida/ldveh_centroide_vs_frente.csv`).
2. Resumen y Conclusiones: sustituir «56.7 % menos carga–distancia vehicular» por «entre 11 % y 57 % menos de carga–distancia vehicular según el punto de transferencia y la interpretación de distancias».
3. Sección 3.5: «C2b redujo la carga–distancia vehicular en las 28 reconstrucciones con puntos de transferencia en el centroide y en 21 de 28 con el frente más cercano; C3 la aumentó en todos los casos».
4. Discusión: clasificar como **exploratoria** la mejora vehicular de C2 (C2a no la tiene con frente) y añadir que, con el frente más cercano, acopio y tolva ya están a menos de 9 u.r. en P0. Por tanto, la ventaja productiva de reubicar el núcleo es menor de lo que sugiere 67.07 u.r.
5. Sección 4, primer párrafo: matizar que «la separación entre acopio y tolva … obliga a 67.07 u.r. de recorrido por viaje» depende de suponer carga desde el centroide del acopio.

### A2. La frase «robusto… en todos los escenarios» es falsa para C2 (Alta)

**Dónde.** Discusión, penúltimo párrafo: «Es **robusto** que las alternativas construidas con el área 7 residual (C2a, C2b y C3) mejoran el IDL\* y retiran del patio los recorridos peatonales operativos del modelo en todos los escenarios evaluados».

**Datos** (`sensibilidad_construccion.csv`): C2a y C2b tienen L7 > 0 en 2 de 28 reconstrucciones (máximo 8.49 mov·u.r., hasta 2 entradas al patio). En 4 de 28, una o dos rutas de evacuación de C2 cruzan el patio, y en 8 de 28 lo hacen en C3. La parte del IDL\* sí es correcta: C2a, C2b y C3 superan a P0 en 28 de 28 y 180 de 180.

**Corrección.** «Es robusto que C2a, C2b y C3 mejoran el IDL\* en todos los escenarios evaluados y que retiran del patio los recorridos peatonales operativos en el escenario base y en la mayoría de las reconstrucciones (26 de 28 para C2; 28 de 28 para C3)». En 3.5, cambiar también «0 u.r.» por «0 mov·u.r.» y añadir el máximo.

### A3. El IDL premia lo que CORELAP construye, así que no es evidencia independiente (Media-alta)

**Dónde.** 2.9, 3.4, 3.5, Discusión (párrafos 2 y 7), Resumen («superaron al estado de partida en 180 escenarios…»).

**Problema.** Ifs usa la misma matriz M0 que el puntaje de colocación de CORELAP. Ifo concentra el 64 % de su peso (14 de 22 movimientos) en el par 1–2, que es una relación A de M0 y la segunda colocación de toda variante C1/C2. Que una salida de CORELAP supere a P0 en IDL\* es, en gran parte, una consecuencia del diseño y no un hallazgo. Los 180 escenarios de evaluación varían α, R, T, M y la regla de adyacencia sobre **distribuciones fijas**: prueban la estabilidad de la evaluación, no la de la solución. El prompt maestro (11.5) pedía un indicador «independiente del puntaje empleado para construir la solución». Ese papel lo cumple LDveh, que es justamente el indicador sensible a A1. El dueño del manuscrito ya añadió una nota sobre el número de contactos (sección 4); esta observación es distinta y la complementa.

**Corrección.** (a) Añadir en 2.9 una oración: «Ifs comparte la matriz M0 con el puntaje de colocación de CORELAP y Ifo se concentra en el par 1–2; por ello la mejora del IDL\* de las alternativas es en parte esperable por construcción, y la comparación independiente descansa en los indicadores de rutas». (b) En la Discusión, presentar los 180/180 como estabilidad de la evaluación. (c) Opcional (hilo de análisis cuantitativo): un *benchmark* de distribuciones factibles aleatorias con las mismas huellas, para situar el IDL\* de cada alternativa en un percentil.

### A4. La ausencia de relaciones X en C2b depende de no contar el contacto en esquina (Media)

**Dónde.** 2.6 (regla de adyacencia), Tabla 10, 3.4, Resumen y Conclusiones («ninguna relación X adyacente»).

**Datos** (`salida/adyacencia_tolerancia.txt`). Una regla con tolerancia, en la que dos áreas son adyacentes si alguna pareja de celdas está a una distancia de centros menor o igual que la tolerancia, da:

| Tolerancia (u.r.) | P0 | C1a | C2a | C2b | C3 |
|---|---|---|---|---|---|
| 2.5 (= regla del artículo) | 0.260; A1 X2 | 0.666; A3 X2 | 0.795; A3 X2 | 0.928; A3 **X0** | 0.524; A2 X1 |
| 3.6 (incluye contacto en esquina) | 0.260; A1 X2 | 0.666; A3 X2 | 0.795; A3 X2 | 0.896; A3 **X1** | 0.524; A2 X1 |
| 10 (separación por un pasillo de unas 3 celdas) | **0.646**; A2 X2 | 0.806; A3 X2 | 0.851; A3 X2 | 0.896; A3 X1 | **0.865**; A3 X2 |

Pérez Gosende define X_ij = 1 cuando hay frontera «física (un pasillo, una pared, etc.) o imaginaria». Con una lectura que admite pasillos, P0 ya satisface 1–2 y la brecha P0–alternativas se reduce a la mitad. La regla del artículo es defendible y uniforme, pero el resultado «X = 0» de C2b procede de un contacto en esquina que esa regla no cuenta.

**Corrección.** Añadir esta sensibilidad, al menos la fila de 3.6 u.r., en 3.5 o en un anexo. En el Resumen: «ninguna relación X con frontera compartida (una al contar el contacto en esquina)». En 2.6: una oración que distinga la regla adoptada de la definición más amplia de Pérez Gosende.

### M1. La normalización cambia el peso efectivo de α (Media)

**Dónde.** 2.9 (definición de Ifs\*) y Discusión (párrafo 5: «La normalización Ifs\* conserva el orden dentro de una misma matriz»).

**Datos.** Ifs\* es una transformación lineal creciente de S. Por eso conserva el orden de **Ifs**, y el dueño ya añadió la condición ΣR > 0. No conserva el orden de **IDL**: con α = 0.5, una unidad de S aporta 0.5/34 = 0.0147 al IDL original y 0.5/74 = 0.0068 al IDL\*, una razón de 0.46. En los 180 escenarios, el orden de las cinco configuraciones por IDL original coincide con el de IDL\* en **140 de 180**. P0 es última en los 180 con ambos índices.

**Corrección.** En la Discusión, «conserva el orden de Ifs dentro de una misma matriz; como cambia la amplitud de la componente cualitativa (de 213.6 a 100 puntos con M0), el orden por IDL coincide con el del IDL original en 140 de 180 escenarios, y P0 queda último en todos».

### M2. La división entre 100 del IDL es una adaptación (Media-baja)

**Dónde.** 2.9, ecuación del IDL.

**Fuente** (PDF editorial de Pérez Gosende, 2016, leído para esta auditoría). La ecuación (1) es IDL = α·Ifo + (1 − α)·Ifs, sin dividir entre 100. Ifo e Ifs se multiplican por 100, pero el texto dice que el IDL toma valores «entre cero y uno», y el caso numérico informa IDL = 46.72. La fuente es internamente inconsistente. Tampoco discute R negativos en el denominador (coincide con el hilo de respaldo científico, H12/tabla 3). Las sumas son sobre j > i y T_ij = t_ij + t_ji.

**Corrección.** En 2.9: «Se dividió entre 100 para expresar el IDL en [0, 1], como indica el texto de la fuente, cuya ecuación (1) omite ese factor». Coordinar con el hallazgo H1 del informe de respaldo (Ifs\* como eficiencia de adyacencia publicada).

### B1. Las intensidades por tiempo omiten la actividad 8 (Baja)

**Dónde.** Tabla 6 y nota.

F-DU cuenta 14 movimientos 1–2 (actividades 8 y 9, ida y retorno), pero TM-TU usa solo el tiempo de la 9 (840 s) y no el de la 8 (otros 840 s), aunque ambas registran 18 m. Con la 8 incluida (TM 1–2 = 1680 s en T-U y 240 s en T-A), el IDL\* base queda así: P0 0.300 → 0.248; C3 0.528 → 0.463 (T-U) y 0.739 → 0.672 (T-A); C2b 0.957 → 0.964. El orden no cambia. **Corrección:** justificar en la nota de la Tabla 6 por qué la 8 es operación y no transporte, o incluirla. Las cifras están en `salida/analisis_adicionales.json` (clave `IDLnorm_TM_con_act8`).

### B2. La regla de selección no es la de CORELAP clásico (Baja)

**Dónde.** 2.8, paso 1, y Tabla 8.

El código busca relaciones recorriendo las áreas colocadas por orden de entrada y toma la primera que tiene candidata (`modelo_corelap_BIOCRETO.py`, líneas 461–469). En la descripción clásica se elige, entre **todas** las candidatas con la relación más fuerte respecto de cualquier área colocada, la de mayor TCR. Se reejecutó el escenario base con la regla clásica (`corelap_regla_clasica.py`): solo cambia la secuencia de C1b (3, 2, 1, **7, 4**, … en vez de 3, 2, 1, **4, 7**, …). C1b sigue siendo no factible y ninguna cifra publicada cambia. **Corrección:** describir la regla como variante de implementación (lo pide también el hallazgo H3 del informe de respaldo) o adoptar la clásica y corregir la fila C1b de la Tabla 8.

### B3. La penalización peatonal sí puede someterse a sensibilidad (Baja, mejora)

**Dónde.** Sección 6: «La penalización peatonal del área 7 se fijó en 2 y no se sometió a sensibilidad».

Con penalizaciones de 1, 1.5, 2, 3 y 5, C2a, C2b y C3 no cambian (LDped, L7 = 0, 0 entradas y 0 rutas de evacuación por el patio). En P0, L7 va de 169.51 (penalización 1) a 52.07 mov·u.r. (penalización 5), con 4 entradas en todos los casos. C1a va de 22.50 a 12.07. **Corrección:** sustituir la limitación por este resultado (`salida/analisis_adicionales.json`, clave `penalizacion_peatonal`).

### B4. Unidades y redacción (Baja)

- 3.5, último párrafo: «0 u.r. para C2 y C3, frente a 83.18 mov·u.r. en P0» → «0 mov·u.r.».
- Tabla 6: el par 2–3 (faja) se cuenta como «1 movimiento». Una faja no hace viajes. Basta con declarar que es un flujo unitario por pedido.
- Las cotas de Ifs\* (S_max, S_min) son teóricas. El grafo de los 11 pares positivos de M0 es plano, así que S_max es alcanzable en principio, aunque no necesariamente con estas huellas. Conviene decirlo en una oración al definir Ifs\*.

## 4. Lo que está bien y puede afirmarse sin cambios

- Los 40 registros del DAP y todas las sumas T-U/T-A y D-U/D-A.
- La matriz M0 (28 pares, simetría, recuentos) y los TCR (20, 25, 25, 18, 20, 16, 19, 17). Las secuencias de la Tabla 8 coinciden con el registro de construcción.
- Contorno, área de 8134.61 u.r.², 1302 celdas (8137.5 u.r.² en celdas; diferencia de 0.04 %), y celdas por área con el método del mayor residuo.
- Las 6 matrices de frontera, las listas del Anexo C y todas las cifras de la Tabla 10 y de la Tabla 11. Las 1260 filas de sensibilidad de evaluación coinciden con un error máximo de 1e-6.
- Restricciones H2–H9 de las seis configuraciones; C1b no factible; C3a = C3b; celdas que cambian respecto de P0 (1133, 1108, 1154, 525).
- La comprobación manual del IDL de P0 (4/22; 5/34; 25/74; 0.2598) y el rango posible del Ifs original con M0 (−58.8 % a 158.8 %).
- Las cifras de md, docx y pdf son iguales entre sí.

## 5. Archivos de esta carpeta

| Archivo | Qué hace |
|---|---|
| `auditoria_independiente.py` | Recalcula todo sin importar el modelo. Uso: `python auditoria_independiente.py <salida_BIOCRETO> <prompt_maestro.md> "<Formato_DAP_y_DOP (1).xlsx>" <carpeta_salida>` |
| `ldveh_frente.py` | Carga–distancia con centroide frente al frente más cercano en las 28 reconstrucciones. Se ejecuta desde una **copia** de `salida_BIOCRETO` |
| `adyacencia_tolerancia.py` | IDL\* con adyacencia tolerante. Uso: `python adyacencia_tolerancia.py <salida_BIOCRETO>` |
| `corelap_regla_clasica.py` | Escenario base con la regla de selección clásica. Se ejecuta desde una **copia** de `salida_BIOCRETO` |
| `salida/comprobaciones.csv` | Las 241 comprobaciones con valor documentado y recalculado |
| `salida/analisis_adicionales.json` | Descomposición de LDveh, escala implícita, extremos de la sensibilidad de construcción, penalización peatonal, intensidad con la actividad 8, concordancia de orden IDL/IDL\*, índice de forma |
| `salida/ldveh_centroide_vs_frente.csv` | Datos del hallazgo A1 |
| `salida/adyacencia_tolerancia.txt` | Datos del hallazgo A4 |

Entorno: Python 3.13.18, NumPy 2.5.3, SciPy 1.18.1, pandas 3.0.5, NetworkX y LibreOffice 24 para el recálculo del Excel.
