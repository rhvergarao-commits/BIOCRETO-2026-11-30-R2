# Informe de respaldo científico y referencias: artículo BIOCRETO

> Documento de una fase previa. Consulte el manuscrito y las salidas de BIOCRETO-2026-11-30-R1 para los resultados y la interpretación vigentes.

Revisión del manuscrito `salida_BIOCRETO/articulo_BIOCRETO.md` (versión del 17/11/2026) frente a sus fuentes. No se modificó nada dentro de `salida_BIOCRETO/`. Fecha de la revisión: 17/11/2026.

**Gravedad.** *Alta*: un revisor podría rechazar o pedir cambios mayores. *Media*: un revisor lo señalaría y pediría corrección. *Baja*: mejora de precisión o de forma.

**Cómo se verificó.** Metadatos: registros de Crossref de cada DOI (api.crossref.org). Contenido: texto completo de Pérez Gosende en SciELO; informe de McGinnis (1982) en DTIC (texto OCR); página editorial de Saisud y Kongkaew en ScienceDirect (resumen y *highlights*); página editorial de İnce y Taşdemir en BioResources; capítulo «Computer Aided Layout» y ayuda de Spiral de M. Goetschalckx (Georgia Tech). No se pudo abrir la ficha de Purdue University Press (el sitio bloquea el acceso automático), ni el artículo original de Lee y Moore (1967), ni el libro de Muther (1961).

---

## 1. Resumen de hallazgos

| N.º | Ubicación en el manuscrito | Hallazgo | Gravedad |
|---|---|---|---|
| H1 | §2.9, ecuación de Ifs\*; §4, párrafo 5; Anexo D (V7) | Ifs\* no es una normalización nueva: es idéntica a la *eficiencia de adyacencia* ya publicada para relaciones con signo. Presentarla como «adaptación propia» sería un error de atribución | Alta |
| H2 | §2.6, punto 4; Tabla 4 | La correspondencia de la escala de Muther con la de Pérez Gosende cruza los significados: la I de Muther («importante») recibe 3, cuando en Pérez Gosende «importante» vale 5 | Alta (se resuelve con una frase y una sensibilidad; el orden de las alternativas no cambia) |
| H3 | §2.8; §4, párrafo 3 | C2 y C3 modifican CORELAP (anclajes, área residual, contorno irregular, retícula). El CORELAP original no permite fijar departamentos ni dar la forma del edificio. La frase «la contribución no es una modificación de CORELAP» contradice el método | Alta |
| H4 | §2.8 | Se cita a Lee y Moore [5] sin haberlos consultado; toda la descripción procede de McGinnis [6] | Media |
| H5 | §2.6, punto 3 | La escala de colocación exp5 (125/25/5/1/0/−125) no tiene fuente. Las escalas publicadas son potencias de 4. La frase «una relación A domina a cualquier combinación de relaciones menores» solo vale para esta matriz | Media |
| H6 | §2.7 | Se usa Dijkstra sin cita | Media |
| H7 | §2.3, DOP [11] | La convención de símbolos del DOP se atribuye a Stephens (2019), pero ni el contenido ni los datos editoriales de esa obra pudieron verificarse en una fuente primaria | Media |
| H8 | §1 (introducción) | Falta literatura reciente: no hay revisiones posteriores a 2007 y no se cita la revisión de 2021 del propio autor del IDL | Media |
| H9 | §4, párrafo 4 | La descripción de los datos de Pérez Gosende es imprecisa: sus intensidades salen de reportes de operación (t/año), no de expertos | Baja |
| H10 | §1; §4 | Saisud y Kongkaew: los datos del texto están verificados. Se puede añadir Kendall W = 0.984 (también verificado). El ahorro anual corresponde a combustible | Baja |
| H11 | §2.4 | Falta la columna de razones (códigos de motivo) de cada relación, propia del SLP | Baja |
| H12 | §2.9 | La afirmación de que Ifs\* conserva el orden de Ifs exige ΣR > 0. Se cumple en todas las escalas usadas, pero conviene decirlo | Baja |
| H13 | §4 (opcional) | Pérez Gosende propone un umbral: un IDL menor que 0.6 indica necesidad de redistribución. Puede citarse con cautela | Baja |
| H14 | Lista de referencias | Ajustes de metadatos ISO 690 (sección 4) | Baja |

Comprobaciones que **sí** se sostienen (sin cambios): la escala de Pérez Gosende E 10, I 5, O 2, D 0, N −10; la regla de adyacencia por frontera común; α > 0.5 recomendado en manufactura y α = 0.75 en su caso; el rango del IDL entre 0 y 1; la escala TCR de CORELAP A 6 a X 1; el orden de selección (A, luego E…); los desempates por TCR; los pesos de colocación definidos por el usuario; el desempate de colocación por frontera más larga; que CORELAP es el programa constructivo más antiguo; Saisud y Kongkaew (seis distribuciones, 39.68 %); İnce y Taşdemir (AHP y PROMETHEE para la localización, 2688 m²); y la distinción verificación/validación de Sargent.

Además se recalcularon el IDL\* y el IDL original de las cinco configuraciones desde las listas de adyacencia del Anexo C y las intensidades F-DU de la Tabla 6. Se reproducen exactamente los valores de la Tabla 10 (0.260, 0.666, 0.795, 0.928, 0.524; original 0.164 a 1.190).

---

## 2. Hallazgos detallados y texto propuesto

### H1. Ifs\* es la eficiencia de adyacencia ya publicada (Alta)

**Qué dice el manuscrito.** §2.9: «Para comparar se definió una **adaptación propia**, Ifs\*… Esta normalización no forma parte del artículo citado». §4: «es una adaptación de este estudio».

**Qué dice la literatura.** Goetschalckx define la eficiencia de un *block layout* con relaciones positivas y negativas. El numerador suma las relaciones deseables satisfechas: las positivas adyacentes (PA) y las negativas separadas, que se restan (−NS). El denominador es la suma de los valores absolutos de todas las relaciones. Su texto de ayuda lo describe así: «The efficiency has its numerator all relationships that are desirable, namely positive adjacent and negative separated ones. It has in the denominator the sum of all relationships».

**Demostración de equivalencia.** Sea S = PA + NA, donde NA (negativa) es la suma de los pesos negativos adyacentes. Entonces S_max = PA + PS y S_min = NA + NS. Con ello, S − S_min = PA − NS y S_max − S_min = Σ|R_ij|. Por tanto:

Ifs\* = 100 (PA − NS) / Σ|R_ij|, que es exactamente la eficiencia de Goetschalckx.

Comprobación con P0: PA = 25, NS = 0 y Σ|R| = 54 + 20 = 74, de modo que 25/74 = 33.78 %. El valor coincide con la Tabla 10.

**Consecuencia.** Es una buena noticia para el artículo: la corrección no es una invención *ad hoc*, sino una métrica establecida en la literatura de *layout*. Pero hay que atribuirla, porque un revisor que la reconozca leería «adaptación propia» como un error o como apropiación.

**Texto propuesto (§2.9, sustituye «Para comparar se definió una adaptación propia, Ifs\*, que normaliza…»):**

> Para comparar se adoptó una versión normalizada, Ifs\*, que lleva la suma ponderada al intervalo entre su mínimo y su máximo alcanzables. Ifs\* coincide algebraicamente con la eficiencia de adyacencia usada en la planificación de distribuciones por bloques con relaciones positivas y negativas: relaciones deseables satisfechas (positivas adyacentes y negativas separadas) sobre la suma de los valores absolutos de todas las relaciones [N1]. Su incorporación al IDL de Pérez Gosende es propia de este estudio.

Debajo de la ecuación, añadir: «Equivalentemente, Ifs\* = 100 (PA − NS)/Σ|R_ij|, donde PA es la suma de pesos positivos adyacentes y NS la suma de pesos negativos de pares no adyacentes».

**§4, párrafo 5:** sustituir «pero es una adaptación de este estudio» por «y corresponde a la eficiencia de adyacencia de la literatura de distribución por bloques [N1]; su combinación con Ifo dentro del IDL es una adaptación de este estudio».

**Referencia nueva [N1]** (verificada en línea; la URL responde):
GOETSCHALCKX, Marc. Computer aided layout. En: *Logistics systems design* [en línea]. Atlanta: Georgia Institute of Technology, School of Industrial and Systems Engineering, s. f., cap. 17. Disponible en: https://www2.isye.gatech.edu/~mgoetsch/cali/Logistics%20Systems%20Design/Full%20Text%20PDF/Computer%20Aided%20Layout.pdf

*Nota:* no se encontró fecha de edición en el documento. Si el equipo tiene acceso a Tompkins et al., *Facilities Planning* (4.ª ed., Wiley, 2010; la existencia de esa edición consta en la reseña DOI 10.1080/00207543.2011.563164), conviene citar también su *efficiency rating*. No se incluye aquí porque no pudo verificarse la ficha del libro.

### H2. Correspondencia de escalas Muther → Pérez Gosende (Alta, corrección sencilla)

**Fuente.** Pérez Gosende (2016, paso 2): «E significa que la adyacencia es extremadamente importante, I importante, O ordinariamente importante, D indiferente y N indeseable», con R = 10, 5, 2, 0 y −10. En la discusión reproduce la escala de Muther: «A = Absolutamente necesaria, E = Especialmente importante, I = Importante, O = Ordinariamente importante, U = No importante y X = Indeseable».

**Problema.** El manuscrito asigna A → 10, E → 5, I → 3 (interpolado), O → 2, U → 0 y X → −10. Por significado, la I de Muther equivale a la I de Pérez Gosende (5); su «extremadamente importante» corresponde a la A de Muther (10); y la categoría sin equivalente es la E de Muther («especialmente importante»), que debería interpolarse entre 10 y 5. Un revisor que lea ambas fuentes verá que se interpoló la letra equivocada.

**Efecto calculado** (escenario base: α = 0.5, F-DU, M0, una arista; correspondencia semántica A 10, E 7.5, I 5, O 2, U 0, X −10):

| Configuración | IDL\* actual | IDL\* semántica | IDL original actual | IDL original semántica |
|---|--:|--:|--:|--:|
| P0 | 0.260 | 0.281 | 0.164 | 0.225 |
| C1a | 0.666 | 0.662 | 0.674 | 0.665 |
| C2a | 0.795 | 0.800 | 0.874 | 0.867 |
| C2b | 0.928 | 0.930 | 1.190 | 1.141 |
| C3 | 0.524 | 0.539 | 0.659 | 0.659 |

El orden no cambia (C2b > C2a > C1a > C3 > P0) y C2b sigue fuera de [0, 1] con el IDL original. Es un recálculo propio con las adyacencias del Anexo C; el hilo de cálculos debería integrarlo en el modelo.

**Recomendación.** Adoptar la correspondencia semántica como base (A 10, E 7.5, I 5, O 2, U 0, X −10) y dejar la actual como sensibilidad. Si se prefiere no rehacer las tablas, conservar la actual pero justificarla y añadir la semántica como escenario.

**Texto propuesto (§2.6, punto 4), si se adopta la semántica:**

> Pérez Gosende utiliza cinco categorías: E = 10 (extremadamente importante), I = 5 (importante), O = 2 (ordinaria), D = 0 (indiferente) y N = −10 (indeseable) [9]. Se hicieron corresponder por su significado con la escala de Muther: A → 10, I → 5, O → 2, U → 0 y X → −10. La categoría E de Muther («especialmente importante»), sin equivalente, recibió el punto medio, 7.5.

**Si se conserva la actual:** añadir «La correspondencia prioriza conservar la posición ordinal de cada letra; la correspondencia por significado (A 10, E 7.5, I 5) se evaluó como sensibilidad y no altera el orden de las alternativas».

### H3. Las variantes C2 y C3 modifican CORELAP (Alta)

**Fuente.** McGinnis (1982) enumera entre las limitaciones de CORELAP que la forma del edificio no puede especificarse, que los departamentos no pueden fijarse y que la colocación mantiene formas esencialmente rectangulares sin restricción de contorno.

**Problema.** El manuscrito usa un contorno irregular, una retícula, anclajes (C3) y el área 7 como espacio residual con acceso reservado (C2 y C3). Son extensiones razonables y bien documentadas, pero §4 dice: «La contribución metodológica del caso no es una modificación de CORELAP». Un revisor lo leerá como una contradicción, o pensará que se atribuyen a CORELAP comportamientos que no tiene.

**Texto propuesto (§2.8, tras «El procedimiento sigue…»):**

> La implementación conserva las reglas de selección y colocación de CORELAP, pero introduce cuatro adaptaciones declaradas: el contorno irregular discretizado en celdas, en lugar del área rectangular del programa original; la reserva de la celda de acceso y la contigüidad 2–3 durante la construcción (C2 y C3); el tratamiento del área 7 como espacio residual (C2 y C3), y la fijación de las áreas 1–3 (C3). El programa original no permitía fijar departamentos ni especificar la forma del edificio [6]. C1 es la variante más próxima al procedimiento original.

**§4, párrafo 3:** sustituir «no es una modificación de CORELAP, sino mostrar que…» por «no es un algoritmo nuevo, sino mostrar, mediante adaptaciones documentadas de CORELAP, que…».

### H4. Cita de Lee y Moore sin consulta directa (Media)

McGinnis (1982), ref. [10]: «Lee, R. C., and J. M. Moore, "CORELAP – Computerized RElationship LAyout Planning," Journal of Industrial Engineering, Vol. 18, pp. 195–200, 1967». Los datos de la referencia [5] coinciden. Sin embargo, §2.8 dice que el procedimiento «sigue la descripción de Lee y Moore recogida por McGinnis [5, 6]».

**Texto propuesto:** «El procedimiento sigue CORELAP [5] según la descripción de McGinnis [6]». Si la revista lo exige, la referencia [5] puede llevar la nota «citado en [6]». No se encontró el número de fascículo en fuentes verificables; dejar «vol. 18, pp. 195–200» sin número.

Comprobaciones de McGinnis que respaldan el texto: «The department with the highest TCR is the first one to enter the layout»; la búsqueda de una relación A con los ya colocados «in the order in which they entered the layout», y luego E, I, etc.; «ties are broken on the basis of largest TCR»; la clasificación de colocación como suma de relaciones ponderadas «using user-specified weights»; y «Ties are broken by choosing the location giving the longest common boundary». Todo ello coincide con §2.8.

Dos precisiones: (a) colocar la primera área cerca del centroide no figura en McGinnis; las notas de HKUST la colocan en el centro. Declararlo como elección de implementación. (b) Los desempates «frontera ponderada → perímetro → índice de semilla» amplían la regla original de «frontera común más larga»; decirlo. El desempate por mayor superficie (variante *b*) coincide con Goetschalckx [N1]: «If a tie exists, select the department with the largest area. If a tie still exists, select the department with the smallest index». Conviene citarlo, porque legitima las variantes *a* y *b*.

### H5. Escala de colocación exp5 sin fuente (Media)

No se encontró en ninguna fuente consultada la escala 125/25/5/1/0/−125. Las escalas publicadas son: Goetschalckx para CORELAP, obligatoria 1024, A 64, E 16, I 4, O 1, U 0, X −1024 [N1]; ALDEP, A 64, E 16, I 4, O 1, U 0, X −1024, según McGinnis [6].

Además, la frase «una relación A domina a cualquier combinación de relaciones menores» no es cierta en general con base 5, porque cinco relaciones E igualan a una A. Se cumple en M0 y MR, donde la máxima suma de relaciones no A de un área es 32 (M0) o 52 (MR), menos que 125.

**Texto propuesto:** «…se definió una escala geométrica de base 5 (A = 125, …), en la que, para las matrices M0 y MR, una relación A supera la suma de todas las demás relaciones de cualquier área. Es análoga a las escalas en potencias de 4 usadas en CORELAP y ALDEP [6, N1]». **Recomendado:** añadir la escala de potencias de 4 (64/16/4/1/0/−1024) a la sensibilidad de construcción, como escala bibliográfica.

### H6. Dijkstra sin cita (Media)

§2.7: «Las rutas se calcularon con el algoritmo de Dijkstra». Añadir la cita.
**[N2]** DIJKSTRA, Edsger W. A note on two problems in connexion with graphs. *Numerische Mathematik* [en línea]. 1959, **1**(1), 269–271. ISSN 0029-599X. DOI 10.1007/BF01386390. *(Crossref verificado.)*

### H7. Convención del DOP atribuida a Stephens (Media)

§2.3 atribuye a [11] la convención «círculo = operación, cuadrado = inspección, combinada; transportes y almacenamientos no se simbolizan en el DOP». No se pudo abrir la obra ni la ficha del editor: Purdue bloquea el acceso automático. El LEEME ya indica que el ISBN 978-1-55753-859-8 solo se corroboró en librerías. Además, la URL editorial del prompt maestro contiene otro ISBN (9781612495729), probablemente de otro formato.

**Acción:** que un autor compruebe en el libro la página que sostiene la convención y añada «p. X», y que confirme qué ISBN corresponde al formato consultado. Si no es posible, sostener la convención con un manual de estudio del trabajo que el equipo tenga a mano y cuyos datos pueda verificar. Gravedad media porque la convención en sí es estándar; el riesgo está en la trazabilidad de la cita.

### H8. Literatura reciente para situar la contribución (Media)

La introducción se apoya en revisiones de 1987, 1996 y 2007. Un revisor pedirá literatura actual. Todas las referencias siguientes se verificaron en Crossref.

| Ref. | Para qué usarla | Dónde |
|---|---|---|
| **[N3]** PÉREZ-GOSENDE, Pablo; MULA, Josefa y DÍAZ-MADROÑERO, Manuel. Facility layout planning. An extended literature review. *International Journal of Production Research* [en línea]. 2021, **59**(12), 3777–3816. ISSN 0020-7543. DOI 10.1080/00207543.2021.1897176 | Revisión reciente y amplia, del mismo autor del IDL. Sitúa el FLP actual y la planificación de distribuciones | §1, párrafo 1, junto a [1–3] |
| **[N4]** HOSSEINI-NASAB, Hasan; FEREIDOUNI, Sepideh; FATEMI GHOMI, Seyyed Mohammad Taghi y FAKHRZAD, Mohammad Bagher. Classification of facility layout problems: a review study. *The International Journal of Advanced Manufacturing Technology* [en línea]. 2018, **94**(1–4), 957–977. DOI 10.1007/s00170-017-0895-8 | Clasificación del FLP; permite ubicar el caso (estático, áreas desiguales, instalación existente, enfoque constructivo) | §1, párrafo 1 |
| **[N5]** ANJOS, Miguel F. y VIEIRA, Manuel V. C. Mathematical optimization approaches for facility layout problems: The state-of-the-art and future research directions. *European Journal of Operational Research* [en línea]. 2017, **261**(1), 1–16. ISSN 0377-2217. DOI 10.1016/j.ejor.2017.01.049 | Contraste: métodos exactos frente a heurísticas. Justifica por qué aquí se usa una heurística constructiva y no se afirma optimalidad | §1, párrafo 2 (sobre «no garantiza un óptimo global») |
| **[N6]** SINGH, S. P. y SHARMA, R. R. K. A review of different approaches to the facility layout problems. *The International Journal of Advanced Manufacturing Technology* [en línea]. 2006, **30**(5–6), 425–433. ISSN 0268-3768. DOI 10.1007/s00170-005-0087-9 | Enfoques del FLP. Pérez Gosende también la cita | §1 (opcional) |
| **[N7]** SAHNI, Sartaj y GONZALEZ, Teofilo. P-complete approximation problems. *Journal of the ACM* [en línea]. 1976, **23**(3), 555–565. ISSN 0004-5411. DOI 10.1145/321958.321975 | Respaldo primario de la dificultad computacional del problema cuadrático de asignación, formulación clásica del FLP | §1, tras «problema combinatorio difícil» |
| **[N8]** FOULDS, L. R. Techniques for facilities layout: Deciding which pairs of activities should be adjacent. *Management Science* [en línea]. 1983, **29**(12), 1414–1426. ISSN 0025-1909. DOI 10.1287/mnsc.29.12.1414 | Fundamento de evaluar distribuciones por pares adyacentes, base de Xij en el IDL | §2.6 (regla de adyacencia) o §4 |
| **[N9]** ARMOUR, Gordon C. y BUFFA, Elwood S. A heuristic algorithm and simulation approach to relative location of facilities. *Management Science* [en línea]. 1963, **9**(2), 294–309. ISSN 0025-1909. DOI 10.1287/mnsc.9.2.294 | Origen de CRAFT, el procedimiento de mejora clásico. Útil para decir que la mejora local no se aplicó y queda como trabajo posterior | §6 (trabajo posterior) o §4 |
| **[N10]** NAQVI, Syed Asad Ali; FAHAD, Muhammad; ATIR, Muhammad; ZUBAIR, Muhammad y SHEHZAD, Muhammad Musharaf. Productivity improvement of a manufacturing facility using systematic layout planning. *Cogent Engineering* [en línea]. 2016, **3**(1), 1207296. ISSN 2331-1916. DOI 10.1080/23311916.2016.1207296 | Aplicación de SLP en un caso industrial; comparación en la discusión | §4, párrafo 4 (opcional) |

**Texto propuesto (§1, párrafo 1, al final de la primera oración con [1–3]):** «…para el que se usan con frecuencia procedimientos heurísticos [1–3, N3, N4]; su formulación cuadrática clásica es computacionalmente intratable incluso para obtener aproximaciones garantizadas [N7], y los métodos exactos solo alcanzan instancias de tamaño limitado [N5]».

*Nota:* la afirmación sobre «tamaño limitado» resume el tema central de [N5]; conviene que un autor lo confirme en el texto antes de cerrarla. No se localizó, en fuentes verificables, literatura específica sobre la distribución de plantas de concreto premezclado: la búsqueda en Crossref quedó limitada por el servicio. Si el equipo la encuentra, sería la cita más valiosa para el vacío de §1, párrafo 5. Mientras tanto, conviene decir que no se halló.

### H9. Datos de Pérez Gosende (Baja)

§4, párrafo 4: «Pérez Gosende aplicó el IDL con intensidades y valoraciones de expertos de una empresa». En la fuente, las intensidades provienen de reportes de operación de 2014 (t/año) y las relaciones de ocho expertos con más de cinco años de experiencia, en una empresa metalmecánica de 12 centros de actividad.

**Texto propuesto:** «Pérez Gosende aplicó el IDL en una empresa metalmecánica con intensidades de transporte tomadas de un año de registros de operación y relaciones valoradas por ocho expertos [9]; el IDL de este estudio…».

### H10. Saisud y Kongkaew (Baja)

Verificado en el resumen editorial: «Six alternative layouts are developed using SLP, ALDEP1, ALDEP2, CORELAP, and two CORELAP-AR scenarios»; «39.68 % reduction in material handling distances»; «saves approximately USD 6,210.50 in annual fuel costs»; «Kendall's W = 0.984». El texto de §1 es correcto. Opcionalmente puede añadirse: «…y una concordancia entre expertos de W = 0.984 en la jerarquización». Si se menciona el ahorro, precisar que es de combustible.

### H11. Razones de cada relación en el SLP (Baja)

En el SLP, cada letra de la matriz relacional se acompaña de una razón codificada (flujo, supervisión, ruido, seguridad, etc.). El manuscrito menciona «las justificaciones», pero no las muestra. Un revisor podría pedirlas. **Acción:** añadir a la Tabla 3, o a un anexo, la razón de cada relación A, E, I y X, con su fuente (DAP, mapa o inferencia).

### H12. Conservación del orden entre Ifs\* e Ifs (Baja)

§2.9 afirma que Ifs\* «coincide en orden con Ifs original para una misma matriz». Es cierto solo si ΣR > 0: si ΣR < 0, el orden se invierte. Se comprobó que ΣR > 0 en todas las escalas usadas: PG10 da 34, PG10_X20 da 14 y lin4 da 18 con M0, y lo mismo ocurre con MR. **Texto propuesto:** «…coincide en orden con Ifs original para una misma matriz siempre que ΣR_ij > 0, condición que se cumple en todas las escalas y matrices evaluadas».

### H13. Umbral IDL < 0.6 (Baja, opcional)

Pérez Gosende: «Un valor de IDL inferior a 0,6 es un indicativo de la necesidad de una redistribución». El artículo no deriva ese umbral. Puede mencionarse en §4 para P0 (IDL original 0.164; IDL\* 0.260), aclarando que el umbral es una propuesta de la fuente sin validación general y que el IDL de este estudio está condicionado a escenarios.

---

## 3. Afirmaciones metodológicas y su respaldo

| Afirmación del manuscrito | Cita | Estado |
|---|---|---|
| FLP como problema combinatorio difícil abordado con heurísticas | [1–3] | Respaldada; reforzar con [N3, N4, N7] |
| SLP: flujo, relaciones A–X, espacio, restricciones | [4] | Descripción estándar; Muther 1961 no consultado. Pérez Gosende y McGinnis lo citan con los mismos datos |
| CORELAP es uno de los primeros algoritmos constructivos | [5, 6] | Respaldada: «the oldest of the construction programs» [6] |
| TCR con A 6 … X 1 | [5, 6] | Respaldada [6] y [N1] |
| Selección por relaciones A, E, I… con los ya colocados | [6] | Respaldada |
| Pesos de colocación definidos por el usuario | [6] | Respaldada («user-specified weights») |
| Escala exp5 | — | Sin fuente (H5) |
| Escala R de Pérez Gosende | [9] | Respaldada; la correspondencia debe revisarse (H2) |
| Adyacencia por frontera común | [9] | Respaldada; conviene citarla también en §2.6: «cuando tienen un límite fronterizo común, pudiendo ser este físico… o imaginario» |
| Estructura del IDL y rango 0–1 | [9] | Respaldada por el texto y el ejemplo numérico (Ifo 39.38 %, Ifs 68.75 %, α = 0.75, IDL 46.72 %). Las ecuaciones de la fuente son imágenes y no pudieron leerse símbolo por símbolo; el ejemplo es coherente con IDL = α Ifo + (1 − α) Ifs |
| α > 0.5 en manufactura | [9] | Respaldada («se recomienda… un valor de α superior a 0,5») |
| Ifs\* como adaptación propia | — | Atribución incorrecta (H1) |
| La fuente no trata pesos negativos en el denominador | [9] | Confirmado: Pérez Gosende no lo discute. La observación del manuscrito es correcta y es un aporte legítimo |
| Verificación frente a validación | [10] | Respaldada |
| Convención de símbolos del DOP | [11] | Sin verificar (H7) |
| Python, NumPy, SciPy, Matplotlib | [12–14] | Metadatos verificados |
| Dijkstra | — | Falta cita (H6) |
| Saisud y Kongkaew; İnce y Taşdemir | [7, 8] | Verificado (H10) |

---

## 4. Referencias actuales: verificación ISO 690

| Ref. | Estado | Corrección |
|---|---|---|
| [1] Drira et al. 2007 | Verificada (Crossref): 31(2), 255–267 | Ninguna |
| [2] Meller y Gau 1996 | Verificada: 15(5), 351–366 | Opcional: ISSN 0278-6125 |
| [3] Kusiak y Heragu 1987 | Verificada: 29(3), 229–251 | Opcional: ISSN 0377-2217 |
| [4] Muther 1961 | Corroborada solo por fuentes secundarias (McGinnis 1982, ref. 13; Pérez Gosende 2016) | Mantener con datos actuales. Si el equipo consulta la edición vigente (Muther y Hales), citar la edición realmente leída |
| [5] Lee y Moore 1967 | Corroborada por McGinnis: vol. 18, pp. 195–200 | Ver H4. Título como en la fuente: «CORELAP – Computerized relationship layout planning» |
| [6] McGinnis 1982 | Verificada en DTIC: PDRC Report Series 82-11, Georgia Institute of Technology, School of Industrial and Systems Engineering | Añadir «School of Industrial and Systems Engineering» y el identificador DTIC ADA131216. Consultado: 17/11/2026 |
| [7] Saisud y Kongkaew | Verificada: vol. 295, 128766, número de 2026 (en línea 26/06/2025) | Ninguna; opcional: ISSN 0957-4174 |
| [8] İnce y Taşdemir | Verificada: 19(3), 6478–6509 | Opcional: ISSN 1930-2126 |
| [9] Pérez Gosende | Verificada: 56(5), 533–546, 2016 (sep.–oct.) | El título de la revista en Crossref es *Revista de Administração de Empresas*; «RAE-» es aceptable. ISSN impreso 0034-7590, correcto |
| [10] Sargent 2013 | Verificada: 7(1), 12–24 | Opcional: ISSN 1747-7778 |
| [11] Stephens 2019 | No verificada en el editor | Ver H7 |
| [12] Harris et al. 2020 | Verificada: 585(7825), 357–362; 26 autores | Añadir el número 7825 |
| [13] Virtanen et al. 2020 | Verificada: 17(3), 261–272 | Título en Crossref con minúscula tras los dos puntos: «SciPy 1.0: fundamental algorithms for scientific computing in Python» |
| [14] Hunter 2007 | Verificada: 9(3), 90–95 | Ninguna |

Para todas las referencias en línea, ISO 690 recomienda indicar la fecha de consulta: añadir «[consulta: 17 noviembre 2026]» de forma uniforme, o al menos en [6] y [N1], que no tienen DOI.

**Renumeración.** Si se integran H1 a H8, las nuevas citas deben numerarse por orden de primera aparición. [N3], [N4] y [N7] entran en §1; [N5] en §1; [N8] y [N1] en §2.6–2.9; [N2] en §2.7; [N9] y [N10] donde se usen.

---

## 5. Lo que no se pudo verificar

- Lee y Moore (1967) y Muther (1961) en su texto original: solo por fuentes secundarias.
- Stephens (2019): ni contenido ni ficha editorial (Purdue bloquea el acceso automático).
- Las ecuaciones de Pérez Gosende símbolo por símbolo: están como imágenes. Su estructura se infirió del texto y del ejemplo numérico.
- Si İnce y Taşdemir distribuyen 13 departamentos: no aparece en la parte legible de la página. El manuscrito no lo afirma, así que no hay que corregir nada.
- Literatura específica sobre la distribución de plantas de concreto premezclado: la búsqueda en Crossref quedó limitada por el servicio y no se cita nada no verificado.
