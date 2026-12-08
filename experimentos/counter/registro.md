# Registro de experimentos — COUNTER (Connect Four)

Registro de **todas** las corridas de COUNTER, incluidas las exploratorias, fallidas o descartadas. No se borran ni reescriben entradas: si una conclusión cambia, se agrega una entrada nueva que la corrige. Las decisiones importantes se resumen además en `documentación.md`.

## Protocolo común

- **IDs:** `CNT-NNN`, correlativos. Los resultados crudos de cada corrida están en `experimentos/counter/CNT-NNN/`:
  - `config.json`: configuración, fecha, commit, versión de Python y plataforma;
  - `partidas.csv`: una fila por partida, con la secuencia completa de columnas jugadas;
  - `resumen.json`: totales por variante.
- **Rival oficial:** `load_enemy_agent()` de `play.py`, es decir `Stratego(2, 4)` como **jugador 2**. Nuestro agente **siempre empieza** (jugador 1), igual que en `play_vs_loaded_agent`. Así lo decidió el equipo el 2026-11-24 para ceñirse a la configuración entregada por la cátedra (ver CNT-002 y `documentación.md`).
- **Ejecución:** `arena.jugar_partida` reproduce los turnos de `play_vs_other_agent` sin renderizar. Una prueba automática verifica que da el mismo ganador. Una jugada ilegal interrumpe la corrida con `JugadaIlegal`.
- **Variabilidad:** Stratego es determinista. Contra un agente también determinista, cada configuración produce **una sola partida posible**. Para comparar con más de una partida se usarán aperturas forzadas (`arena.aperturas(k)`, todas las secuencias de `k` columnas iniciales), y la cantidad `k` se fijará en C08. Los agentes con azar usan semillas explícitas.
- **Métricas:** victorias, derrotas y empates desde el punto de vista del agente evaluado; tasa de victoria con intervalo de Wilson al 95 %; cantidad de jugadas; tiempo medio y máximo por decisión (las jugadas forzadas no se cronometran). Más adelante se agregarán nodos expandidos.
- **Formato de cada entrada:** ID · fecha · autor · tarea · pregunta o hipótesis · configuración · resultados · tiempo · conclusión · próximo paso.

---

### CNT-001 — Agente aleatorio contra Stratego oficial (baseline, P06)

- **Fecha / autor:** 2026-11-24 · Juan Etchebarne (con Claude Code)
- **Tarea:** P06
- **Pregunta:** ¿qué resultado obtiene un agente sin estrategia contra el rival oficial? Es el piso con el que se compararán todas las variantes.
- **Configuración:** `AgenteAleatorio(semilla)` como jugador 1 contra `load_enemy_agent()`. Semillas 0–99, sin apertura. Commit `5fd8882`.
  - Comando: `poetry run python experimentos_base.py CNT-001 --partidas 100`
- **Resultados:** 14 victorias, 86 derrotas, 0 empates. Tasa de victoria 0,14 (IC 95 %: 0,085–0,221). Las partidas duran 11,6 jugadas en promedio.
- **Tiempo:** 79,8 s para 100 partidas; Stratego insume casi todo.
- **Conclusión:** el agente aleatorio gana el 14 % de las partidas contra el Stratego oficial y pierde rápido. Cualquier agente propuesto debe superar claramente esa cifra.
- **Próximo paso:** usar este valor como referencia en C09–C11.

### CNT-002 — Número de jugador de Stratego según su constructor (C01)

- **Fecha / autor:** 2026-11-24 · Juan Etchebarne (con Claude Code)
- **Tarea:** C01
- **Hipótesis:** `Stratego(a, d)` toma `(a % 2) + 1` como su número de jugador. Por eso el oficial, `Stratego(2, 4)` jugando como jugador 2, busca y evalúa como si fuera el jugador 1. Si es así, debería jugar peor que cuando su número interno coincide con su turno real.
- **Configuración:** 4 variantes, combinando argumento 1 o 2 con turno de jugador 1 o 2, a profundidad 4. Rival `AgenteAleatorio(semilla)`, semillas 0–99 por variante, sin apertura. Commit `5fd8882`.
  - Comando: `poetry run python experimentos_base.py CNT-002 --partidas 100`
  - Una sonda previa de 40 partidas por variante, en el scratchpad y sin registro crudo, mostró la misma tendencia.
- **Resultados** (desde el punto de vista de Stratego):

  | Variante | ¿Número interno = turno? | Victorias / 100 | IC 95 % |
  |---|---|---:|---|
  | `Stratego(2,4)` como jugador 1 | sí | 100 | 0,963–1,000 |
  | `Stratego(1,4)` como jugador 2 | sí | 94 | 0,875–0,972 |
  | `Stratego(1,4)` como jugador 1 | no | 86 | 0,779–0,915 |
  | `Stratego(2,4)` como jugador 2 (**oficial**) | no | 86 | 0,779–0,915 |

- **Tiempo:** 276,9 s; alrededor de 0,13 s por decisión de Stratego a profundidad 4.
- **Conclusión:** se confirma la hipótesis. Con el número que no coincide, Stratego gana menos contra el mismo rival aleatorio: 86 contra 100 como jugador 1 (intervalos disjuntos) y 86 contra 94 como jugador 2 (intervalos solapados, diferencia menos firme). El Stratego oficial es la variante "no coincidente". Igual gana el 86 % de las partidas contra un agente aleatorio. Las 86 victorias del oficial coinciden exactamente con CNT-001, que usa las mismas semillas, y eso valida la consistencia del arena.
- **Decisión:** se evalúa contra el Stratego oficial sin modificarlo, que es la opción A elegida por el equipo. El hallazgo se reportará en el informe como nota de advertencia.
- **Próximo paso:** consultar a los docentes si la asignación de jugador es intencional (pendiente).

#### Actualización de CNT-002 (2026-11-24)

Juan Etchebarne confirmó que la asignación de jugador del Stratego oficial es **intencional**. Ya no queda nada pendiente sobre este punto. Las conclusiones de CNT-002 se mantienen: el rival oficial es la configuración "no coincidente" y se lo usa sin modificaciones.

#### Nota sobre el commit registrado en CNT-002 (2026-11-24)

El `config.json` de CNT-002 indica `5fd8882-sucio`. El código era el del commit `5fd8882` sin cambios. La marca se debió a que los resultados de CNT-001 todavía no estaban commiteados. Desde el commit que agrega esta nota, `registro.commit_actual()` ignora la carpeta `experimentos/` al decidir si el árbol tiene cambios.

### CNT-003 — Costo y correlación de cada término de evaluación (C03)

- **Fecha / autor:** 2026-11-24 · Juan Etchebarne (con Claude Code)
- **Tarea:** C03
- **Pregunta:** el teórico pide que `Eval` (1) ordene bien los estados finales, (2) sea barata de calcular y (3) esté fuertemente correlacionada con las chances reales de ganar. El criterio 1 se verifica con pruebas automáticas (`test_heuristicas.py`). Este experimento mide el 2 y el 3 para cada término por separado, antes de combinarlos.
- **Hipótesis:** `lineas_de_3` (amenazas) debería ser el término más informativo, sobre todo hacia el final de la partida. `lineas_posibles`, el término del ejemplo de ta-te-ti, debería correlacionar positivamente pero con menos fuerza. `capturas` debería aportar porque las capturas pueden completar líneas.
- **Configuración:** 500 partidas `AgenteAleatorio(s)` contra `AgenteAleatorio(10000 + s)`, s = 0–499. Se toman todos los estados no finales después de cada jugada (6 987 posiciones), vistos desde el jugador 1, con el resultado codificado como +1 (victoria), 0 (empate) o −1 (derrota). Etapas por jugadas ya hechas: apertura 1–10, medio 11–20, final 21–42. Costo: promedio de 5 pasadas sobre las posiciones de las partidas 0–49. Commit `83a3f2f`.
  - Comando: `poetry run python experimentos_heuristicas.py CNT-003 --partidas 500`
  - Para reproducirla sin tocar esta corrida, usar un ID nuevo: `poetry run python experimentos_heuristicas.py CNT-003 --partidas 500 --id CNT-003-r1`. Si la carpeta ya existe, el comando falla sin escribir.
- **Resultados** (en las partidas: 281 victorias del jugador 1, 219 del jugador 2, ningún empate):

  | Término | r de Pearson | Acierto de signo* | r en la apertura (4 637) | r en el medio (2 079) | r en el final (271) | Costo (µs) |
  |---|---:|---:|---:|---:|---:|---:|
  | `lineas_posibles` | 0,110 | 0,548 | 0,059 | 0,180 | 0,219 | 6,4 |
  | `lineas_de_2` | 0,100 | 0,557 | 0,070 | 0,136 | 0,189 | 8,0 |
  | `lineas_de_3` | 0,207 | 0,691 | 0,187 | 0,265 | 0,328 | 7,8 |
  | `centro` | 0,223 | 0,663 | 0,198 | 0,280 | 0,170 | 2,4 |
  | `capturas` | 0,112 | 0,587 | 0,143 | 0,110 | −0,002 | 17,4 |

  \* Proporción de posiciones con fᵢ ≠ 0 en partidas decididas donde el signo de fᵢ coincide con el ganador. La combinación con los cinco términos y peso 1 cuesta 43,1 µs por evaluación.
- **Tiempo:** 0,9 s.
- **Conclusión:**
  - Todos los términos correlacionan positivamente con ganar, pero ninguno con fuerza (r ≤ 0,23). Era esperable para un término aislado, y es un argumento para combinarlos.
  - `lineas_de_3` y `centro` son los más informativos. `lineas_de_3` mejora a medida que avanza la partida, como se suponía.
  - `centro` pierde peso en el final, y `capturas` aporta en la apertura pero nada en el final (r ≈ 0). Esto sugiere que pesos por etapa podrían ayudar, aunque por ahora no se agregan para mantener el modelo lineal del curso.
  - `lineas_posibles`, el término del curso, informa menos que `lineas_de_3`.
  - En costo, `capturas` es el término más caro (unas 7 veces `centro`), aunque sigue siendo barato en términos absolutos.
- **Limitaciones:** las posiciones vienen de partidas entre agentes aleatorios, que son cortas (14 jugadas en promedio), así que hay pocas posiciones de final. Una correlación de cada término por separado no mide cuánto aporta al combinarse con los demás ni el efecto de la búsqueda. Esto se medirá jugando contra Stratego en C09.
- **Próximo paso:** usar estos resultados para elegir las primeras combinaciones y pesos de C09: partir de `lineas_posibles` sola (la referencia del curso) y agregar `lineas_de_3` y `centro` con más peso. `capturas` se probará como término aparte.

### CNT-004 — Efecto de la poda Alpha-Beta y del orden de columnas (C05, C10)

- **Fecha / autor:** 2026-12-02 · Juan Etchebarne (con Claude Code)
- **Tarea:** C05, C10
- **Preguntas:** (1) ¿Alpha-Beta conserva la jugada y el valor de MiniMax con la misma profundidad, evaluación y orden de columnas? (2) ¿Cuántos nodos y cuánto tiempo ahorra según la profundidad? (3) ¿Influye el orden en que se exploran las columnas?
- **Hipótesis:** (1) sí, siempre: la poda solo descarta ramas que no pueden cambiar la decisión. (2) El ahorro crece con la profundidad. Según Russell y Norvig (cap. 5), con orden perfecto se examinan unos O(b^{d/2}) nodos (factor efectivo √7 ≈ 2,65) y con orden aleatorio unos O(b^{3d/4}) (7^{3/4} ≈ 4,3). (3) Explorar primero las columnas centrales debería podar más, porque CNT-003 mostró que el centro se asocia a ganar y entonces las mejores jugadas tienden a aparecer antes.
- **Configuración:** 60 posiciones no finales, una por partida `AgenteAleatorio(s)` contra `AgenteAleatorio(10000 + s)` (las partidas de CNT-003), en una jugada elegida con `random.Random(0)`. MAX es el jugador que mueve en cada posición. Dos evaluaciones: `lineas_posibles` (la del curso) y `combinada` = 1·`lineas_posibles` + 5·`lineas_de_3` + 2·`centro`. Dos órdenes: natural (0…6) y centro (3, 2, 4, 1, 5, 0, 6). MiniMax a profundidad 1–5 y Alpha-Beta a profundidad 1–7. Se cuentan todos los nodos visitados, incluida la raíz. Commit `3e72dc8`.
  - Comando: `poetry run python experimentos_busqueda.py CNT-004 --posiciones 60`
  - Un piloto previo con 5 posiciones, en el scratchpad y sin registro crudo, mostró la misma tendencia y estimó la duración.
- **Resultados** (promedio sobre las 60 posiciones; "fracción" = nodos de Alpha-Beta / nodos de MiniMax en la misma posición; b* = nodos^{1/d}):

  | Evaluación | Orden | d | Nodos MiniMax | Nodos Alpha-Beta | Fracción | b* Alpha-Beta | Tiempo Alpha-Beta (s) |
  |---|---|---:|---:|---:|---:|---:|---:|
  | `lineas_posibles` | natural | 3 | 349 | 141 | 0,391 | 5,20 | 0,002 |
  | `lineas_posibles` | natural | 5 | 14 492 | 1 954 | 0,123 | 4,55 | 0,031 |
  | `lineas_posibles` | natural | 7 | — | 25 030 | — | 4,25 | 0,398 |
  | `lineas_posibles` | centro | 3 | 349 | 102 | 0,290 | 4,67 | 0,002 |
  | `lineas_posibles` | centro | 5 | 14 492 | 1 052 | 0,069 | 4,02 | 0,017 |
  | `lineas_posibles` | centro | 7 | — | 9 694 | — | 3,71 | 0,154 |
  | `combinada` | natural | 5 | 14 492 | 2 046 | 0,128 | 4,59 | 0,048 |
  | `combinada` | natural | 7 | — | 25 504 | — | 4,26 | 0,593 |
  | `combinada` | centro | 5 | 14 492 | 1 011 | 0,067 | 3,99 | 0,023 |
  | `combinada` | centro | 7 | — | 9 721 | — | 3,71 | 0,219 |

  MiniMax a profundidad 5 tarda en promedio 0,24 s con `lineas_posibles` y 0,35 s con `combinada`. Las profundidades 1, 2, 4 y 6 están en `resumen.json`.
- **Coincidencia:** Alpha-Beta eligió la misma jugada y obtuvo el mismo valor que MiniMax en **las 1 200 comparaciones** (60 posiciones × 2 evaluaciones × 2 órdenes × profundidades 1–5).
- **Tiempo:** 197 s en total.
- **Conclusión:**
  - Se confirma (1): la poda no cambia la decisión.
  - Se confirma (2): la fracción de nodos baja de 0,39 a 0,12 entre las profundidades 3 y 5 con orden natural, y de 0,29 a 0,07 con orden centro.
  - Se confirma (3): con orden centro, Alpha-Beta visita aproximadamente la mitad de nodos que con orden natural (a profundidad 7: 9 700 contra 25 000). El factor efectivo con orden natural (≈ 4,3) coincide con el de orden aleatorio de Russell y Norvig, y con orden centro (≈ 3,7) queda entre ese valor y el ideal (2,65). Hay margen para ordenar mejor, por ejemplo con la propia evaluación, pero se deja como posible mejora.
  - La evaluación casi no cambia la cantidad de nodos, pero `combinada` cuesta entre 35 % y 50 % más de tiempo por nodo (MiniMax d = 5: 0,35 s contra 0,24 s).
  - **Consecuencia práctica:** con orden centro, Alpha-Beta a profundidad 7 tarda en promedio 0,15–0,22 s por jugada, un tiempo comparable al de Stratego a profundidad 4 (≈ 0,13 s en CNT-002). Con el mismo presupuesto de tiempo, nuestro agente puede mirar 3 jugadas más adelante que el rival.
- **Decisión:** las partidas contra Stratego se juegan con Alpha-Beta y orden centro. MiniMax sin poda se usa solo como referencia de corrección.
- **Limitaciones:** las posiciones vienen de partidas aleatorias, más cortas que las partidas reales contra Stratego (en promedio 14 jugadas). Los tiempos dependen de la máquina; se reportan para comparar variantes entre sí.
- **Próximo paso:** CNT-005, primera ronda contra Stratego con Alpha-Beta a profundidad 4 (la misma que el rival) para aislar el efecto de la evaluación. Después, barrer la profundidad.

### CNT-005 — Primera ronda contra Stratego: términos de evaluación con Alpha-Beta a profundidad 4 (C08, C09)

- **Fecha / autor:** 2026-12-02 · Juan Etchebarne (con Claude Code)
- **Tarea:** C08 (protocolo de partidas) y C09 (iteración 1)
- **Protocolo de partidas (C08):** nuestro agente es el jugador 1 y `load_enemy_agent()` el jugador 2, como en `play_vs_loaded_agent`. Como los dos agentes son deterministas, cada variante juega las 49 aperturas de `arena.aperturas(2)`: la primera jugada propia y la primera respuesta de Stratego quedan forzadas y luego juegan los agentes. Algunas aperturas, como empezar por un costado, son malas a propósito: también miden si el agente se recupera. Se crea un agente nuevo por partida. Se registran desenlace, cantidad de jugadas, tiempo por decisión y nodos por decisión.
- **Pregunta:** con la misma profundidad que Stratego (4), para aislar el efecto de la evaluación, ¿qué términos, solos o combinados, ganan más?
- **Hipótesis:** a partir de CNT-003, `lineas_de_3` y `centro` solos deberían rendir mejor que `lineas_posibles`, y la combinación debería ser la mejor. `capturas` sola debería ser la peor, porque en CNT-003 no informaba nada en el final.
- **Configuración:** `AgenteBusqueda(alfabeta, 4, orden centro)`. Variantes: H0 `lineas_posibles`; H1 `lineas_de_3`; H2 `centro`; H3 `capturas`; H4 1·`lineas_posibles` + 5·`lineas_de_3` + 2·`centro`; H5 = H4 + 2·`capturas`. Commit `70311b0`.
  - Comando: `poetry run python experimentos_busqueda.py CNT-005`
- **Resultados** (49 partidas por variante, sin empates):

  | Variante | Victorias | IC 95 % | Jugadas promedio | Nodos por decisión | Tiempo por decisión (s) | Aperturas perdidas |
  |---|---:|---|---:|---:|---:|---|
  | H0 `lineas_posibles` | 49 | 0,927–1,000 | 12,6 | 264 | 0,004 | — |
  | H1 `lineas_de_3` | 49 | 0,927–1,000 | 12,8 | 316 | 0,005 | — |
  | H2 `centro` | 46 | 0,835–0,979 | 12,2 | 244 | 0,003 | 1 1 · 1 3 · 5 3 |
  | H3 `capturas` | 47 | 0,863–0,989 | 11,3 | 294 | 0,007 | 1 3 · 5 3 |
  | H4 combinada | 49 | 0,927–1,000 | 11,6 | 267 | 0,006 | — |
  | H5 combinada + capturas | 48 | 0,893–0,996 | 11,3 | 268 | 0,010 | 5 1 |

- **Tiempo:** 163,7 s en total; Stratego insume casi todo.
- **Análisis de las derrotas:** se reprodujo la apertura `1 3` de H2. Después de `1 3 3 2`, la búsqueda a profundidad 4 encuentra que **todas** las jugadas pierden contra un rival perfecto: Stratego puede ganar completando la fila inferior por captura. Todas valen −1 000 000 y se elige la primera del orden (columna 3), que pierde en la jugada siguiente. A profundidad 2 la misma búsqueda bloqueaba en la columna 0. El agente se "rinde" porque la utilidad no distingue perder ya de perder más tarde, aunque Stratego no juega perfecto y podría no encontrar la victoria. Las derrotas `1 3` y `5 3` de H3 terminan con la misma secuencia.
- **Conclusión:**
  - Hay un **efecto techo**: contra el Stratego oficial, la mayoría de las variantes gana todo. Las victorias llegan rápido (11–13 jugadas). La diferencia entre H0, H1 y H4 no se puede medir con este rival, y los intervalos de todas las variantes se solapan.
  - Esto concuerda con CNT-002: el Stratego oficial modela mal sus propias jugadas.
  - Las pocas derrotas no vienen de la evaluación sino de cómo se valoran las derrotas forzadas.
- **Próximo paso:** CNT-006 repite exactamente esta ronda con la utilidad ajustada por distancia (`preferir_rapidez=True`). Después hace falta un banco de pruebas que discrimine entre heurísticas.

### CNT-006 — Utilidad ajustada por la distancia a la victoria o la derrota (C09, iteración 2)

- **Fecha / autor:** 2026-12-02 · Juan Etchebarne (con Claude Code)
- **Tarea:** C09
- **Hipótesis:** las 6 derrotas de CNT-005 se deben a que el agente se "rinde" ante una derrota forzada dentro del horizonte. Si la utilidad de un estado final premia ganar antes y castiga perder antes, el agente demorará la derrota, Stratego (que no juega perfecto) dejará pasar la victoria y esas derrotas desaparecerán. Además, el agente debería ganar en menos jugadas, porque prefiere la victoria más cercana.
- **Cambio:** `Buscador(preferir_rapidez=True)`. En un estado final alcanzado a `k` jugadas de la raíz, la utilidad pasa a ser `±(1 000 000 + 43 − k)`. El empate sigue valiendo 0. El valor ajustado siempre supera en valor absoluto la utilidad de una victoria, así que se mantiene `Eval(ganar) > Eval(s no final) > Eval(perder)`. Alpha-Beta sigue coincidiendo con MiniMax (`test_busqueda.PreferirRapidez`).
- **Configuración:** idéntica a CNT-005 (mismas 6 variantes, profundidad 4, orden centro, 49 aperturas); el único cambio es `preferir_rapidez=True`. Commit `56535d8`.
  - Comando: `poetry run python experimentos_busqueda.py CNT-006`
- **Resultados:**

  | Variante | Victorias CNT-005 → CNT-006 | Jugadas promedio CNT-005 → CNT-006 | Nodos por decisión CNT-006 |
  |---|---|---|---:|
  | H0 `lineas_posibles` | 49 → 49 | 12,6 → 10,6 | 287 |
  | H1 `lineas_de_3` | 49 → 49 | 12,8 → 9,8 | 348 |
  | H2 `centro` | 46 → **49** | 12,2 → 10,4 | 254 |
  | H3 `capturas` | 47 → **49** | 11,3 → 9,7 | 306 |
  | H4 combinada | 49 → 49 | 11,6 → 9,7 | 286 |
  | H5 combinada + capturas | 48 → **49** | 11,3 → 9,3 | 285 |

- **Tiempo:** 138,3 s.
- **Conclusión:** se confirman las dos partes de la hipótesis. Desaparecen las 6 derrotas (294 de 294 victorias) y todas las variantes ganan entre 1,6 y 3 jugadas antes. El costo es mínimo: unos pocos nodos más por decisión, porque las victorias pierden la igualdad de valor y se poda un poco menos.
- **Decisión:** `preferir_rapidez=True` se usa en todas las corridas siguientes. Se registra en `documentación.md`.
- **Próximo paso:** el efecto techo sigue. El equipo decidió (2026-12-02) discriminar entre heurísticas bajando nuestra profundidad contra el Stratego oficial (CNT-007), sin cambiar de rival.

### CNT-007 — Heurísticas con menor profundidad contra Stratego (C09, iteración 3)

- **Fecha / autor:** 2026-12-02 · Juan Etchebarne (con Claude Code)
- **Tarea:** C09
- **Motivo:** en CNT-005 y CNT-006 todas las variantes ganan casi todo a profundidad 4 (efecto techo). El equipo eligió bajar nuestra profundidad contra el Stratego oficial para que la evaluación pese más en la decisión, sin cambiar de rival.
- **Hipótesis:** a profundidad 1 el agente no ve la respuesta del rival, así que solo bloquea si la evaluación cuenta las amenazas del oponente. `lineas_de_3` y las combinaciones deberían rendir mejor que `centro` o `capturas` solas. A profundidad 2 la búsqueda ya ve las victorias inmediatas del rival y las diferencias deberían achicarse.
- **Configuración:** las 6 variantes de CNT-005 a profundidad 1, 2 y 3, con `preferir_rapidez=True`, orden centro y las 49 aperturas de `aperturas(2)`. Commit `99f54f4`.
  - Comando: `poetry run python experimentos_busqueda.py CNT-007`
- **Resultados** (victorias de 49, sin empates):

  | Variante | d = 1 | d = 2 | d = 3 | Total (de 147) |
  |---|---:|---:|---:|---:|
  | H0 `lineas_posibles` | 21 | 41 | 45 | 107 |
  | H1 `lineas_de_3` | 32 | 46 | 46 | 124 |
  | H2 `centro` | 17 | 43 | 42 | 102 |
  | H3 `capturas` | **35** | 43 | 46 | 124 |
  | H4 combinada | 26 | 46 | **48** | 120 |
  | H5 combinada + 2·capturas | 29 | **48** | 46 | 123 |

  Intervalos de Wilson a d = 1: H3 0,576–0,822; H2 0,229–0,487 (disjuntos). Entre las mejores variantes de d = 2 y d = 3 los intervalos se solapan.
- **Tiempo:** 425,4 s. Por decisión: unos 8 nodos y 0,2–0,6 ms a d = 1; unos 25 nodos a d = 2; unos 110 nodos a d = 3.
- **Análisis de las derrotas:** se reprodujeron las 882 partidas desde la columna `secuencia` y se contó cuándo una jugada cambia el color de fichas ya puestas.
  - **152 de las 182 derrotas (84 %)** terminan con una jugada de Stratego que **captura** una ficha nuestra.
  - A d = 1, con `capturas` sola, Stratego captura 0,22 veces por partida, contra 0,51–0,73 con las otras variantes, y solo 4 de sus 14 derrotas son por captura. Con H5, donde el peso de `capturas` (2) queda opacado por el de `lineas_de_3` (5), las 20 derrotas son por captura.
  - Con `capturas` sola, 27 de las 35 victorias a d = 1 terminan con una captura nuestra.
- **Conclusión:**
  - La hipótesis se cumple a medias. Se confirma que a d = 1 la evaluación decide mucho (de 17 a 35 victorias) y que a d = 2–3 las diferencias se achican.
  - **Se refuta** que `capturas` sola fuera de las peores: es la mejor a d = 1. La correlación baja de CNT-003 (medida en partidas aleatorias) no anticipaba su valor contra un rival real. La regla de captura del simulador es la principal forma de perder contra Stratego.
  - `centro` sola es la peor, y sumarla con peso 2 parece perjudicar a poca profundidad (H4 26 contra H1 32 a d = 1).
- **Próximo paso:** CNT-008 ajusta pesos: más peso a `capturas` y sin `centro`.

### CNT-008 — Pesos de `capturas` y `centro` (C09, iteración 4)

- **Fecha / autor:** 2026-12-02 · Juan Etchebarne (con Claude Code)
- **Tarea:** C09
- **Hipótesis:** según CNT-007, la mayoría de las derrotas a poca profundidad son por captura y en H5 el término `capturas` (peso 2) queda opacado. (a) Subir su peso debería mejorar la combinación, sobre todo a d = 1. (b) Quitar `centro` también debería ayudar. (c) Como control, multiplicar todos los pesos por una constante no debería cambiar ninguna decisión (W4 = 5·W5).
- **Configuración:** igual que CNT-007 (profundidad 1–3, `preferir_rapidez=True`, orden centro, 49 aperturas). Variantes:
  - W0 = H5: 1·`lineas_posibles` + 5·`lineas_de_3` + 2·`centro` + 2·`capturas`;
  - W1 y W2: W0 con `capturas` = 5 y 10;
  - W3: W1 sin `centro`;
  - W4: 5·`lineas_de_3` + 5·`capturas`;
  - W5: 1·`lineas_de_3` + 1·`capturas`.

  Commit `0055aa9`. Análisis de capturas: `poetry run python experimentos_busqueda.py capturas CNT-008` (escribe `analisis_capturas.json`).
  - Comando: `poetry run python experimentos_busqueda.py CNT-008`
- **Resultados** (victorias de 49; entre paréntesis, derrotas por captura):

  | Variante | d = 1 | d = 2 | d = 3 | Total (de 147) | Capturas de Stratego por partida a d = 1 |
  |---|---:|---:|---:|---:|---:|
  | W0 (= H5) | 29 (20) | 48 (1) | 46 (3) | 123 | 0,55 |
  | W1 `capturas` 5 | 36 (12) | 48 (1) | 47 (2) | 131 | 0,33 |
  | W2 `capturas` 10 | **48** (0) | 48 (1) | **49** (0) | **145** | 0,04 |
  | W3 W1 sin `centro` | 40 (8) | 47 (2) | 47 (2) | 134 | 0,22 |
  | W4 5·`l3` + 5·`cap` | 46 (1) | **49** (0) | **49** (0) | 144 | 0,16 |
  | W5 1·`l3` + 1·`cap` | 46 (1) | **49** (0) | **49** (0) | 144 | 0,16 |

- **Tiempo:** la corrida registró 5 837 s, contra unos 425 s esperables por CNT-007 con la misma cantidad de partidas. Los tiempos por decisión de nuestro agente coinciden con los de CNT-007. Lo más probable es que la máquina se haya suspendido durante la corrida, pero no se pudo verificar. Esa duración total no debe usarse como medida de costo.
- **Conclusión:**
  - (a) Se confirma: a d = 1 las victorias suben de 29 a 36 y a 48 al pasar el peso de `capturas` de 2 a 5 y a 10, y las capturas de Stratego caen de 0,55 a 0,04 por partida.
  - (b) Se confirma: W3 (40) supera a W1 (36) a d = 1.
  - (c) Se confirma: W4 y W5 producen exactamente las mismas 147 partidas. Esto es consistente con que solo importa la proporción entre los pesos.
  - W2 y W4 son las mejores (145 y 144 de 147) y sus intervalos se solapan. W4 usa solo dos términos y es más barata por evaluación.
- **Limitaciones:** 49 partidas por variante y profundidad. Las diferencias de 1–2 victorias no son significativas.
- **Próximo paso:** comparar ExpectiMax con Alpha-Beta (C11) usando W2 y W4.

### CNT-009 — ExpectiMax con oponente uniforme contra Alpha-Beta (C06, C11, iteración 1)

- **Fecha / autor:** 2026-12-02 · Juan Etchebarne (con Claude Code)
- **Tarea:** C06, C11
- **Pregunta:** con las mejores evaluaciones de CNT-008 (W2 y W4), ¿ExpectiMax con `π_oponente` uniforme gana más o menos que Alpha-Beta contra el Stratego oficial, y a qué costo?
- **Hipótesis:** Stratego no es aleatorio: busca a profundidad 4, aunque con su número de jugador mal asignado. Un modelo uniforme lo subestima, así que ExpectiMax no debería superar a Alpha-Beta. Las diferencias deberían ser chicas, porque perder con probabilidad 1/7 ya vale −142 857 y alcanza para bloquear amenazas directas. ExpectiMax no se puede podar como Alpha-Beta, así que debería visitar muchos más nodos.
- **Configuración:** Alpha-Beta y ExpectiMax a profundidad 2, 3 y 4, con W2 y W4, `preferir_rapidez=True`, orden centro y 49 aperturas. A profundidad 1 no hay nodos del oponente y los dos algoritmos son idénticos, así que no se incluye. Commit `fb3d9c0`.
  - Comando: `poetry run python experimentos_busqueda.py CNT-009`
- **Resultados** (victorias de 49; nodos y tiempo por decisión):

  | Algoritmo | Evaluación | d = 2 | d = 3 | d = 4 | Total (de 147) | Nodos a d = 4 | Tiempo a d = 4 (s) |
  |---|---|---:|---:|---:|---:|---:|---:|
  | Alpha-Beta | W2 | 48 | 49 | 49 | 146 | 292 | 0,012 |
  | ExpectiMax | W2 | 48 | 46 | 44 | 138 | 2 431 | 0,124 |
  | Alpha-Beta | W4 | 49 | 49 | 49 | **147** | 349 | 0,013 |
  | ExpectiMax | W4 | 44 | 49 | 46 | 139 | 2 408 | 0,096 |

- **Tiempo:** 336,7 s.
- **Análisis de las derrotas:** en cada derrota se recorrieron las decisiones de ExpectiMax y se calculó, con Alpha-Beta a la misma profundidad, el valor MiniMax de la jugada elegida. En **las 11 derrotas a profundidad 3 y 4** hay una jugada en la que ExpectiMax eligió un movimiento con valor esperado muy alto (entre +102 000 y +571 000, porque varias respuestas del rival nos dejaban ganar), cuando el rival tenía una respuesta que le aseguraba la victoria (valor MiniMax ≈ −1 000 045). En esas posiciones Alpha-Beta elegía jugadas seguras (valores entre −13 y +18). Stratego, que busca, encontró la respuesta ganadora. A profundidad 2, las 6 derrotas vienen de posiciones que ya estaban perdidas más allá del horizonte del agente.
- **Conclusión:**
  - Se confirma que ExpectiMax uniforme no supera a Alpha-Beta: 277 contra 293 victorias de 294, y además cuesta entre 2 y 9 veces más nodos.
  - El mecanismo es concreto: el promedio uniforme compensa una refutación posible con varias respuestas malas del rival. Con W2, ExpectiMax incluso **empeora al aumentar la profundidad** (48 → 46 → 44), porque se ven más líneas de este tipo.
  - El supuesto sobre el rival es lo que perjudica a ExpectiMax contra un rival que busca.
- **Próximo paso:** CNT-010 prueba un `π_oponente` que concentra probabilidad en la respuesta que más nos perjudica (ε-greedy a un paso).

### CNT-010 — ExpectiMax con `π_oponente` ε-greedy (C11, iteración 2)

- **Fecha / autor:** 2026-12-02 · Juan Etchebarne (con Claude Code)
- **Tarea:** C06, C11
- **Hipótesis:** CNT-009 muestra que ExpectiMax uniforme pierde por subestimar la mejor respuesta del rival. Si `π_oponente` concentra probabilidad en la respuesta que más nos perjudica, ExpectiMax debería dejar de elegir jugadas refutables y acercarse a Alpha-Beta. Con ε = 0 el modelo podría quedar demasiado seguro, porque Stratego no elige con nuestra evaluación a un paso sino con su propia búsqueda.
- **Modelo:** `modelo_epsilon_greedy(W4, ε)`. Con probabilidad 1 − ε, el oponente juega la respuesta que minimiza W4 a un paso desde nuestro punto de vista (repartida entre empates), y con probabilidad ε juega uniforme. ε = 1 es el modelo de CNT-009.
- **Configuración:** ExpectiMax con W4, profundidad 2–4, ε ∈ {0,5; 0,2; 0}, `preferir_rapidez=True`, orden centro, 49 aperturas. Commit `61707c8`.
  - Comando: `poetry run python experimentos_busqueda.py CNT-010`
  - El `config.json` dice `61707c8-sucio` porque durante la corrida se editó `documentación.md`. El código ejecutado es el del commit, sin cambios.
- **Resultados** (victorias de 49):

  | Modelo | d = 2 | d = 3 | d = 4 | Total (de 147) | Nodos a d = 4 | Tiempo a d = 4 (s) |
  |---|---:|---:|---:|---:|---:|---:|
  | ε = 1, uniforme (CNT-009) | 44 | 49 | 46 | 139 | 2 408 | 0,096 |
  | ε = 0,5 | 49 | 49 | 48 | **146** | 2 360 | 0,193 |
  | ε = 0,2 | 49 | 49 | 47 | 145 | 2 372 | 0,205 |
  | ε = 0, greedy puro | 49 | 46 | 45 | 140 | 2 393 | 0,202 |
  | Alpha-Beta W4 (CNT-009) | 49 | 49 | 49 | **147** | 349 | 0,013 |

- **Tiempo:** 357,1 s.
- **Conclusión:**
  - Se confirman las dos partes de la hipótesis: concentrar probabilidad en la mejor respuesta del rival mejora a ExpectiMax (139 → 146), pero el extremo ε = 0 vuelve a empeorar (140). El resultado tiene forma de U: conviene un modelo intermedio entre "el rival juega al azar" y "el rival juega lo que nosotros creemos mejor a un paso".
  - Aun con el mejor ε, ExpectiMax no supera a Alpha-Beta y cuesta unas 15 veces más tiempo a d = 4. El modelo agrega 7 evaluaciones por nodo del oponente y ExpectiMax no se poda.
  - En todos los modelos, d = 4 rinde un poco peor que d = 3. Las diferencias son de 1–3 partidas y no se investigó la causa. Queda como pregunta abierta.
- **Próximo paso:** CNT-011 confirma a los finalistas con más partidas.

### CNT-011 — Confirmación de los finalistas con 343 aperturas (C11, C12)

- **Fecha / autor:** 2026-12-02 · Juan Etchebarne (con Claude Code)
- **Tarea:** C11, C12
- **Pregunta:** ¿se sostienen los resultados de CNT-008 a CNT-010 con más partidas? Se usan todas las aperturas de 3 jugadas (`aperturas(3)`, 343 partidas por variante). En ellas también **nuestra segunda jugada** queda forzada, a veces en una columna mala.
- **Hipótesis:** los tres finalistas deberían ganar casi todo. Si aparecen derrotas, deberían concentrarse en aperturas donde la segunda jugada forzada ya deja una victoria forzada para el rival, más que en errores del agente.
- **Configuración:** jugador 1, orden centro, `preferir_rapidez=True`:
  - Alpha-Beta a profundidad 4 con W4;
  - Alpha-Beta a profundidad 4 con W2;
  - ExpectiMax a profundidad 3 con W4 y `π_oponente` ε-greedy (ε = 0,5), la mejor variante de CNT-010.

  Commit `b631ace`.
  - Comando: `poetry run python experimentos_busqueda.py CNT-011 --largo-apertura 3`
  - Análisis: `poetry run python experimentos_busqueda.py capturas CNT-011` y `poetry run python experimentos_busqueda.py aperturas CNT-011`. El segundo comando calcula con Alpha-Beta a profundidad 8 (W4) si cada apertura ya es una derrota forzada para nosotros contra un rival perfecto. Escribe `analisis_aperturas.json` y tardó unos 10 minutos.
- **Resultados:**

  | Variante | Victorias / 343 | IC 95 % | Derrotas por captura | Victorias en aperturas salvables (247) | Victorias en aperturas ya perdidas (96) | Tiempo por decisión (s) |
  |---|---:|---|---:|---:|---:|---:|
  | Alpha-Beta d = 4, W4 | 314 | 0,881–0,941 | 28 de 29 | **247** | 67 | 0,019 |
  | Alpha-Beta d = 4, W2 | 315 | 0,885–0,943 | 28 de 28 | **247** | 68 | 0,017 |
  | ExpectiMax d = 3, W4, ε = 0,5 | 315 | 0,885–0,943 | 24 de 28 | 246 | 69 | 0,021 |

- **Tiempo:** la corrida registró 22 025,7 s, cuando lo esperable eran unos 10 minutos. Los tiempos por decisión son normales, así que, como en CNT-008, lo más probable es una suspensión de la máquina, que no se pudo verificar. Esa duración total no debe usarse como medida de costo.
- **Análisis:**
  - **96 de las 343 aperturas ya son derrotas forzadas** para nosotros a profundidad 8 apenas termina la apertura, antes de cualquier decisión del agente.
  - Todas las derrotas de los dos Alpha-Beta están en esas aperturas.
  - ExpectiMax tiene una sola derrota evitable (`5 2 5`).
  - Contra esas posiciones perdidas, los tres agentes igual ganan 67–69 de 96, porque Stratego no encuentra la victoria forzada.
  - 26 aperturas las pierden los tres agentes.
- **Conclusión:**
  - Se confirma la hipótesis. La tasa del 92 % mide sobre todo la dificultad de las aperturas forzadas, no errores de los agentes.
  - En las posiciones salvables, Alpha-Beta con W4 o con W2 no perdió ninguna partida.
  - Las 49 aperturas de `aperturas(2)` dejan libre nuestra segunda jugada y por eso daban 100 %. Con 3 jugadas forzadas el banco es más exigente y más grande, pero mezcla la calidad del agente con la de la apertura. Para comparar agentes conviene separar las aperturas salvables, como se hace aquí.
  - Los tres finalistas son equivalentes en resultados dentro del error. Alpha-Beta lo logra con una evaluación de dos términos (W4), sin necesidad de un modelo del rival y con menos costo por nodo.
- **Próximo paso:** el equipo decide la configuración final (C12). La propuesta es Alpha-Beta, profundidad 4, W4, orden centro y `preferir_rapidez=True`.

### Corrección de CNT-007, CNT-008 y CNT-011 tras la revisión del PR #20 (2026-12-04)

- **Autor:** Juan Etchebarne (con Claude Code), a partir de la revisión de Ignacio Vázquez.
- **Qué se corrige:** dos métricas de análisis. Las partidas registradas y sus resultados no cambian; las entradas originales se conservan tal como se escribieron.

**1. "Derrota por captura" medía otra cosa.** El análisis contaba toda derrota cuya **última jugada incluyó una captura**. Pero `Board.occupy_space` calcula el ganador al colocar la ficha y recién después aplica las conversiones, así que en algunas derrotas el rival ya ganaba con la ficha colocada y la captura fue accesoria (por ejemplo, CNT-007 `d1_H3_capturas`, apertura `4 3`). `analizar_capturas` ahora informa dos métricas: `*_con_captura_en_ultima_jugada` y `*_causadas_por_captura`. La segunda repite la última jugada sin capturas (`ganador_sin_capturas_en_la_ultima_jugada`) y cuenta la derrota solo si así no habría ganador. Hay una prueba con un caso de cada tipo.

| Corrida | Derrotas | Con captura en la última jugada | Causadas por captura |
|---|---:|---:|---:|
| CNT-007 | 182 | 152 (84 %) | **147 (81 %)** |
| CNT-008 | 61 | 54 | 51 |
| CNT-009 | 18 | 14 | 11 |
| CNT-011 | 85 | 80 | 80 |

Cifras citadas antes que cambian:
- CNT-007: el 84 % de las derrotas pasa a ser 81 % si se mide la causa.
- CNT-007, `capturas` sola a d = 1: de sus 14 derrotas, 4 tienen una captura en la última jugada y **2** son causadas por captura.
- CNT-008, W2 a d = 1: 24 de sus victorias terminan con una captura propia, y 23 son causadas por ella.

Las conclusiones cualitativas se mantienen: la captura es la principal forma de perder contra Stratego a poca profundidad, y subir el peso de `capturas` la reduce.

**2. "Aperturas salvables" estaba mal rotulado.** `clasificar_aperturas` marcaba como "perdidas forzadas" las aperturas donde **un rival perfecto** gana dentro de 8 jugadas, y llamaba "salvables" al resto. Stratego no es perfecto: por ejemplo, en `0 3 0` (forzada a d = 8) W4 pierde en 26 jugadas y W2 gana en 19. Entonces "247 de 247 en las salvables" describe solo las aperturas **sin derrota forzada detectada a 8 jugadas**, y no prueba que a d = 4 no haya derrotas evitables contra este rival. El análisis ahora usa esa etiqueta y agrega, por variante, las derrotas en aperturas que **otra variante ganó**. Es una cota inferior descriptiva de las derrotas evitables contra Stratego:

| Variante (CNT-011) | Victorias sin derrota forzada detectada (247) | Victorias con derrota forzada detectada (96) | Derrotas en aperturas que otra variante ganó |
|---|---:|---:|---|
| Alpha-Beta d = 4, W4 | 247 | 67 | 3: `0 3 0`, `3 2 5`, `5 2 3` |
| Alpha-Beta d = 4, W2 | 247 | 68 | 2: `3 2 5`, `5 2 3` |
| ExpectiMax d = 3, W4, ε = 0,5 | 246 | 69 | 2: `0 4 0`, `5 2 5` |

- **Conclusión corregida:** con 343 aperturas los tres finalistas siguen empatados dentro del error. Ninguno pierde una apertura sin derrota forzada detectada, salvo una de ExpectiMax. Pero **todos tienen derrotas evitables contra este rival** en aperturas difíciles. Queda descartada la afirmación de que a d = 4 ya no hay derrotas evitables. Por eso, probar más profundidad (d = 6–7, que según CNT-004 cabe en un tiempo similar al de Stratego) pasa a ser una mejora candidata y no una medición innecesaria.
- **Comandos:** `poetry run python experimentos_busqueda.py capturas CNT-007 CNT-008 CNT-009 CNT-011` y `poetry run python experimentos_busqueda.py aperturas CNT-011`. Este último reutiliza la clasificación a d = 8 ya guardada; borrando `analisis_aperturas.json` se recalcula desde cero (unos 10 minutos).

#### Nota sobre la caché de `clasificar_aperturas` (2026-12-05)

En la revisión del PR #20, Ignacio Vázquez detectó que la reutilización de la clasificación solo comparaba la profundidad y la cantidad de aperturas. Si se cambiaba una apertura por otra (por ejemplo `0 3 0` por su espejo `6 3 6`), se reutilizaba un resultado ajeno. Ahora `analisis_aperturas.json` guarda `huella_aperturas`, el SHA-256 del conjunto de aperturas de la corrida. Solo se reutiliza si coinciden la profundidad y la huella; un archivo del formato anterior, sin huella, se recalcula. Hay una prueba que cubre el mismo conjunto en otro orden (se reutiliza), una apertura sustituida y el formato anterior (en ambos casos se recalcula). Se recalculó desde cero la clasificación de CNT-011: las 96 aperturas con derrota forzada detectada y todas las métricas por variante coinciden con las publicadas.

### CNT-012 — Diseño factorial de los términos de evaluación (C09, iteración 5)

- **Fecha / autor:** 2026-12-05 · Juan Etchebarne (con Claude Code)
- **Tarea:** C09
- **Pregunta:** las iteraciones CNT-005 a CNT-008 probaron cada término solo y algunas combinaciones elegidas a mano. ¿Qué pasa con **todas** las combinaciones? Se prueba cada término solo, de a pares, de a tres, de a cuatro y los cinco juntos: los 31 subconjuntos no vacíos de `lineas_posibles` (lp), `lineas_de_2` (l2), `lineas_de_3` (l3), `centro` (c) y `capturas` (cap).
- **Hipótesis:** a profundidad 1 la evaluación decide casi todo, así que ahí deberían verse las diferencias. Según CNT-007 y CNT-008, l3 y cap deberían ayudar, y centro no. A d = 2–3 las diferencias deberían achicarse por efecto techo.
- **Configuración:**
  - Alpha-Beta a profundidad 1, 2 y 3, orden centro, `preferir_rapidez=True`, jugador 1 contra el Stratego oficial.
  - `aperturas(2)`: 49 partidas por variante, 93 variantes, 4.557 partidas.
  - **Pesos normalizados:** `w_i = 1000 / cota(f_i)`. Así cada término aporta como máximo ±1000 y ninguno domina por tener una escala mayor. Las cotas son 69 para lp, l2 y l3, 6 para c y 140 para cap.
  - Commit `4dce4ac`. Comando: `poetry run python experimentos_busqueda.py CNT-012 --largo-apertura 2`.
  - El resumen incluye, por profundidad, el **efecto principal** de cada término: la tasa media de las 16 combinaciones que lo incluyen menos la de las 15 que no.
  - **Advertencia:** el efecto principal es una **diferencia descriptiva entre grupos**, no un contraste emparejado. Sin el conjunto vacío el diseño no está balanceado: si agregar un término deja iguales las 15 parejas de tasas (con y sin él), la diferencia publicada no es 0 sino `(tasa del término solo − media de las 15 sin el término) / 16`. Ese desplazamiento depende de las tasas observadas y no es un margen fijo. Además, con 49 partidas el IC 95 % de cada variante es de unos ±10 puntos.
- **Resultados.** Efecto principal en puntos porcentuales de tasa de victoria; entre paréntesis, victorias del término solo sobre 49:

  | Término | d = 1 | d = 2 | d = 3 |
  |---|---:|---:|---:|
  | lp | −8,2 (21) | −3,5 (41) | −2,6 (45) |
  | l2 | −4,5 (24) | +0,5 (39) | −1,6 (44) |
  | l3 | **+6,6** (32) | +2,9 (46) | +2,7 (46) |
  | c | **−18,4** (17) | +3,4 (43) | −2,6 (42) |
  | cap | **+5,6** (35) | +2,6 (43) | +2,4 (46) |

  | Cantidad de términos | 1 | 2 | 3 | 4 | 5 |
  |---|---:|---:|---:|---:|---:|
  | Tasa media a d = 1 | 0,527 | 0,500 | 0,441 | 0,404 | 0,367 |
  | Tasa media a d = 2 | 0,865 | 0,906 | 0,916 | 0,914 | 0,918 |
  | Tasa media a d = 3 | 0,910 | 0,920 | 0,914 | 0,902 | 0,898 |

  Mejores combinaciones:
  - **d = 1:** l3+cap 44/49, cap 35, l2+l3+cap 33, l3 32.
  - **d = 2:** l2+cap y l2+l3+cap 48, l3+cap y l3+c+cap 47.
  - **d = 3:** l2+cap y l2+l3+cap 49, l3+cap, l3+c y l3+c+cap 48.

  Peores combinaciones:
  - **d = 1:** l2+c 16 y c 17.
  - **d = 3:** c, l2+c y l2+c+cap 42.

  Como control del desbalance, en la revisión del PR #25 se calculó a partir de los CSV el contraste emparejado de los 15 pares no vacíos (media de la tasa con el término menos la tasa sin él, para cada subconjunto no vacío de los otros cuatro). A d = 1 da +5,58 puntos para l3 y +4,08 para cap, con el mismo signo que la diferencia entre grupos. Este contraste no lo calcula `experimentos_busqueda.py`.

  El costo por decisión casi no depende de la evaluación: unos 8, 25 y 110 nodos a d = 1, 2 y 3.
- **Tiempo:** 5.187 s, unos 1,1 s por partida, más del doble de lo estimado en el ensayo corto.
- **Análisis:**
  - **A d = 1 la evaluación lo decide casi todo.** Allí se repite la evidencia de CNT-007 y CNT-008:
    - l3 y cap son los únicos términos con efecto positivo.
    - c es claramente dañino, porque sin búsqueda lleva a apilar en el centro sin mirar amenazas ni capturas.
    - lp también resta.
    - La mejor combinación de las 31 es **l3+cap**, los mismos dos términos de W4, ahora con pesos normalizados (2:1 en vez de 1:1). Encontrarla con un barrido completo, y no por elección manual, respalda la selección de CNT-008.
  - **Agregar términos empeora a d = 1:** la tasa media baja de 0,53 con un término a 0,37 con cinco. Cada término extra diluye la señal de l3 y cap con términos que no ayudan.
  - **A d = 2–3 hay efecto techo.** Todos los efectos quedan dentro de ±3,5 puntos, muy por debajo del error de 49 partidas, así que no se distinguen. La búsqueda compensa una evaluación pobre.
  - Las combinaciones con l2 (l2+cap y l2+l3+cap) ganan 48–49 a d = 2–3, pero a d = 1 no se sostienen: 30 y 33.
- **Conclusión:** l3 y cap son los términos útiles; c, lp y l2 no aportan o restan. Quedan tres candidatas para la profundidad de entrega: l3+cap, l2+l3+cap y l2+cap. Con 49 partidas no se pueden separar.
- **Próximo paso:** CNT-013 las compara a d = 4 con 343 aperturas.

### CNT-013 — Confirmación de las mejores combinaciones a profundidad 4 (C09, C12)

- **Fecha / autor:** 2026-12-05 · Juan Etchebarne (con Claude Code)
- **Tarea:** C09, C12
- **Pregunta:** a la profundidad de entrega (4) y con todas las aperturas de 3 jugadas, ¿alguna de las tres candidatas de CNT-012 supera a W4 de CNT-011?
- **Hipótesis:** si l2 aporta algo, l2+l3+cap o l2+cap deberían perder menos aperturas que W4. Si no, deberían quedar iguales o peor.
- **Configuración:**
  - Alpha-Beta d = 4, orden centro, `preferir_rapidez=True`, jugador 1, `aperturas(3)` (343 partidas por variante).
  - Pesos normalizados como en CNT-012.
  - Referencia: CNT-011 `alfabeta_d4_W4` (5·l3 + 5·cap), con las mismas aperturas y el mismo rival. Agente y rival son deterministas, así que no hace falta repetirla.
  - Commit `50bf01d`. Comando: `poetry run python experimentos_busqueda.py CNT-013 --largo-apertura 3`.
  - Para clasificar las aperturas se usan las 96 con derrota forzada detectada a d = 8 de CNT-011, que corresponden al mismo conjunto de aperturas.
- **Resultados:**

  | Variante | Victorias / 343 | IC 95 % | Derrotas en aperturas sin derrota forzada detectada | Derrotas en aperturas que otra variante (CNT-011 o CNT-013) ganó | Nodos por decisión |
  |---|---:|---|---:|---|---:|
  | W4 = 5·l3 + 5·cap (CNT-011) | 314 | 0,881–0,941 | 0 | 3: `0 3 0`, `3 2 5`, `5 2 3` | 363 |
  | l3+cap normalizada | 314 | 0,881–0,941 | 0 | 3: las mismas | 399 |
  | l2+cap normalizada | 314 | 0,881–0,941 | 1: `5 0 5` | 3: `3 2 5`, `5 0 5`, `5 2 3` | 362 |
  | l2+l3+cap normalizada | 311 | 0,871–0,933 | 4: `4 1 6`, `5 0 5`, `6 1 4`, `6 6 6` | 6 | 367 |

  Las seis variantes de CNT-011 y CNT-013 pierden juntas 26 aperturas. Las derrotas causadas por captura son 28 de 29 en l3+cap y en l2+cap, y 29 de 32 en l2+l3+cap.
- **Tiempo:** 758 s, unos 0,014 s por decisión.
- **Análisis:**
  - **l3+cap normalizada pierde exactamente las mismas 29 aperturas que W4.** Pasar de pesos 1:1 a 2:1 no cambia ningún desenlace a d = 4, pero sí el juego: 113 de las 343 secuencias de jugadas son distintas (por ejemplo, `0 0 5`) y el costo medio sube de 363 a 399 nodos por decisión.
  - **Agregar l2 intercambia aperturas con W4.** l2+cap y l2+l3+cap ganan `0 3 0`, que W4 pierde: W4 pierde en 26 jugadas, l2+cap gana en 15 y l2+l3+cap en 23. A cambio, l2+cap pierde `5 0 5` y l2+l3+cap pierde `4 1 6`, `5 0 5`, `6 1 4` y `6 6 6`, que W4 gana, todas sin derrota forzada detectada.
  - En la tasa total ninguna combinación supera a W4 (314, 314 y 311 frente a 314). Solo W4 y l3+cap no pierden ninguna apertura sin derrota forzada detectada.
- **Conclusión:** se confirma la elección de **W4 = 5·lineas_de_3 + 5·capturas**, priorizando la tasa total y el resultado en las aperturas sin derrota forzada detectada. Las variantes con l2 no mejoran la tasa total: ganan `0 3 0` a costa de perder otras aperturas. El barrido completo de CNT-012 y esta confirmación llegan a los mismos dos términos que la iteración manual de CNT-008. Ninguna variante de CNT-013 superó la tasa total de W4. De sus tres derrotas evitables (`0 3 0`, `3 2 5`, `5 2 3`), las dos variantes con l2 recuperaron `0 3 0` a cambio de perder otras aperturas.
