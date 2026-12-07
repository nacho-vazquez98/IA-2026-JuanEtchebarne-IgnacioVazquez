# Obligatorio de Inteligencia Artificial

**Ignacio Vázquez y Juan Etchebarne**

Ingeniería en Sistemas · Universidad ORT Uruguay · Diciembre de 2026

## Resumen

En **ACROBAT** entrenamos agentes tabulares de Q-Learning y Dyna-Q para
alcanzar la altura objetivo de Acrobot-v1. La evaluación final emparejó
tres entrenamientos por método y usó 1.000 episodios por política con
semillas reservadas. Q-Learning obtuvo un retorno medio de −329,802 con
98,20 % de éxito y Dyna-Q, −369,326 con 97,07 %. Se eligió la política
angular ACR-004, que completó sus 1.000 episodios finales.

En **COUNTER** comparamos Minimax, Alpha-Beta y Expectimax contra el
Stratego provisto. Alpha-Beta conservó la jugada y el valor de Minimax en
las 1.200 comparaciones de poda. Se eligió Alpha-Beta a profundidad 4 con
una evaluación de líneas de tres y capturas. Ganó 314 de las 343
aperturas de confirmación, incluidas las 247 en las que la búsqueda
a profundidad 8 no detectó una derrota forzada.

Ambos simuladores se ejecutaron en entornos Poetry independientes. Las
configuraciones, resultados crudos, corridas descartadas y observaciones
de revisión se detallan en el [anexo experimental](anexo_experimental.md).

## ACROBAT · Acrobot

### Entorno y representación

Acrobot-v1 simula dos eslabones articulados. El agente observa el seno y el
coseno de los dos ángulos y las dos velocidades angulares. Puede aplicar
un torque de −1, 0 o +1 a la segunda articulación. El episodio termina
cuando el extremo supera la altura objetivo y el entorno da recompensa
0 en ese paso. Los pasos anteriores reciben −1. Si no alcanza el objetivo,
el límite externo trunca el episodio a los 700 pasos. Así, resolver un
episodio en menos pasos aumenta el retorno sin descuento.

Se construyeron dos discretizaciones iniciales de igual tamaño. La grilla
directa divide las cuatro componentes trigonométricas en cuatro intervalos
cada una y cada velocidad en seis intervalos. La angular reconstruye los
ángulos con `atan2`, asigna 12 intervalos a cada ángulo y ocho a cada
velocidad, con mayor resolución cerca de cero. Ambas reservan 9.216 estados
y usan una tabla densa de 27.648 valores, 216 KiB con `float64`. La
representación angular evita reservar celdas para combinaciones de seno y
coseno incompatibles con el círculo unitario. Agrupar estados continuos en
una misma celda puede ocultar diferencias de dinámica relevantes para
los dos algoritmos.
[Validación y decisiones de discretización](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/documentaci%C3%B3n.md)

### Aprendizaje y evaluación

Q-Learning comienza con la tabla en cero. En cada paso elige una acción
al azar con probabilidad ε. En los demás pasos selecciona un máximo de
Q, con desempate uniforme. Después de observar una transición, aplica
`Q(s,a) ← Q(s,a) + α × [objetivo − Q(s,a)]`. El objetivo incluye
`γ × max Q(s',·)` si el estado siguiente admite continuar. Una
terminación usa solo la recompensa. El truncamiento por límite de pasos
cierra el episodio y conserva el valor futuro en la actualización.

Dyna-Q usa esa misma regla para las experiencias del entorno y para
experiencias del modelo aprendido. El modelo conserva la última transición
observada de cada par estado–acción. En cada paso de planificación se
sortea un estado observado y, dentro de él, una acción registrada. Con
n pasos de planificación, cada interacción real produce una actualización
directa y n simuladas. La última transición es una aproximación cuando
dos observaciones continuas caen en una misma celda y llevan a estados
siguientes distintos.
[Diseño de Dyna-Q](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/Acrobot/diseno_dyna_q.md)

El calendario de exploración desciende linealmente entre episodios,
desde ε = 1 hasta 0,05 en la configuración final. En el episodio i,
εᵢ = 1 + (ε final − 1) × i / (N − 1), con i desde 0 y N episodios.

La evaluación greedy usa la tabla Q fija y las mismas semillas iniciales
de entorno para todas las políticas. El retorno medio sin descuento es la
métrica principal. Se mide también la tasa de éxito, el retorno descontado
con γ de evaluación = 0,99 y la cantidad de pasos entre los episodios
exitosos. Cada réplica de entrenamiento es una unidad independiente para
medir dispersión. La validación permite comparar y seleccionar
configuraciones. Las semillas finales se reservan hasta cerrar la selección.
[Protocolo y semillas](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/protocolo.md)

### Proceso experimental

La primera comparación de discretizaciones mantuvo fijas la capacidad
de la tabla, la tasa α = 0,5, el descuento γ = 0,99 y una reducción lineal
de ε de 1 a 0,05 por episodio. Cada grilla se entrenó con tres semillas,
10.000 episodios por réplica y 1.000 episodios de validación greedy por
modelo. Se evaluó además una política aleatoria en las mismas semillas
de validación.

| Política | Retorno medio sin descuento | Éxito en validación | Millones de pasos de entrenamiento por réplica |
| --- | ---: | ---: | ---: |
| Grilla angular | −327,40 ± 96,61 | 97,7 % | 5,34 |
| Grilla directa uniforme | −337,91 ± 127,25 | 95,6 % | 6,38 |
| Grilla directa no uniforme | −454,69 ± 215,86 | 62,7 % | 5,88 |
| Aleatoria | −691,55 | 6,3 % | No aplica |

Los valores tras ± son desviaciones muestrales entre entrenamientos. La
grilla angular terminó con 3,68 veces más valores Q distintos de cero y
requirió 16,4 % menos pasos durante el entrenamiento. La ventaja media
emparejada en retorno greedy fue 10,51, con una desviación de 184,21.
Las tres réplicas muestran variación suficiente para conservar ambas
grillas en las siguientes pruebas. La tasa de éxito en entrenamiento y el
uso de la tabla motivaron probar una grilla directa con intervalos de
velocidad más finos cerca de cero.
[Registro de corridas y gráfico de A06](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/registro.md#acr-004-a-acr-008--comparaci%C3%B3n-de-grillas-iteraci%C3%B3n-1)

En la segunda iteración se conservaron los seis intervalos por velocidad,
con bordes más finos cerca de cero. La variante no uniforme aumentó la
tasa de éxito de entrenamiento de 27,94 % a 47,10 % y redujo 7,9 % las
interacciones necesarias. En validación greedy obtuvo un retorno menor
en los tres pares de semillas, con una diferencia media de −116,78. Una
réplica truncó los 1.000 episodios de validación. Se conservaron la
angular y la directa uniforme para la búsqueda de hiperparámetros.
[Segunda iteración de A06](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/registro.md#acr-011-a-acr-013--segunda-iteraci%C3%B3n-formal-de-grillas)

En la búsqueda de hiperparámetros, nueve combinaciones se probaron
primero con un horizonte corto. La ronda siguiente replicó cuatro
configuraciones durante 500 episodios en la grilla angular. La combinación
α = 0,25, γ = 0,995 y ε final = 0,20 obtuvo −277,12 de retorno greedy
medio y 99 % de éxito. Mejoró 91,69 puntos en promedio frente a la
configuración de referencia y la superó en los tres pares de semillas.
Se seleccionó para confirmar el resultado con 10.000 episodios y las dos
grillas conservadas. [Registro de A07](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/pull/15)

La confirmación con 10.000 episodios de entrenamiento y 1.000 de
validación por réplica cambió la selección. La combinación candidata
quedó 43,28 puntos debajo de su referencia angular y 87,01 por debajo
de la directa uniforme. En la angular, dos pares favorecieron la
candidata y una réplica solo alcanzó el objetivo en 12 de 1.000
episodios. La configuración angular de referencia mantuvo el mayor
retorno medio (−327,40). Con la mediana, la candidata angular quedaría
primera. La media refleja el costo de la réplica con bajo rendimiento.
La confirmación cambió α, γ y ε final juntos, así que el efecto aislado
de ε final queda abierto.

Se eligió ACR-004, la réplica mediana de la configuración angular de
referencia. En Linux con Python 3.12 se reprodujeron los episodios
y se confirmó la huella. En Windows con Python 3.11, Juan verificó la
misma huella, un retorno medio de −286,22 frente a −286,19 archivado y
100 % de éxito. Algunas trayectorias difirieron. La prueba de entrega
compara el NPZ y las métricas agregadas de 1.000 episodios.
[Confirmación formal](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/pull/15)
[Modelo y verificación](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/pull/19)

La primera ronda emparejada de Dyna-Q mantuvo la grilla angular, los
parámetros de referencia y 500 episodios. El retorno con 0, 5 y 15 pasos
de planificación fue −368,81, −479,12 y −423,01, respectivamente. Los
tres controles con cero pasos reprodujeron las tablas y trayectorias de
Q-Learning. Las variantes con planificación acumularon más actualizaciones
y tiempo por interacción real, con un retorno medio menor en esta ronda.
Las alternativas favorecieron a Dyna-Q para una de las tres semillas.
Esta variación motivó ensayar un paso de planificación y comprobar el
efecto de cambiar la grilla. [Registro de A11](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/pull/17)

En la segunda ronda se cruzaron 0, 1 y 15 pasos de planificación con las
grillas angular y directa uniforme, con tres semillas por configuración.
Un paso fue el mejor nivel con planificación en ambas grillas. En la
directa obtuvo una diferencia media de +29,98 puntos respecto de cero
pasos, con resultados de distinto signo entre semillas. En la angular,
un paso obtuvo −405,96 frente a −368,81 del control. Por tener el mayor
retorno medio de las variantes con planificación, la angular con un
paso pasa a la comparación de horizonte formal. Los datos actuales no
establecen una mejora general por planificar.
[Segunda ronda de A11](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/pull/17)

La discretización reúne estados continuos que pueden producir
transiciones distintas para el mismo par discreto. Reutilizar la última
transición puede amplificar una muestra poco representativa al aumentar
la planificación. Esta hipótesis queda abierta. Al comparar costos,
usamos los conteos de actualizaciones como medida principal. Los
tiempos de corridas con distinta carga son descriptivos.

### Comparación final y modelo de entrega

Se compararon las tres réplicas angulares de Q-Learning de A06 con
Dyna-Q de un paso de planificación. Los controles de Q-Learning
equivalen a Dyna-Q con cero pasos de planificación. Cada par compartió
semillas, α = 0,5, γ = 0,99, ε lineal de 1 a 0,05 y 10.000 episodios
de entrenamiento. Las huellas de los seis NPZ se fijaron según la
validación antes de evaluar las siete políticas con las mismas 1.000
semillas reservadas, 200.000–200.999.
[Protocolo de A12](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/A12/protocolo_comparacion.md)

| Política | Retorno medio sin descuento | Éxito final |
| --- | ---: | ---: |
| Q-Learning | −329,802 | 98,20 % |
| Dyna-Q, un paso | −369,326 | 97,07 % |
| Aleatoria | −691,145 | 7,30 % |

Dyna-Q mejoró +143,040 puntos en el par de semilla 10.000 y quedó
78,373 y 183,238 puntos por debajo en los otros dos. La diferencia
media fue −39,524 y su desviación muestral, 166,572 puntos. Con tres
pares, el resultado no muestra un beneficio consistente de planificar
ni establece superioridad general. El retorno móvil durante la
exploración favoreció a Q-Learning en los tres cortes comparables
de 1, 3 y 5 millones de interacciones reales. Dyna-Q hizo 16.637.847
actualizaciones reales y otras tantas simuladas, frente a 16.019.106
reales de Q-Learning, una razón de 2,08 entre los totales de ambos métodos.
Por réplica, el entrenamiento tardó 503,33–944,22 s para Q-Learning y
445,08–450,44 s para Dyna-Q. Las corridas tuvieron distinta concurrencia
en Cloud, por lo que el costo se compara mediante los conteos de pasos y
actualizaciones.
[Curvas, costos y resultados por réplica](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/A12/resultados.md)

Se conserva ACR-004 como modelo de entrega. En la evaluación final
obtuvo −285,778 y completó los 1.000 episodios. ACR-069 quedó como
representante de Dyna-Q por su retorno mediano en validación. Juan
repitió su evaluación final en Windows con Python 3.11.8 y obtuvo
−363,759 y 95,7 % de éxito, frente a −364,151 y 95,3 % en Linux.
[Revisión de A12](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/pull/16#pullrequestreview-6205783123)
[Modelo ACR-004 y aceptación](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/A08/seleccion.md)

![Retorno medio acumulado de ACR-004 en los 1.000 episodios finales](../experimentos/acrobot/A12/evaluacion_final/ACR-004/utilidad.png)

*Figura 1. La media acumulada del retorno sin descuento estima la
utilidad inicial de la política en el conjunto final.*

![Curvas de aprendizaje por episodios y por interacciones reales](../experimentos/acrobot/A12/aprendizaje.png)

*Figura 2. Retorno móvil de 100 episodios durante el entrenamiento.
Se muestran tres réplicas por método, con exploración.*

![Retorno y éxito por semilla de entrenamiento](../experimentos/acrobot/A12/evaluacion.png)

*Figura 3. Evaluación final por par de semillas. La línea discontinua
corresponde a la referencia aleatoria.*

### Reproducción del modelo

Desde `Acrobot/`, con las dependencias bloqueadas instaladas, ejecutar
estos comandos con una carpeta de salida nueva:

```sh
poetry run python -B experimentos_qlearning.py evaluar --modelo ../experimentos/acrobot/ACR-004/entrenamiento/modelo.npz --conjunto validacion --episodios 1000 --salida ../.CODEX/validacion-informe
poetry run python -B ../experimentos/acrobot/A08/verificar_aceptacion.py ../experimentos/acrobot/ACR-004 ../.CODEX/validacion-informe
```

En Linux con Python 3.12.14, la ejecución sobre el código integrado
repitió los 1.000 episodios de validación, con retorno medio de −286,194 y
100 % de éxito. El procedimiento compara la huella SHA-256 y admite
diferencias absolutas de hasta 5 puntos de retorno y 1 punto porcentual
de éxito para la aceptación entre plataformas.
[Procedimiento A08](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/A08/aceptacion.md)

## COUNTER · Connect Four

### Simulador y protocolo

El tablero tiene seis filas y siete columnas. Cada agente elige una
columna disponible, la ficha cae por gravedad y el entorno comprueba
cuatro en línea y empate. La variante de la cátedra permite convertir
fichas rivales encerradas entre dos propias en horizontal o diagonal.
El sucesor se genera sobre una copia del tablero y reutiliza la lógica
de colocación y captura del simulador. La evaluación se calcula desde
la perspectiva del agente que decide.
[Simulador y agentes](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/2258dee330f096f70c7f1aecfaf5d48dcd1fcebc/ConnectFour/busqueda.py)

En los torneos el agente evaluado juega primero y se enfrenta al
`Stratego(2, 4)` oficial como jugador 2. Al ser deterministas, las
variantes se compararon con las mismas aperturas forzadas. Dos columnas
iniciales generan 49 aperturas. Tres generan 343 y también fijan la
segunda jugada del agente evaluado. Se registraron victorias, derrotas,
empates, duración, decisiones y nodos, junto con la secuencia de cada
partida. En CNT-001, el agente aleatorio ganó 14 de 100 partidas con
semillas 0–99 y sin aperturas forzadas. Sirve como referencia inicial
bajo ese protocolo.
[Registro de COUNTER](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/2258dee330f096f70c7f1aecfaf5d48dcd1fcebc/experimentos/counter/registro.md)

### Búsqueda y evaluación

Minimax maximiza el valor en los turnos del agente y lo minimiza en los
del rival. Alpha-Beta aplica la misma regla y descarta ramas que ya no
pueden cambiar la decisión. Se probaron el orden natural de columnas y
el orden desde el centro (3, 2, 4, 1, 5, 0, 6). En Expectimax, el turno
del rival devuelve el promedio ponderado entre sus respuestas legales.
Se usaron dos modelos: uno uniforme y otro ε-greedy que reparte ε entre
las respuestas legales y concentra 1 − ε en las que minimizan la
evaluación a un paso. Los empates entre mejores respuestas se reparten.

En nodos no terminales la evaluación es una suma ponderada de cinco
posibles términos: ventanas todavía ganables, líneas de dos o de tres
fichas con casillas libres, presencia en el centro y oportunidades de
captura. Cada término compara el tablero propio con el rival. Las
victorias y derrotas reciben una utilidad de magnitud superior a la
evaluación heurística y el empate vale cero. La opción
`preferir_rapidez` favorece las victorias cercanas y posterga las derrotas
dentro del horizonte.
[Evaluación y cotas](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/2258dee330f096f70c7f1aecfaf5d48dcd1fcebc/ConnectFour/heuristicas.py)

### Proceso experimental

**Impacto de la poda (CNT-004).** Sobre 60 posiciones no terminales,
se cruzaron dos evaluaciones, dos órdenes y cinco profundidades
comparables. Las 1.200 jugadas y valores elegidos coincidieron entre
Minimax y Alpha-Beta. Con `lineas_posibles` a profundidad 5, Minimax
visitó 14.492 nodos de media y Alpha-Beta 1.052 con orden centro. La
media de las proporciones por posición fue 6,86 % y el tiempo medio
pasó de 0,237 a 0,017 s por decisión. Se mantuvo Alpha-Beta con orden
centro para los torneos de heurísticas.
[Datos de la poda](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/counter/CNT-004/resumen.json)

**Heurísticas y pesos (CNT-003, CNT-005–008).** Las correlaciones en
partidas aleatorias orientaron la primera selección de términos. En el
torneo inicial, el ajuste de utilidad por distancia elevó las victorias
de 288 a 294 sobre 294 y acortó las partidas, por lo que se mantuvo. Para
distinguir heurísticas que ganaban casi siempre a profundidad 4, se
repitió el torneo a profundidades 1–3. En CNT-007 se determinó que 147
de 182 derrotas fueron causadas por una captura. Eso motivó aumentar su
peso. A profundidad 1, aumentar ese peso de 2 a 5 y a 10 en la misma
combinación llevó las victorias de 29 a 36 y a 48 de 49. W4, con dos
términos de peso 5, logró 144 de 147 entre las tres profundidades. W2,
con cuatro términos, obtuvo 145.
[Registro y corrección de la métrica de capturas](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/2258dee330f096f70c7f1aecfaf5d48dcd1fcebc/experimentos/counter/registro.md)

**Modelo del rival (CNT-009 y CNT-010).** Expectimax uniforme ganó 277
de 294 frente a 293 de Alpha-Beta en las configuraciones comparables.
El análisis de jugadas mostró que promediar respuestas débiles podía
ocultar una refutación que Stratego encontraba. Con W4, modelar al
rival con ε = 0,5 mejoró de 139 a 146 victorias sobre 147. Con ε = 0,
el resultado bajó a 140. Alpha-Beta con W4 obtuvo 147 y, a profundidad
4, demandó 0,013 s por decisión frente a 0,193 s de Expectimax con
ε = 0,5. Estos tiempos corresponden a las corridas registradas.
[Resultados de los modelos del rival](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/counter/CNT-010/resumen.json)

**Confirmación de los finalistas (CNT-011).** Con todas las aperturas
de tres jugadas, la diferencia de una victoria quedó acompañada de
costos y patrones de derrota distintos. La clasificación a profundidad
8 detectó 96 aperturas con derrota forzada frente a un rival perfecto.
Contra Stratego, incluso dentro de ese subgrupo hubo victorias. La
clasificación describe el horizonte de búsqueda y se usó para
contextualizar los resultados.

| Variante | Victorias | Derrotas | Empates | Victorias en las 247 aperturas sin derrota forzada detectada | Tiempo medio por decisión |
| --- | ---: | ---: | ---: | ---: | ---: |
| Alpha-Beta d = 4, W4 | 314 | 29 | 0 | 247 | 19,26 ms |
| Alpha-Beta d = 4, W2 | 315 | 28 | 0 | 247 | 16,70 ms |
| Expectimax d = 3, W4, ε = 0,5 | 315 | 28 | 0 | 246 | 21,15 ms |

[Datos de las 343 aperturas](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/counter/CNT-011/resumen.json)

**Barrido de términos (CNT-012 y CNT-013).** Se probaron los 31
subconjuntos no vacíos de los cinco términos, normalizados por sus
cotas, a profundidades 1, 2 y 3. Fueron 4.557 partidas. A profundidad
1, la mejor combinación normalizada fue líneas de tres y capturas,
con 44 de 49 victorias. El contraste emparejado sobre los 15
subconjuntos no vacíos estimó +5,58 puntos porcentuales para líneas de
tres y +4,08 para capturas. La diferencia descriptiva de medias entre
grupos también fue positiva para ambos términos. A profundidad 4
se confirmaron tres combinaciones sobre las mismas 343 aperturas.
Las dos variantes con líneas de dos ganaron `0 3 0`, donde W4 perdió,
y cedieron otras aperturas. La variante normalizada de líneas de tres
y capturas igualó los 343 desenlaces de W4. Cambió 113 secuencias y
visitó 399 nodos por decisión frente a 363 de W4.
[Resultados factoriales](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/2258dee330f096f70c7f1aecfaf5d48dcd1fcebc/experimentos/counter/CNT-012/resumen.json) · [Confirmación](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/2258dee330f096f70c7f1aecfaf5d48dcd1fcebc/experimentos/counter/CNT-013/resumen.json)

![Efecto de la poda y confirmación de las ponderaciones finales](figuras/counter_busqueda.png)

*Figura 4. Izquierda: nodos medios por posición en CNT-004 con
`lineas_posibles`. Derecha: victorias frente a Stratego en CNT-013 y
W4 de CNT-011 sobre las mismas 343 aperturas.*

### Agente elegido y límites

Se eligió **Alpha-Beta a profundidad 4**, con
**W4 = 5 × líneas de tres + 5 × capturas**, orden desde el centro y
`preferir_rapidez=True`. W4 quedó a una victoria de los otros finalistas
en CNT-011, ganó las 247 aperturas sin derrota forzada detectada y
mantuvo ese rendimiento frente a las alternativas de CNT-013 con dos
términos y sin un modelo probabilístico del rival. Se ejecuta desde
`ConnectFour/` con `poetry run python agente_final.py --sin-tablero`.

Las comparaciones describen el Stratego oficial y las aperturas ensayadas.
Se conservaron como limitaciones las derrotas evitables en algunas
aperturas y la falta de mediciones de una búsqueda más profunda contra
ese rival. En CNT-004 se midió el costo de expandir hasta profundidad 7,
lo que sirve para presupuestar ese estudio. Los tiempos totales
anómalos de CNT-008 y CNT-011 se conservaron en el registro y el
análisis de costo usa tiempos por decisión y nodos.
[Implementación del agente](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/2258dee330f096f70c7f1aecfaf5d48dcd1fcebc/ConnectFour/agente_final.py) · [Selección del equipo](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/pull/25)

## Uso de inteligencia artificial generativa

- **OpenAI Codex en Codex Cloud** se usó para apoyar la implementación y
  prueba de ACROBAT, automatizar experimentos, verificar modelos y
  métricas, revisar código y resultados de COUNTER, y preparar borradores
  de documentación, gráficos e integración del informe.
- **Claude Code** se usó como apoyo en COUNTER para la implementación,
  pruebas, experimentos y registro de resultados. Las entradas CNT-001
  a CNT-013 identifican el uso de la herramienta y la participación de
  Juan Etchebarne.
  [Atribución registrada en COUNTER](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/2258dee330f096f70c7f1aecfaf5d48dcd1fcebc/experimentos/counter/registro.md)

El equipo coteja las cifras con los registros y revisa el código y el
texto antes de presentar el informe.

## Referencias

- Universidad ORT Uruguay. *Obligatorio de Inteligencia Artificial, agosto de 2026*. Enunciado y simuladores de la cátedra.
- Sutton, R. S. y Barto, A. G. (2018). *Reinforcement Learning: An Introduction*, 2.ª ed., §§ 8.1–8.2. [Libro](http://incompleteideas.net/book/the-book-2nd.html)
- Russell, S. y Norvig, P. (2021). *Artificial Intelligence: A Modern Approach*, 4.ª ed., cap. 5. [Libro](https://aima.cs.berkeley.edu/)
- [Anexo experimental completo](anexo_experimental.md)
