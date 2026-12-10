# Refuerzo cuantitativo del artículo BIOCRETO

> Documento de una fase previa. Consulte el manuscrito y las salidas de BIOCRETO-2026-11-30-R1 para los resultados y la interpretación vigentes.

Análisis adicionales para dar más peso cuantitativo al artículo *Optimization of the Facility Layout Problem (FLP) via Constructive Algorithms in Python: A Case Study at BIOCRETO S.A.C.* Todo se calculó sobre copias del modelo entregado. No se modificó nada en `salida_BIOCRETO/` ni se añadió ningún dato de planta: los análisis usan los mismos 40 registros, la misma matriz M0, el mismo contorno y las mismas restricciones H1–H9. Las poblaciones y muestreos son experimentos computacionales sobre los supuestos del modelo; no aumentan el número de pedidos observados.

## 0. Resultado en breve

1. **Posición frente a poblaciones de referencia (A2).** En el escenario base, P0 queda en el percentil 2.1 del IDL\* de 1756 distribuciones factibles generadas al azar con las mismas huellas y restricciones, y por debajo de las 2148 distribuciones factibles que CORELAP produce con cualquiera de los 5040 órdenes de selección posibles. C2b queda en el percentil 99.0 de la población aleatoria y en el 96.0 de la enumeración exhaustiva; C3 supera a las 1000 distribuciones aleatorias con el núcleo fijo y ocupa el segundo lugar entre las 22 que CORELAP genera con ese anclaje.
2. **C2b no es el máximo del IDL\* (A2–A3).** La enumeración de los 5040 órdenes encuentra distribuciones con IDL\* = 0.986 (22 órdenes). C2b (0.928) ocupa el puesto 82 de 2148. Pero en el plano IDL\*–carga–distancia vehicular C2b está casi en la frontera de Pareto: solo 5 de 5372 distribuciones factibles lo dominan en IDL\*, LDveh, LDped y distancia del punto de encuentro al acceso a la vez.
3. **Esa mejora no se sostiene fuera del escenario base (A5).** La mejor de esas cinco (C2e, orden 4-2-5-3-6-8-1) es factible en solo 22 de 28 reconstrucciones y queda por debajo de P0 en 2. C2b, con el orden que dicta la regla de CORELAP, es factible en 28 de 28 y supera a P0 en todas. La selección del artículo resulta, por tanto, más defendible por robustez que por máximo del índice.
4. **El IDL\* no es solo autorreferencial (A3).** En las poblaciones, el IDL\* está correlacionado negativamente con la carga–distancia vehicular, un indicador que no interviene en la construcción (ρ de Spearman entre −0.55 y −0.72 en las poblaciones aleatorias), pero no con la distancia de evacuación (ρ entre 0.07 y 0.15). Responde en parte a la objeción A3 de la auditoría.
5. **Sensibilidad global (A4).** Con 32 768 escenarios que varían a la vez α, la escala R, las intensidades, la regla de adyacencia y una perturbación aleatoria de la matriz M0, C2b supera a P0 en el 100 % (mejora mínima 0.139), es primera en el 97.1 % y P0 es última en el 96.5 %. Las intensidades T explican casi la mitad de la varianza de la mejora de C2b (índice total 0.48); la perturbación de M0, solo el 11 %. La concordancia de los ordenamientos es alta (W de Kendall 0.90 en la rejilla de 180 escenarios del artículo).
6. **Formulación formal (A1).** Se entrega el problema escrito como optimización discreta, con el tamaño del espacio de búsqueda (~10^1007 asignaciones) y la parte que explora CORELAP.

Las cifras del artículo no cambian. Lo que cambia es que el lector puede situar cada resultado frente a una referencia y ver qué supuesto lo mueve.

## 1. Qué tenía ya el artículo

El artículo ya incluye una rejilla de sensibilidad de evaluación (180 combinaciones discretas sobre distribuciones fijas), 28 reconstrucciones geométricas, verificación del programa y la comprobación manual del IDL de P0. La auditoría paralela (`../auditoria_calculos/`) reproduce todas las cifras y añade dos sensibilidades: punto de transferencia (centroide frente a frente más cercano) y regla de adyacencia con tolerancia. Para no duplicar, este informe no repite esos análisis. Usa la distancia «de frente» como métrica complementaria y responde a dos objeciones de la auditoría: la A3 (el IDL premia lo que CORELAP construye) y la sugerencia de un *benchmark* aleatorio. El informe de respaldo científico (`../respaldo_cientifico/`, hallazgo H1) muestra que Ifs\* es la eficiencia de adyacencia publicada; la formulación de A1 lo respeta.

| Análisis | Qué le faltaba al artículo | Sección donde iría |
|---|---|---|
| A1 Formulación | Problema escrito en prosa; no se cuantifica el espacio de búsqueda | 2.8 (nuevo 2.8.1) o Anexo B |
| A2 Poblaciones de referencia | Solo se compara con P0; no hay referencia de qué es un IDL\* «alto» | 2.10 (método), 3.4 (resultado) |
| A3 Pareto y concordancia | Criterio lexicográfico sin ver compensaciones; IDL\* no contrastado con métricas independientes | 3.4 y Discusión |
| A4 Sensibilidad global | Rejilla de un factor a la vez sin descomposición de la varianza ni probabilidades de rango | 2.10 y 3.5 |
| A5 Robustez de secuencias | No se prueba si una secuencia mejor en el caso base lo sigue siendo | 3.5 y Discusión |

---

## A1. Formulación matemática del problema y de las métricas

**Qué aporta.** Un revisor de una revista de investigación de operaciones o de ingeniería industrial espera ver el problema escrito como optimización discreta. Así queda claro qué explora CORELAP, qué queda fuera y por qué no puede afirmarse un óptimo global. No cambia ningún resultado.

**Dónde va.** Nuevo apartado «2.8.1 Formulación del problema», antes de la descripción de CORELAP, o en el Anexo B. Las ecuaciones sustituyen la definición verbal de adyacencia e indicadores de 2.6, 2.7 y 2.9.

**Texto propuesto.**

> Sea $N=\{1,\dots,8\}$ el conjunto de áreas aprobadas y $P=\{(i,j)\in N^2 : i<j\}$ el de sus 28 pares. La planta se representa con el grafo de retícula $G=(C,E)$: sus vértices $C$ son las $|C|=1302$ celdas de lado $h=2.5$ u.r. cuyo centro queda dentro del contorno, y sus aristas $E$ unen celdas que comparten un lado. Una distribución es una función de asignación $\ell: C\to N$ que cumple
>
> $$|\ell^{-1}(a)| = n_a \quad\text{y}\quad G[\ell^{-1}(a)]\ \text{es conexo},\qquad \forall a\in N, \tag{1}$$
>
> donde $n_a$ es el número de celdas del área $a$, obtenido por el método del mayor residuo a partir de las participaciones relativas. La longitud de frontera entre dos áreas es
>
> $$b_{ij}(\ell)=\bigl|\{\{c,d\}\in E : \{\ell(c),\ell(d)\}=\{i,j\}\}\bigr|, \tag{2}$$
>
> y la adyacencia binaria es $X_{ij}(\ell)=\mathbb{1}[\,b_{ij}(\ell)\ge k\,]$, con $k=1$ arista en el caso base y $k=2$ en la sensibilidad. Las restricciones funcionales son $\ell(c_{acc})=7$ (H4); $b_{17}\ge k$ y $b_{37}\ge k$ (H5); $b_{23}\ge k$ (H6), y, para H7–H9, la existencia de un camino en el subgrafo inducido por las celdas permitidas a cada tipo de ruta. Con $T_{ij}\ge 0$ la intensidad del par y $R_{ij}$ su peso cualitativo,
>
> $$I_{fo}(\ell)=100\,\frac{\sum_{P}T_{ij}X_{ij}}{\sum_{P}T_{ij}},\qquad I_{fs}^{*}(\ell)=100\,\frac{\sum_{P}R_{ij}X_{ij}-S^{-}}{S^{+}-S^{-}},\qquad S^{+}=\sum_{P:\,R_{ij}>0}R_{ij},\quad S^{-}=\sum_{P:\,R_{ij}<0}R_{ij}, \tag{3}$$
>
> $$IDL^{*}(\ell)=\frac{\alpha\, I_{fo}(\ell)+(1-\alpha)\, I_{fs}^{*}(\ell)}{100}\in[0,1]. \tag{4}$$
>
> El problema que aborda el estudio es
>
> $$\max_{\ell\in\mathcal{L}}\ IDL^{*}(\ell),\qquad \mathcal{L}=\{\ell : (1)\ \text{y H1–H9}\}, \tag{5}$$
>
> y cada solución se evalúa además con indicadores que no intervienen en la construcción: la carga–distancia vehicular sobre rutas modeladas
>
> $$LD_{veh}(\ell)=\sum_{r\in V} f_r\, L_r(\ell), \tag{6}$$
>
> donde $L_r$ es la longitud de la ruta de Dijkstra $r$ entre puntos de transferencia y $f_r$ su frecuencia por pedido; su variante «de frente», con la pareja de celdas más próxima como punto de transferencia y distancia euclidiana,
>
> $$LD^{F}_{veh}(\ell)=3\min_{c\in\ell^{-1}(3)}\lVert x_c-x_{acc}\rVert+14\min_{c\in\ell^{-1}(1),\ d\in\ell^{-1}(2)}\lVert x_c-x_d\rVert; \tag{7}$$
>
> la carga–distancia peatonal $LD_{ped}$, definida como (6) sobre las rutas peatonales, y la carga–distancia entre centroides $TD(\ell)=\sum_P T_{ij}\lVert\bar x_i-\bar x_j\rVert$.
>
> El problema (5) es una partición de un grafo con capacidades, conexión y objetivo dependiente de pares de áreas, de la misma familia combinatoria que las formulaciones discretas del FLP [1–3]. Aun sin exigir conexión, el número de asignaciones posibles es el coeficiente multinomial $1302!/\prod_{a} n_a! \approx 10^{1007}$. CORELAP explora una parte mínima de ese espacio: fija un orden de selección, a lo sumo $7! = 5040$ órdenes con el área 7 residual y $8! = 40\,320$ con el área 7 como bloque, y para cada orden produce una única colocación determinista. Por eso el estudio informa la mejor solución factible encontrada y no un óptimo de (5).

**Notas para el dueño del artículo.** (a) $I_{fs}^{*}$ coincide con la eficiencia de adyacencia con relaciones de signo mixto (hallazgo H1 del informe de respaldo); la ecuación (3) puede citarse así. (b) Las cotas $S^{\pm}$ son teóricas: el grafo de todos los pares con $R_{ij}>0$ o $T_{ij}>0$ es plano, de modo que la topología no excluye $IDL^{*}=1$. La población A2 contiene, de hecho, una distribución factible con $IDL^{*}=1.000$ (orden en bloque 4-2-5-6-3-8-1-7), así que la cota es alcanzable con estas huellas. (c) El cálculo está en `codigo/a1_espacio_busqueda.py`.

---

## A2. Poblaciones de referencia: ¿qué tan bueno es cada resultado?

**Qué aporta.** Un IDL\* de 0.928 no dice nada sin una referencia. Este análisis genera, con el mismo programa, las mismas huellas, la misma retícula y las mismas restricciones de construcción, cinco poblaciones de distribuciones. Luego sitúa P0 y cada alternativa en percentiles. Responde a la sugerencia (c) del hallazgo A3 de la auditoría y separa el efecto de las dos reglas de CORELAP: el orden de selección y la colocación por puntaje.

**Diseño.**

| Población | Construcción | Tamaño | Factibles distintas |
|---|---|--:|--:|
| ENUM_RES | Los 5040 órdenes posibles (7!) con área 7 residual; colocación por puntaje PR de CORELAP | 5040 | 2148 |
| ENUM_ANC | Los 24 órdenes (4!) con núcleo 1-2-3 fijo; colocación por PR | 24 | 22 |
| AZAR_RES | Orden aleatorio y colocación válida aleatoria (sin puntaje), área 7 residual | 3000 | 1756 |
| AZAR_ANC | Igual que AZAR_RES, con núcleo 1-2-3 fijo | 1000 | 1000 |
| MUES_BLK | Muestra aleatoria de 3000 de los 8! órdenes con área 7 como bloque (familia C1); colocación por PR | 3000 | 446 |

Todas se evaluaron en el escenario base del artículo (M0, PG10, F-DU, α = 0.5, adyacencia ≥ 1 arista) y se comprobaron H1–H9. La semilla es fija (20261117). Antes de usarlo, se verificó que el constructor generalizado reproduce celda a celda P0, C1a, C2a, C2b y C3 cuando recibe el orden de CORELAP (`codigo/nucleo.py`, función `verificar`).

**Percentil.** Para un indicador $m$ y una población factible $\{\ell_1,\dots,\ell_n\}$ se define el percentil de la configuración $\ell^{\circ}$ como

$$\pi(\ell^{\circ}) = 100\,\frac{\#\{s : m(\ell_s) \prec m(\ell^{\circ})\} + \tfrac12\,\#\{s : m(\ell_s)=m(\ell^{\circ})\}}{n},$$

donde $\prec$ significa «peor que» (menor IDL\* o mayor carga–distancia). Un percentil de 99 indica que la configuración es mejor que el 99 % de la población.

**Resultados (Tabla R1, Figura R1).**

Tabla R1. Percentil de cada configuración en el escenario base. Población factible y sin duplicados; mayor es mejor en todas las columnas.

| Configuración | Población de referencia | IDL\* | LDveh (rutas) | LDveh de frente | LDped | Dist. 8–acceso |
|---|---|--:|--:|--:|--:|--:|
| P0 | AZAR_RES (n = 1756) | 2.1 | 33.7 | 33.8 | 6.6 | 89.2 |
| P0 | ENUM_RES (n = 2148) | 0.0 | 17.6 | 17.3 | 2.7 | 90.5 |
| C1a | MUES_BLK (n = 446) | 43.0 | 97.2 | 91.7 | 66.4 | 34.9 |
| C2a | ENUM_RES | 47.3 | 67.1 | 88.9 | 89.3 | 58.1 |
| C2b | AZAR_RES | 99.0 | 96.0 | 74.0 | 79.2 | 3.9 |
| C2b | ENUM_RES | 96.0 | 87.7 | 62.2 | 56.9 | 4.6 |
| C3 | AZAR_ANC (n = 1000) | 100.0 | 70.6 | 50.0 | 96.4 | 99.9 |
| C3 | ENUM_ANC (n = 22) | 90.9 | 38.6 | 50.0 | 81.8 | 97.7 |

Nota: con el núcleo fijo, la distancia de frente acceso–3 y 1–2 no cambia, por lo que todas las distribuciones del grupo empatan (percentil 50). Fuente: `resultados/a3_percentiles.csv`.

Lectura:

- **P0 es una distribución relacionalmente pobre, no un punto de comparación elegido a conveniencia.** Está por debajo del 98 % de las distribuciones aleatorias que respetan las mismas huellas y restricciones. En carga–distancia vehicular está en el tercio inferior, y en carga–distancia entre centroides, en el percentil 1.1. Su único punto fuerte es la cercanía del punto de encuentro al acceso (percentil 89–91).
- **C2b está en el 1 % superior de la población aleatoria y en el 4 % superior de la enumeración.** Su punto débil también se cuantifica: la distancia del punto de encuentro al acceso está en el percentil 4.
- **C3 es la mejor de las 1000 distribuciones aleatorias con el núcleo fijo**, y la segunda de las 22 que CORELAP puede generar con ese anclaje (la primera alcanza 0.578).
- **El orden de selección de CORELAP no maximiza el IDL\*.** C2a (orden por menor número) queda en la mediana de los 5040 órdenes (percentil 47). El máximo, 0.986, se alcanza con 22 órdenes distintos, y 160 distribuciones de la enumeración satisfacen las tres A sin ninguna X adyacente.

**Valor de las reglas de CORELAP.** Comparando la colocación por puntaje (ENUM) con la colocación aleatoria (AZAR) mediante el delta de Cliff, $\delta = P(a>b) - P(a<b)$ [N4], usado aquí como tamaño de efecto descriptivo entre dos poblaciones computacionales, con intervalo bootstrap del 95 %:

| Métrica (orientada: positivo = mejor con PR) | Área 7 residual: δ [IC 95 %] | Núcleo fijo: δ [IC 95 %] |
|---|--:|--:|
| IDL\* | 0.54 [0.52; 0.57] | 0.83 [0.73; 0.92] |
| LDveh (rutas) | 0.28 [0.25; 0.31] | 0.40 [0.20; 0.58] |
| LDveh de frente | 0.23 [0.19; 0.26] | 0 (no cambia) |
| LDped | 0.28 [0.25; 0.32] | 0.58 [0.44; 0.71] |
| Distancia 8–acceso | −0.26 [−0.29; −0.23] | 0.08 [−0.14; 0.34] |

La colocación por puntaje mejora el IDL\*, que es lo que optimiza. También mejora, con efectos más pequeños, las carga–distancias vehicular y peatonal, que no optimiza. Con el área 7 residual, en cambio, empeora la distancia de evacuación al acceso.

**Texto propuesto para 2.10 (método).**

> Para situar los resultados se generaron, con el mismo programa, huellas y restricciones, cinco poblaciones de referencia: la enumeración exhaustiva de los 5040 órdenes de selección posibles con el área 7 residual y de los 24 órdenes con el núcleo fijo; dos poblaciones nulas de 3000 y 1000 distribuciones con orden y colocación aleatorios, y una muestra de 3000 de los 40 320 órdenes con el área 7 como bloque. Cada configuración se expresó como percentil de la población factible y sin duplicados de su misma familia. El efecto de la regla de colocación se resumió con el delta de Cliff [N4]. Estas poblaciones describen el espacio de soluciones del modelo y no constituyen una muestra de la planta.

**Texto propuesto para 3.4 (resultado, después de la Tabla 10).**

> Frente a 1756 distribuciones factibles construidas al azar con las mismas huellas y restricciones, P0 se situó en el percentil 2.1 del IDL\* y C2b en el 99.0 (Figura R1a). Entre las 2148 distribuciones distintas que CORELAP genera con cualquiera de los 5040 órdenes de selección, C2b ocupó el percentil 96.0 y C2a el 47.3; el máximo alcanzado fue 0.986. Con el núcleo productivo fijo, C3 superó a las 1000 distribuciones aleatorias y fue la segunda de las 22 que permite CORELAP (Figura R1b). La regla de colocación por puntaje elevó el IDL\* respecto de la colocación aleatoria (δ de Cliff = 0.54) y, en menor medida, redujo la carga–distancia vehicular (δ = 0.28) y peatonal (δ = 0.28), indicadores que no intervienen en la construcción.

**Figura R1.** `figuras/figR1_poblacion_referencia_IDL.(svg|pdf|png)`. Pie propuesto: «Distribución acumulada del IDL\* (escenario base) en las poblaciones de referencia. (a) Área 7 residual: colocación aleatoria (gris) y CORELAP con los 5040 órdenes de selección (azul). (b) Núcleo 1-2-3 fijo. Las líneas verticales señalan P0 y las alternativas. Experimento computacional sobre la representación relativa.»

---

## A3. Compensaciones entre objetivos (Pareto) y alineación del IDL\* con métricas independientes

**Qué aporta.** El criterio lexicográfico del artículo (X, luego A, IDL\*, LDveh y L7) es correcto, pero oculta compensaciones. Este análisis examina dos cosas: si alguna distribución factible es mejor que las alternativas en todos los objetivos a la vez, y si un IDL\* alto va acompañado de distancias menores en las métricas que no se usan para construir. Lo segundo responde directamente al hallazgo A3 de la auditoría.

**Método.** Se reunieron las 5372 distribuciones factibles y distintas de las cinco poblaciones. Una distribución $\ell'$ domina a $\ell$ si no es peor en ningún objetivo y es estrictamente mejor en al menos uno. Conjunto principal de objetivos: máximo IDL\*, mínimo LDveh (rutas, D-U), mínimo LDped y mínima distancia del área 8 al acceso. Como sensibilidad se sustituyó LDveh por su versión de frente (ecuación 7).

**Resultados (Tabla R2, Figura R2).**

Tabla R2. Número de distribuciones factibles (de 5372) que dominan a cada configuración.

| Objetivos | Tamaño del frente | P0 | C1a | C2a | C2b | C3 |
|---|--:|--:|--:|--:|--:|--:|
| IDL\*, LDveh, LDped, dist. 8–acceso | 115 | 273 | 38 | 21 | **5** | **2** |
| IDL\*, LDveh de frente, LDped, dist. 8–acceso | 118 | 336 | 156 | 16 | 29 | 4 |
| IDL\*, LDveh | 12 | 3293 | 73 | 594 | **5** | 3023 |

Ninguna alternativa del artículo pertenece al frente de Pareto, pero C2b y C3 quedan muy cerca: solo 5 y 2 distribuciones las dominan con el conjunto principal. Las cinco que dominan a C2b proceden de la enumeración de órdenes. La de mayor IDL\* se denomina aquí C2e (orden 4-2-5-3-6-8-1): IDL\* 0.966, tres A, ninguna X, LDveh 463.5 (C2b: 489.5), LDped 97.2 (135.5), distancia 8–acceso 101.0 (127.6) y ningún recorrido peatonal en el área 7. Su robustez se examina en A5.

**Alineación del IDL\* con indicadores independientes.** Correlación de Spearman entre IDL\* y cada métrica en las poblaciones factibles. Un valor negativo indica que más IDL\* va con menos distancia.

| Población | LDveh (rutas) | LDveh de frente | TD centroides | LDped | Dist. 8–acceso |
|---|--:|--:|--:|--:|--:|
| AZAR_RES (n = 1756) | −0.55 | −0.62 | −0.60 | −0.14 | 0.07 |
| MUES_BLK (n = 446) | −0.61 | −0.72 | −0.64 | −0.31 | 0.12 |
| ENUM_RES (n = 2148) | −0.34 | −0.35 | −0.40 | −0.22 | 0.15 |

**Texto propuesto para la Discusión (párrafo sobre el IDL; complementa la corrección A3 de la auditoría).**

> Como Ifs\* comparte la matriz M0 con el puntaje de colocación, la mejora del IDL\* es en parte esperable por construcción. Para comprobar si refleja algo más se examinaron las poblaciones de referencia. Entre 1756 distribuciones factibles aleatorias, el IDL\* se asoció con una menor carga–distancia vehicular (ρ de Spearman = −0.55 sobre rutas y −0.62 con puntos de transferencia de frente), un indicador que no interviene en la construcción. En cambio, apenas se asoció con la carga–distancia peatonal (−0.14) y nada con la distancia de evacuación al acceso (0.07). El índice resume, por tanto, la proximidad del flujo productivo, pero no la condición de evacuación, que debe evaluarse por separado. En el análisis multiobjetivo, ninguna alternativa resultó no dominada; solo 5 de 5372 distribuciones factibles mejoran a C2b en IDL\*, LDveh, LDped y distancia de evacuación a la vez, y 2 a C3.

**Figura R2.** `figuras/figR2_pareto_IDL_LDveh.(svg|pdf|png)`. Pie propuesto: «IDL\* frente a carga–distancia vehicular (D-U) de las 5372 distribuciones factibles y distintas de las poblaciones de referencia (puntos grises), frontera de Pareto de ambos objetivos y configuraciones del artículo. C2e es la distribución de la enumeración que domina a C2b con mayor IDL\*. Unidades relativas.»

---

## A4. Sensibilidad global e incertidumbre de la evaluación

**Qué aporta.** La Tabla 11 varía cada supuesto en tres o cinco niveles, sobre una rejilla. No dice qué supuesto pesa más, ni cómo interactúan, ni qué probabilidad tiene cada alternativa de ser la mejor cuando todos varían a la vez. El análisis global de la varianza (Sobol) y los índices de aceptabilidad de rango (SMAA) son las herramientas estándar para ambas preguntas [N1–N3]. Además, incluye una perturbación aleatoria de la matriz M0, la entrada menos validada del estudio, que el artículo solo contrasta con una revisión (MR).

**Diseño.** Distribuciones fijas del artículo (P0, C1a, C2a, C2b, C3). Se muestrearon a la vez cinco grupos de factores (supuestos de simulación, no datos de la planta):

| Grupo | Distribución supuesta |
|---|---|
| α | Uniforme en [0.10, 0.90] |
| Escala R | Pesos O ≤ I ≤ E ≤ A ordenados a partir de cuatro uniformes; U = 0; X = −c·A con c uniforme en [0.2, 2]. Ifs\* es invariante a la escala, por lo que basta con pesos relativos |
| Intensidades T | $T_{12}$ uniforme en [2, 14] (entre las lecturas D-A y D-U del cargador); los otros cinco pares de la Tabla 6 multiplicados por un factor lognormal(0, 0.5); abastecimiento 1–7 y 2–7 uniforme en [0, 2] |
| Perturbación de M0 | Probabilidad p uniforme en [0, 0.30]; con probabilidad p, cada par no X sube o baja un nivel dentro de A–U y cada par X pasa a U |
| Regla de adyacencia | k = 1 o 2 aristas, equiprobables |

Se usaron $N = 2^{15} = 32\,768$ muestras base y el esquema de Saltelli por grupos ($N(g+2)$ = 229 376 evaluaciones), con los estimadores

$$S_g=\frac{\frac1N\sum_{s} f(\mathbf B)_s\,[f(\mathbf A_{\mathbf B}^{(g)})_s-f(\mathbf A)_s]}{\operatorname{Var}(Y)},\qquad S_{T,g}=\frac{\frac1{2N}\sum_{s}[f(\mathbf A)_s-f(\mathbf A_{\mathbf B}^{(g)})_s]^2}{\operatorname{Var}(Y)}$$

[N1, N2], e intervalos bootstrap del 95 % (200 remuestreos). $S_g$ es la fracción de la varianza de la salida $Y$ debida solo al grupo $g$ y $S_{T,g}$ incluye sus interacciones. Las salidas analizadas fueron $Y = IDL^*(C2b) - IDL^*(P0)$, $IDL^*(C3) - IDL^*(P0)$ e $IDL^*(C2b) - IDL^*(C3)$. Sobre la muestra A se calcularon las probabilidades de rango (índices de aceptabilidad de rango, SMAA [N3]) y la W de Kendall [N5],

$$W=\frac{12\sum_{j}(R_j-\bar R)^2}{m^2(n^3-n)},$$

con $m$ escenarios, $n = 5$ configuraciones y $R_j$ la suma de rangos de la configuración $j$.

**Resultados (Tablas R3–R4, Figura R3).**

Tabla R3. Probabilidad de rango e incertidumbre del IDL\* en 32 768 escenarios.

| Config. | P(1.º) | P(2.º) | P(último) | P(IDL\* > P0) | IDL\* p5–p95 | ΔIDL\* sobre P0: p5 / mediana / mínimo |
|---|--:|--:|--:|--:|--:|--:|
| P0 | 0.000 | 0.000 | 0.965 | — | 0.260–0.480 | — |
| C1a | 0.000 | 0.120 | 0.000 | 0.9999 | 0.502–0.751 | 0.110 / 0.260 / −0.017 |
| C2a | 0.029 | 0.757 | 0.000 | 0.997 | 0.612–0.866 | 0.195 / 0.368 / −0.263 |
| **C2b** | **0.971** | 0.029 | 0.000 | **1.000** | 0.770–0.951 | 0.335 / 0.505 / **0.139** |
| C3 | 0.000 | 0.093 | 0.034 | 0.966 | 0.387–0.750 | 0.023 / 0.227 / −0.394 |

Tabla R4. Índices de Sobol por grupo (primer orden $S$ / total $S_T$). Para la primera columna se muestra entre corchetes el IC bootstrap del 95 % del índice total.

| Grupo | ΔIDL\* C2b − P0 | ΔIDL\* C3 − P0 | ΔIDL\* C2b − C3 |
|---|--:|--:|--:|
| Intensidades T | 0.43 / 0.48 [0.48; 0.49] | 0.17 / 0.25 | 0.36 / 0.48 |
| Escala R | 0.21 / 0.28 [0.28; 0.29] | 0.02 / 0.04 | 0.08 / 0.13 |
| Regla de adyacencia | 0.16 / 0.16 [0.15; 0.16] | 0.34 / 0.40 | 0.05 / 0.13 |
| Ponderación α | ≈0 / 0.15 [0.15; 0.16] | 0.30 / 0.37 | 0.23 / 0.40 |
| Perturbación de M0 | 0.07 / 0.11 [0.10; 0.11] | 0.05 / 0.08 | 0.05 / 0.08 |

W de Kendall: 0.901 en la rejilla de 180 escenarios del artículo y 0.876 en la muestra continua. El orden completo del caso base (C2b > C2a > C1a > C3 > P0) se repite exactamente en el 46.2 % de los escenarios; los cambios se dan casi siempre entre C1a, C2a y C3, en los puestos intermedios.

Lectura:

- **La ventaja de C2b es la más estable.** Supera a P0 en todos los escenarios, con una mejora mínima de 0.139. Las otras alternativas pueden quedar por debajo de P0 en combinaciones extremas: C3 en el 3.4 % de los escenarios; C2a y C1a en menos del 0.4 %.
- **Lo que más mueve la mejora de C2b son las intensidades, no la matriz.** Las intensidades explican casi la mitad de la varianza y la escala R, otro 28 %. La perturbación aleatoria de M0 explica solo el 11 %, aun cuando cambia hasta el 30 % de las letras. α no tiene efecto propio ($S\approx0$): solo actúa en interacción con R y T.
- **La ventaja de C3 depende de α y de la regla de adyacencia** (índices totales 0.37 y 0.40), coherente con lo que el artículo observa en 3.5.

**Texto propuesto para 3.5 (después del párrafo de la Tabla 11).**

> Para estimar la contribución de cada supuesto, se muestrearon a la vez α, la escala R, las intensidades, la regla de adyacencia y una perturbación aleatoria de la matriz M0 en 32 768 escenarios (Tabla R3). C2b superó a P0 en todos, con una mejora mínima de 0.139, y fue la configuración con mayor IDL\* en el 97.1 % de los casos; P0 fue la última en el 96.5 %. La concordancia entre los ordenamientos fue alta (W de Kendall = 0.90 en la rejilla de 180 escenarios y 0.88 en la muestra continua). Según los índices de Sobol (Tabla R4, Figura R3a), la mejora de C2b depende sobre todo de las intensidades supuestas (índice total 0.48) y de la escala cualitativa (0.28), y poco de la perturbación de la matriz relacional (0.11). La ventaja de C3, en cambio, depende sobre todo de α y de la regla de adyacencia (0.37 y 0.40), y fue negativa en el 3.4 % de los escenarios.

**Figura R3.** `figuras/figR3_sensibilidad_global.(svg|pdf|png)`. Pie propuesto: «(a) Índices de Sobol de primer orden (barra oscura) y totales (barra clara) por grupo de supuestos para la diferencia de IDL\* entre C2b y P0 y entre C2b y C3; las barras de error son IC bootstrap del 95 %. (b) Diferencia de IDL\* de cada alternativa respecto de P0 en 32 768 escenarios; cajas: cuartiles; bigotes: percentiles 1 y 99.»

---

## A5. Robustez de las secuencias de selección en las 28 reconstrucciones

**Qué aporta.** A3 mostró que en el escenario base existen distribuciones (C2e) que dominan a C2b. Este análisis comprueba si esa ventaja se mantiene al cambiar la geometría, o si es un ajuste al caso base. Es la prueba que un revisor pediría antes de aceptar que el estudio se quedó con C2b habiendo una alternativa mejor.

**Método.** Las secuencias de C2a, C2b y C2e se aplicaron sin cambios a las 28 reconstrucciones del artículo (lado de celda, participaciones, escala PR y matriz de construcción) y se compararon con el P0 de la misma reconstrucción, con la evaluación base. A diferencia del artículo, aquí la secuencia queda fija: así se aísla el efecto de la geometría.

Tabla R5. Secuencias fijas en 28 reconstrucciones.

| Secuencia | Factibles | ΔIDL\* sobre P0: mín. / mediana | IDL\* > P0 | A = 3 | X = 0 | Cambio mediano de LDveh | LDveh menor que P0 |
|---|--:|--:|--:|--:|--:|--:|--:|
| C2a (2-3-1-4-5-8-6) | 28/28 | 0.113 / 0.535 | 28/28 | 28 | 5 | −58.3 % | 28/28 |
| C2b (3-2-1-4-5-8-6) | 28/28 | 0.100 / 0.534 | 28/28 | 22 | 3 | −60.4 % | 28/28 |
| C2e (4-2-5-3-6-8-1) | 22/28 | −0.101 / 0.582 | 20/22 | 20 | 4 | −43.8 % | 20/22 |

Comparación pareada de C2e con C2b en las 22 reconstrucciones en que ambas son factibles: C2e tiene mayor IDL\* en 17 (mediana +0.055, mínimo −0.350) y menor LDveh en solo 6; su LDveh es, en mediana, un 29.9 % mayor. Fuente: `resultados/a5_resumen.csv`.

**Lectura.** La secuencia que domina a C2b en el escenario base deja de ser factible en 6 de 28 reconstrucciones, cae por debajo de P0 en 2 y pierde su ventaja vehicular. La secuencia de C2b, que dicta la regla de CORELAP y no una búsqueda a posteriori, es factible y mejora a P0 en las 28. Por tanto, mantener C2b como alternativa recomendada es una decisión respaldada por robustez, no por haber dejado de buscar.

**Texto propuesto para la Discusión (después del párrafo de robustez).**

> La enumeración de los 5040 órdenes de selección halló, en el escenario base, distribuciones con mayor IDL\* que C2b (hasta 0.986), y cinco que la mejoraban a la vez en IDL\*, carga–distancia vehicular y peatonal y distancia de evacuación. La mejor de ellas, sin embargo, no conservó la factibilidad en 6 de 28 reconstrucciones geométricas y quedó por debajo de P0 en 2, mientras que la secuencia de C2b fue factible y superior a P0 en todas. Esta diferencia ilustra el riesgo de seleccionar una alternativa por su desempeño en un único escenario cuando la geometría es supuesta: la recomendación de C2b descansa en su estabilidad, no en ser el máximo del índice.

---

## Texto propuesto para el Resumen y las Conclusiones

**Resumen** (añadir antes de la última oración; unas 45 palabras):

> Frente a poblaciones de referencia generadas con las mismas restricciones, el estado de partida quedó en el percentil 2 del IDL\* y C2b en el 99. En 32 768 escenarios de evaluación muestreados a la vez, C2b superó siempre al estado de partida y fue la mejor en el 97 %.

**Conclusiones**, respecto del cuarto objetivo (añadir):

> La comparación con poblaciones de referencia y el análisis de sensibilidad global muestran que la ventaja de C2b no depende de un supuesto aislado: superó al estado de partida en todos los escenarios evaluados, y su mejora se explica sobre todo por las intensidades supuestas y poco por la matriz relacional. Existen distribuciones con mayor IDL\* en el escenario base, pero su ventaja no se conservó al variar la geometría.

## Referencias nuevas (ISO 690, numeración provisional [N1]–[N5])

La numeración definitiva corresponde al dueño del artículo. La existencia, la revista, el volumen y las páginas de [N1]–[N5] se contrastaron con fichas bibliográficas en línea (RePEc, dblp, JRC, Aalto). Los DOI se transcriben de la notación estándar de cada editorial y conviene comprobarlos al cerrar el manuscrito: desde este entorno no se pudo consultar Crossref.

- [N1] SALTELLI, Andrea, ANNONI, Paola, AZZINI, Ivano, CAMPOLONGO, Francesca, RATTO, Marco y TARANTOLA, Stefano. Variance based sensitivity analysis of model output. Design and estimator for the total sensitivity index. *Computer Physics Communications* [en línea]. 2010, **181**(2), 259–270. DOI 10.1016/j.cpc.2009.09.018.
- [N2] SOBOL', Ilya M. Global sensitivity indices for nonlinear mathematical models and their Monte Carlo estimates. *Mathematics and Computers in Simulation* [en línea]. 2001, **55**(1–3), 271–280. DOI 10.1016/S0378-4754(00)00270-6.
- [N3] LAHDELMA, Risto y SALMINEN, Pekka. SMAA-2: Stochastic multicriteria acceptability analysis for group decision making. *Operations Research* [en línea]. 2001, **49**(3), 444–454. DOI 10.1287/opre.49.3.444.11220.
- [N4] CLIFF, Norman. Dominance statistics: Ordinal analyses to answer ordinal questions. *Psychological Bulletin* [en línea]. 1993, **114**(3), 494–509. DOI 10.1037/0033-2909.114.3.494.
- [N5] KENDALL, Maurice G. y BABINGTON SMITH, B. The problem of m rankings. *The Annals of Mathematical Statistics* [en línea]. 1939, **10**(3), 275–287. DOI 10.1214/aoms/1177732186.

El estimador del índice total que se usa es el de Jansen, recogido y comparado en [N1]; basta con citar [N1].

## Cautelas para la integración

- Ninguno de estos análisis es una prueba de significancia sobre la planta. Los percentiles, el delta de Cliff y los índices de Sobol describen el espacio de soluciones y la propagación de supuestos del modelo. Conviene decirlo una vez en 2.10 (el texto propuesto ya lo hace).
- Las distribuciones de A4 son supuestos explícitos elegidos para cubrir, al menos, el rango de la rejilla del artículo. Otro rango cambiaría los índices; no cambiaría la conclusión cualitativa de que C2b supera a P0 en todo el rango evaluado.
- C2e no debe presentarse como alternativa recomendada: se informa como resultado de la búsqueda y como prueba de que C2b no es el máximo del índice.
- En A5 la secuencia queda fija; en las 28 reconstrucciones del artículo, en cambio, CORELAP recalcula la secuencia. Por eso las cifras de C2b difieren ligeramente de la Tabla 11 (por ejemplo, X = 0 en 3 de 28 aquí y en 2 de 28 allí).
- La distancia de frente de este informe es euclidiana (ecuación 7); la de la auditoría se mide sobre rutas. Ambas apuntan en la misma dirección, pero no deben mezclarse en una misma tabla.

## Reproducción y archivos

Desde `codigo/`, con las dependencias de `salida_BIOCRETO/requirements.txt` más `networkx` (Python 3.13.18; NumPy 2.5.3; SciPy 1.18.1; pandas 3.0.5; Matplotlib 3.11.2):

```
python nucleo.py                          # verifica que el constructor reproduce P0, C1a, C2a, C2b y C3
python a1_espacio_busqueda.py             # A1 (segundos)
python a2_poblacion_referencia.py         # A2: 12 064 construcciones, unos 11 min con 4 procesos; reanudable
python a3_analisis_poblacion.py           # A2-A3: percentiles, delta de Cliff, Pareto, concordancia
python a4_sensibilidad_global.py          # A4 (segundos)
python a5_mejor_orden_reconstrucciones.py 4-2-5-3-6-8-1   # A5 (segundos)
python figuras_refuerzo.py                # Figuras R1-R3
```

`codigo/modelo_base/` contiene una copia sin cambios de `modelo_corelap_BIOCRETO.py` y `parametros_BIOCRETO.json`, verificada byte a byte con la entrega. `a2_poblacion_referencia.py` guarda resultados parciales en `resultados/a2_trozos/`: si se interrumpe, al relanzarlo continúa desde el último trozo.

| Archivo en `resultados/` | Contenido |
|---|---|
| `a2_poblacion.csv` | Las 12 064 construcciones con todos los indicadores y la huella de cada distribución |
| `a2_distribuciones_enumeradas.npz` | Asignación de celdas de las 3746 distribuciones construidas en la enumeración (3722 + 24) |
| `a3_tamano_poblaciones.csv`, `a3_percentiles.csv`, `a3_efecto_reglas.csv`, `a3_concordancia.csv` | Tablas R1 y de A3 |
| `a3_union_factible.csv`, `a3_dominan_a_C2b.csv`, `a3_top10_enumeracion.csv`, `a3_alternativas_metricas.csv`, `a3_resumen.json` | Pareto, C2e y métricas de las alternativas |
| `a4_aceptabilidad_rango.csv`, `a4_sobol.csv`, `a4_sobol_IC_C2b_P0.csv`, `a4_resumen.json`, `a4_muestra_IDL.npy` | Tablas R3 y R4, W de Kendall |
| `a5_reconstrucciones.csv`, `a5_resumen.csv` | Tabla R5 |
