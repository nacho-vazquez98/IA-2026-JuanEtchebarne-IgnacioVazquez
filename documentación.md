# Registro de decisiones del obligatorio de Inteligencia Artificial

Este archivo es una **bitácora técnica compartida** para ACROBAT y COUNTER. Su objetivo es conservar las decisiones importantes y su justificación, como insumo para el informe final que elaborarán y revisarán los estudiantes.

## Reglas de registro

- Registrar únicamente decisiones técnicas importantes, con su motivo, alternativas relevantes, consecuencias y evidencia disponible.
- No inventar métricas, pruebas ni justificaciones a posteriori.
- Antes de incorporar una decisión dudosa, consultar al usuario.
- Agregar nuevas entradas sin reescribir ni eliminar el trabajo del otro integrante.
- Cada modificación debe formar parte de la rama de la feature correspondiente.

## Decisiones

Cada entrada va en la sección de su proyecto: **ACROBAT** o **COUNTER**. Las decisiones que afectan a los dos proyectos van en **Decisiones comunes**. Las entradas nuevas se agregan al final de la sección correspondiente, así cada integrante edita solo la suya.

<!--
Modelo sugerido para futuras entradas:

### AAAA-MM-DD — [ACROBAT o COUNTER] — Título de la decisión
- **Tarea:** Axx / Cxx / Pxx / Ixx.
- **Decisión:** ...
- **Justificación:** ...
- **Alternativas consideradas:** ...
- **Impacto o limitaciones:** ...
- **Evidencia / cómo se verificó:** ...
-->

## Decisiones comunes

### 2026-11-17 — Entornos de Poetry independientes

- **Tarea** — P03.
- **Decisión** — Conservar los manifiestos, archivos de bloqueo y configuraciones de Poetry provistos para Acrobot y Connect Four. Cada proyecto usa una `.venv` local y mantiene sus versiones resueltas en su propio `poetry.lock`.
- **Motivo** — La consigna pide dos entornos separados. Compartir un entorno o un archivo de bloqueo acoplaría las dependencias. Por ejemplo, Acrobot declara `pygame` para el modo gráfico y Connect Four renderiza el tablero en la terminal.
- **Verificación** — Los dos archivos de bloqueo coinciden con las declaraciones de sus manifiestos, y ambas configuraciones habilitan `.venv` dentro del proyecto. La instalación y la ejecución de los simuladores corresponden a P04.

### 2026-12-07 — Informe integrado y anexo experimental

- **Tareas** — I02, I03 e I04.
- **Decisión** — Mantener un cuerpo editable en Markdown para la síntesis y un anexo separado con los registros de ambos proyectos, incluidas las variantes descartadas. Los enlaces de evidencia apuntan a los commits que se cotejaron.
- **Verificación** — Las 30 pruebas de Acrobot pasaron. ACR-004 reprodujo los 1.000 episodios de validación en Linux con Python 3.12.14 y los resúmenes de A12 coincidieron con los archivos versionados. El capítulo de COUNTER usa los resultados de CNT-012 y CNT-013 de la revisión aprobada del PR #25.
- **Pendientes de entrega** — Revisión del texto y de la declaración de IA por el equipo, integración, maquetación y verificación del PDF y del paquete de entrega.

## ACROBAT — Acrobot (Q-Learning y Dyna-Q)

### 2026-11-17 — ACROBAT — Contrato de Acrobot y discretizaciones iniciales

**P04 y A01.** Se usó Python 3.12.14 y Poetry 2.1.1 en Codex Cloud, con
`poetry check --lock`, `poetry env use "$(command -v python3.12)"` y
`poetry sync --no-interaction` desde `Acrobot/`. El entorno bloqueado instaló
Gymnasium 1.1.1 y NumPy 1.26.4. Se mantuvo el límite de 700 pasos del notebook
y se ejecutó sin renderizado con `poetry run python validar_entorno.py`.

- La observación `float32` es `[cos(θ₁), sin(θ₁), cos(θ₂), sin(θ₂), ω₁, ω₂]`.
  El espacio usa `[-1, 1]` para cada seno y coseno y topes simétricos de
  aproximadamente 12.5664 y 28.2743 rad/s para las velocidades.
- Las acciones `0, 1, 2` aplican torques `−1, 0, +1`. El simulador alcanza
  el objetivo cuando `−cos(θ₁) − cos(θ₁ + θ₂) > 1`. Devuelve `0` en ese
  paso y `−1` en los demás. `TimeLimit` gestiona el truncamiento.
- Con semilla 42, la política aleatoria usó las tres acciones, truncó al
  paso 700 y acumuló −700. Las velocidades observadas fueron
  `[−3.2595, 3.3384]` y `[−6.1731, 6.3617]` rad/s.
- Con la misma semilla, aplicar torque en el sentido de la segunda velocidad
  alcanzó el objetivo al paso 67, con retorno −66 y recompensa final 0.
  Sus velocidades fueron `[−4.3382, 4.0914]` y `[−6.7032, 7.6021]` rad/s.
  Las dos políticas reprodujeron exactamente observaciones, acciones,
  recompensas y banderas al repetir sus corridas.

**A02 y A03.** El notebook consume las observaciones directamente. El repositorio
y Acrobot-v1 no ofrecen una grilla reutilizable. La transformación usa el
`Box` del entorno para obtener los topes y `numpy.searchsorted` para ubicar
cada valor entre bordes configurables.

| Variante | Dimensiones e intervalos | Celdas Q con 3 acciones |
| --- | --- | ---: |
| Directa | 4 intervalos uniformes por seno y coseno en [−1, 1] y 6 por velocidad entre sus topes | 27 648 |
| Angular | 12 intervalos uniformes por ángulo en [−π, π) y 8 por velocidad, con bordes de −1, −0.5, −0.25, −0.125, 0, 0.125, 0.25, 0.5 y 1 veces su tope | 27 648 |

Ambas grillas reservan 9 216 estados y 216 KiB para una tabla densa
`float64` con tres acciones. La directa evita recuperar ángulos, pero
reserva celdas para pares seno/coseno incompatibles con el círculo unitario.
La angular recupera cada ángulo con `atan2`, asigna más resolución a las
velocidades bajas observadas y conserva los topes físicos para trayectorias
futuras. La separación de estados cercanos a lados opuestos de ±π puede
afectar el aprendizaje. Ambas variantes asignan un borde interno al
intervalo de su derecha, saturan valores finitos fuera de rango y
rechazan observaciones de forma incorrecta o con valores no finitos.

`poetry run python -m unittest -v` ejecutó cinco pruebas con éxito. Cubren
extremos, saturación, bordes internos, equivalencia de ±π, entradas inválidas
y claves repetibles para indexar ambas tablas Q en las 769 observaciones de
las dos trayectorias. Las corridas verifican el contrato y muestran rangos
de ejemplo. Queda pendiente medir cobertura y aprendizaje con más semillas
y comparar las variantes en A06.

### 2026-11-22 — ACROBAT — Actualización Q-Learning y fin de episodio

- **Tarea** — A04.
- **Representación** — Una tabla densa `float64` inicializada en cero, con las
  dimensiones del discretizador y un eje final para las acciones de Acrobot.
  El agente usa las claves de A03 tanto para elegir acciones como para actualizar
  la tabla a partir de cada transición observada.
- **Exploración** — En cada paso, con probabilidad ε se elige cualquiera de las
  acciones uniformemente. En el resto de los casos se escoge un máximo de Q,
  con desempate uniforme para evitar favorecer un índice cuando varios valores
  coinciden. El agente tiene su propio generador con semilla opcional. Quien
  ejecuta el episodio aporta ε, lo que permite variar su valor entre episodios
  y elegir solo máximos con ε = 0.
- **Objetivo de la actualización** — Con tasa α, se incorpora una fracción α de
  la diferencia entre el objetivo y el valor Q actual. El objetivo es
  `recompensa + γ × max Q(estado_siguiente, ·)` si el ambiente sigue en un
  estado no terminal y `recompensa` si Gymnasium indica `terminated`.
  Un truncamiento por límite externo cierra el episodio y conserva el valor
  del estado siguiente. Si ambas banderas son verdaderas, el estado es terminal.
- **Evidencia** — `poetry run python -B -m unittest -v` desde `Acrobot/` pasó
  11 pruebas. Se verificaron la actualización numérica, las tres combinaciones
  de fin de episodio, la elección de acciones legales en los extremos de ε y la
  igualdad de la tabla tras repetir la corrida con cada grilla. En una
  comprobación sin renderizado con semilla 42 para agente y entorno, α = 0.5,
  γ = 0.9 y ε = 0.2, ambas grillas completaron 700 pasos por truncamiento con
  retorno −700. La directa actualizó 322 celdas a valores distintos de cero
  (0.072 s) y la angular 477 (0.071 s). Estas corridas verifican que las
  actualizaciones llegan a la tabla. La comparación de desempeño corresponde a
  A06, usando el protocolo de entrenamiento y evaluación de A05.

### 2026-11-26 — ACROBAT — Protocolo de evaluación y persistencia

- **Tareas** — P05 y A05.
- **Métrica** — La utilidad inicial se estima con el retorno observado medio
  sin descuento porque refleja éxitos y duración con la misma escala para
  todas las políticas. En las mismas trayectorias se calcula el retorno
  descontado con γ de evaluación de 0,99, la tasa de éxito y los pasos medios
  entre éxitos. Para los modelos tabulares también se registra el máximo Q
  inicial como diagnóstico.
- **Reproducibilidad** — Se fijaron conjuntos disjuntos de semillas para el
  entrenamiento, la validación y la evaluación final. La tabla se guarda en
  NPZ, con la configuración necesaria para reconstruir su grilla y sus
  hiperparámetros. El evaluador carga el modelo en un proceso independiente y
  no actualiza la tabla. Se usa Matplotlib para generar el gráfico en el
  entorno Poetry de Acrobot.
- **Protocolo** — [Protocolo experimental y comandos](experimentos/acrobot/protocolo.md).
### 2026-11-27 — ACROBAT — Diseño de Dyna-Q para Acrobot

- **Tarea** — A09.
- **Decisión** — Guardar la última transición por par estado y acción
  observado, muestrear en dos etapas y reutilizar la actualización de
  A04. La planificación usa un generador separado de la política.
- **Alternativa** — Guardar frecuencias por resultado. Requiere más memoria
  y muestreo adicional. Se estudiará si la discretización produce resultados
  distintos con frecuencia y limita el rendimiento de la planificación.
- **Consecuencias** — Con n = 0 se obtiene Q-Learning para las mismas
  semillas. El modelo de transición se conserva en memoria y la tabla
  persistida se usa para evaluar la política.
- **Evidencia** — [Diseño y verificaciones para A10](Acrobot/diseno_dyna_q.md).

### 2026-11-27 — ACROBAT — Primera comparación emparejada de grillas

- **Tarea** — A06, iteración 1.
- **Decisión** — Conservar ambas grillas como referencia. La diferencia
  media de retorno greedy de 10,51 puntos tiene una desviación estándar
  de 184,21 entre los tres pares, así que la muestra es insuficiente para
  distinguir las políticas finales.
- **Resultado** — Durante el entrenamiento, la angular alcanzó el objetivo
  en 61,32 % de los episodios y la directa en 27,94 %. Con el mismo número
  de episodios, la angular realizó 16,4 % menos pasos. Las dos tablas
  ocupan 216 KiB y la angular terminó con 3,68 veces más celdas Q con
  valor distinto de cero.
- **Siguiente hipótesis** — Probar bordes de velocidad más finos cerca de
  cero en la directa, con la misma representación y cantidad de intervalos,
  para medir el efecto de los bordes sobre el aprendizaje.
- **Evidencia** — [Registro y resultados](experimentos/acrobot/registro.md#acr-004-a-acr-008--comparación-de-grillas-iteración-1).

### 2026-11-27 — ACROBAT — Resolución de velocidad en la grilla directa

- **Tarea** — A06, iteración 2.
- **Decisión** — Agregar `directa_no_uniforme`, una variante que conserva
  la representación trigonométrica y la cantidad de intervalos. Los
  bordes de velocidad concentran resolución alrededor de cero y mantienen
  los límites de Acrobot-v1.
- **Motivo** — La comparación inicial cambió la representación y los
  bordes de velocidad a la vez. Esta variante permite medir el efecto
  de los bordes con el mismo tamaño nominal de tabla.
- **Evidencia** — Con una semilla y 100 episodios de entrenamiento, la
  variante obtuvo 25 éxitos de 30 en validación frente a 1 de 30 de la
  directa uniforme. Se necesita la comparación emparejada formal para
  decidir su incorporación a A07. [Registro del piloto](experimentos/acrobot/registro.md#acr-009-y-acr-010--piloto-de-la-segunda-iteración-de-grillas).

### 2026-11-27 — ACROBAT — Selección de grillas después de la prueba formal

- **Tarea** — A06, iteración 2.
- **Resultado** — La directa no uniforme subió el éxito de entrenamiento
  de 27,94 % a 47,15 % y dejó 5.361 celdas Q distintas de cero frente a
  2.386 de la uniforme. Con ε = 0, su retorno fue inferior en los tres
  pares y una réplica obtuvo cero éxitos de 1.000.
- **Decisión** — Mantener angular y directa uniforme para A07. La no
  uniforme queda como resultado experimental de la segunda iteración.
  La selección prioriza el retorno greedy en las mismas semillas.
- **Evidencia** — [Corridas y comparación formal](experimentos/acrobot/registro.md#acr-011-a-acr-013--segunda-iteración-formal-de-grillas).

### 2026-11-27 — ACROBAT — Implementación tabular de Dyna-Q

- **Tarea** — A10.
- **Decisión** — `AgenteDynaQ` reutiliza el ciclo de episodios, la política y la
  actualización de Q-Learning. Después de cada transición real, registra el
  último resultado del par observado y realiza `pasos_planificacion`
  actualizaciones con transiciones del modelo. El generador de planificación
  se deriva de la semilla del agente por separado del de la política.
- **Fin de episodio** — Una terminación elimina el valor futuro en ambas
  actualizaciones. Un truncamiento por límite de pasos conserva ese valor.
- **Uso** — Instanciar `AgenteDynaQ` con la grilla y el número de acciones del
  entorno, y pasarlo a `entrenar` en `Acrobot/experimentos_qlearning.py`.
  Con cero pasos simulados, el agente reproduce Q-Learning con las mismas
  semillas y mantiene vacío el modelo de transiciones. El formato NPZ guarda
  la tabla y su configuración para la evaluación. El modelo de transiciones
  queda en memoria durante el entrenamiento.
- **Evidencia** — [Pruebas de Dyna-Q](Acrobot/test_dyna_q.py). Casos numéricos
  de actualización real y simulada, reemplazo y muestreo de transiciones,
  separación de semillas y equivalencia con Q-Learning. En una prueba breve
  con Acrobot-v1 se comprobaron dos actualizaciones simuladas por paso
  real y se evaluó el NPZ desde otro proceso. La comparación de rendimiento
  corresponde a A11 y A12.

### 2026-11-28 — ACROBAT — Búsqueda de hiperparámetros de Q-Learning

- **Tarea** — A07, piloto exploratorio.
- **Decisión** — Replicar en la grilla angular las dos combinaciones con
  mayor retorno del piloto, junto con el control de A06 y una combinación
  intermedia de α y γ. Las dos variantes destacadas conservaron un ε final
  de 0,20.
- **Motivo** — En los cuatro pares con los mismos α y γ, ε final de 0,20
  dio mayor retorno de validación que 0,02. La réplica con tres semillas
  permitirá comprobar si la diferencia persiste más allá del único
  entrenamiento breve de cada configuración.
- **Siguiente paso** — Tras integrar A06, medir el retorno greedy con
  500 episodios de entrenamiento por réplica. La confirmación formal
  vuelve a comparar las grillas angular y directa uniforme.
- **Evidencia** — [Registro, resultados y protocolo de A07](experimentos/acrobot/A07/registro.md).

### 2026-12-02 — ACROBAT — Selección exploratoria de hiperparámetros

- **Tarea** — A07, ronda de 500 episodios con tres semillas.
- **Decisión** — Confirmar la combinación α = 0,25, γ = 0,995 y
  ε final = 0,20 en las dos grillas de A06. Mejoró el retorno greedy
  frente al control en las tres semillas, con +91,69 puntos de media.
- **Alternativas** — Las otras dos configuraciones redujeron el retorno
  medio. El horizonte abreviado sirve para seleccionar candidatos a
  confirmar. La elección final requiere la comparación formal con
  10.000 episodios y validación de 1.000.
- **Evidencia** — [Registro y resultados de A07](experimentos/acrobot/A07/registro.md#acr-029-a-acr-040--resultados-de-la-ronda-exploratoria).

### 2026-12-04 — ACROBAT — Selección formal de Q-Learning

- **Tarea** — A07, confirmación con 10.000 episodios, dos grillas y
  tres pares de semillas.
- **Resultado** — La candidata de la ronda exploratoria quedó por
  debajo de su control por 43,28 puntos en angular y por 87,01 en
  directa uniforme. La variación por semilla fue mayor en la candidata.
- **Decisión** — Conservar la grilla angular con α = 0,5, γ = 0,99 y
  ε lineal de 1 a 0,05. Fue la de mayor retorno medio de validación.
  ACR-004 es la réplica de retorno mediano de esa configuración.
- **Evidencia** — [Confirmación formal de A07](experimentos/acrobot/A07/registro.md#acr-050-a-acr-055--confirmación-formal-en-dos-grillas).

### 2026-11-28 — ACROBAT — Presupuesto exploratorio de Dyna-Q

- **Tarea** — A11, piloto y preparación de la primera ronda.
- **Decisión** — Comparar 0, 5 y 15 actualizaciones simuladas por paso real
  primero en la grilla angular con tres semillas emparejadas. Mantener la
  misma tasa de aprendizaje, descuento y exploración para aislar el efecto
  de la planificación.
- **Motivo** — En el piloto, las actualizaciones simuladas elevaron el
  costo de entrenamiento por interacción real. La señal de rendimiento
  varió entre grillas y puntos de control, por lo que una réplica no basta
  para seleccionar una configuración. Se pospone la prueba en ambas grillas
  hasta contar con evidencia de la primera ronda.
- **Evidencia** — [Resultados y protocolo de A11](experimentos/acrobot/A11/registro.md).

### 2026-12-02 — ACROBAT — Efecto de la planificación en la primera ronda

- **Tarea** — A11, grilla angular con tres semillas emparejadas.
- **Resultado** — El retorno medio con 5 y 15 pasos cayó en 110,31 y
  54,20 puntos frente al control, respectivamente. Con cero pasos se
  reprodujeron exactamente las corridas de Q-Learning de A07 para las
  tres semillas.
- **Decisión** — Explorar un paso de planificación y controlar el
  efecto de la discretización usando la grilla directa uniforme. La
  primera ronda usó un calendario de ε de 500 episodios.
- **Evidencia** — [Registro y resultados de A11](experimentos/acrobot/A11/registro.md#acr-041-a-acr-049--primera-ronda-exploratoria).

### 2026-12-04 — ACROBAT — Selección de Dyna-Q tras contrastar dos grillas

- **Tarea** — A11, segunda ronda de 500 episodios con tres semillas.
- **Decisión** — Llevar la angular con un paso de planificación a A12.
  Obtuvo el mejor retorno medio entre las variantes con planificación
  (−405,96), frente a −368,81 del control angular.
- **Alternativas y costo** — Un paso mejoró 29,98 puntos en promedio en
  la directa uniforme, con diferencias de signo entre semillas. Quince
  pasos empeoraron el retorno medio en ambas grillas. En la directa
  uniforme, uno y quince pasos costaron 1,40 y 2,71 veces el tiempo por
  interacción real del control, respectivamente.
- **Evidencia** — [Ronda emparejada de Dyna-Q](experimentos/acrobot/A11/registro.md#acr-056-a-acr-067--segunda-ronda-con-dos-grillas).

### 2026-12-04 — ACROBAT — Modelo de Q-Learning aceptado para la entrega

- **Tarea** — A08.
- **Decisión** — Entregar el NPZ archivado de ACR-004, la réplica
  mediana de la configuración seleccionada en A07. Se conserva su
  procedencia de A06 y se reservan las semillas finales para A12.
- **Evidencia** — En Linux con Python 3.12.14 se reprodujeron
  exactamente los episodios y se comprobó la huella del NPZ. En
  Windows se verificó la misma huella y el rendimiento agregado.
  La aceptación compara 1.000 episodios con tolerancias de retorno
  y éxito. [Modelo y verificación](experimentos/acrobot/A08/seleccion.md).

### 2026-12-05 — ACROBAT — Comparación final bajo el mismo horizonte de entrenamiento

- **Tarea** — A12. Se compararon tres pares con grilla angular, 10.000
  episodios de entrenamiento y 1.000 episodios finales por política.
- **Decisión** — Conservar Q-Learning ACR-004 para la entrega. Obtuvo
  −285,778 de retorno medio y completó los 1.000 episodios finales.
  Dyna-Q ACR-069 se archiva como representante por la mediana de
  validación. La selección precedió a la evaluación final.
- **Evidencia** — Q-Learning obtuvo −329,802 y Dyna-Q −369,326 como
  promedios por método. Dyna-Q ganó un par de semillas y perdió dos,
  con alrededor de 2,08 veces las actualizaciones totales en el lote.
  Los tiempos de reloj corresponden a condiciones de concurrencia
  distintas. [Comparación, gráficos y evidencia](experimentos/acrobot/A12/resultados.md)

## COUNTER — Connect Four (Minimax, Alpha-Beta y Expectimax)

### 2026-11-24 — COUNTER — Rival oficial y protocolo base de partidas

- **Tarea** — C01, P05 y P06.
- **Decisión** — Evaluar contra el Stratego que entrega la cátedra, sin modificarlo: `load_enemy_agent()` (`Stratego(2, 4)`) como jugador 2. Nuestro agente siempre empieza, como en `play_vs_loaded_agent`. Las partidas se juegan con `arena.jugar_partida`, que reproduce los turnos de `play_vs_other_agent` sin imprimir, mide el tiempo por decisión y devuelve el ganador. Los resultados crudos se guardan en `experimentos/counter/CNT-NNN/` y cada corrida se anota en `experimentos/counter/registro.md`.
- **Motivo** — El equipo eligió ceñirse a la configuración de la cátedra. `play_vs_other_agent` imprime el tablero, no devuelve el ganador y no mide tiempos. Para no modificar el código entregado se agregó un módulo aparte que reutiliza el entorno, `Board` y `load_enemy_agent`.
- **Alternativas consideradas** — (B) construir Stratego con el número que corresponde a su turno y alternar quién empieza; (C) evaluar con las dos configuraciones. Se descartaron para no apartarse de lo entregado.
- **Impacto o limitaciones** — `Stratego(a, d)` se asigna el jugador `(a % 2) + 1`, así que el oficial evalúa como si fuera el jugador 1 aunque juega como jugador 2. En CNT-002 esa configuración ganó menos contra un agente aleatorio que la coincidente (86 contra 94 victorias de 100 como jugador 2). Como Stratego es determinista, contra un agente determinista hay una sola partida posible por configuración; se usarán aperturas forzadas y su tamaño se definirá en C08. Además, el simulador tiene una regla de **captura**: una ficha rival encerrada en horizontal o diagonal pasa al jugador que la encierra, y esa captura puede completar un cuatro en línea. Las heurísticas deberán considerarlo.
- **Evidencia** — `test_arena.py` (11 pruebas: reglas de captura, ausencia de captura vertical, determinismo de Stratego, equivalencia con `play_vs_other_agent`). CNT-001: el agente aleatorio gana 14 de 100 partidas contra el Stratego oficial. CNT-002: comparación de las cuatro combinaciones de constructor y turno.
- **Actualización (2026-11-24)** — Juan Etchebarne confirmó que la asignación de jugador del Stratego oficial es **intencional**. Se mantiene la evaluación contra `load_enemy_agent()` sin cambios, y en el informe se describirá como una característica del rival, no como un error.

### 2026-11-24 — COUNTER — Estructura de las funciones de evaluación

- **Tarea** — C03.
- **Decisión** — Se usa la estructura del teórico: `utilidad(s)` para estados finales (±1 000 000 por ganar o perder, 0 por empate) y, para los demás, `Eval(s) = Σ wᵢ·fᵢ(s)`, implementada en `ConnectFour/heuristicas.py`. Cada término se calcula como "jugador menos oponente", igual que `L_X − L_O` en el ta-te-ti de clase. Los términos son:
  - `lineas_posibles`: el del ejemplo de clase, ventanas de 4 celdas que cada jugador todavía puede completar;
  - `lineas_de_2` y `lineas_de_3`: ventanas con 2 o 3 fichas propias y el resto vacío;
  - `centro`: fichas en la columna central;
  - `capturas`: ternas horizontales o diagonales `[celda jugable, rival, propia]` que permiten capturar en la próxima jugada.
- **Motivo** — Mantener la notación y el modelo lineal ponderado del curso, y tener términos separables para probarlos solos y combinados, como pide la letra. `capturas` se agregó porque el simulador tiene una regla de captura que un Connect Four clásico no tiene.
- **Alternativas consideradas** — Reutilizar la heurística de Stratego: se descartó porque es el código del rival y depende de su número de jugador interno. Pesos distintos según la etapa de la partida: se pospone porque se aparta del modelo del curso; CNT-003 sugiere que podría servir.
- **Impacto o limitaciones** — `FuncionEvaluacion` acepta solo pesos reales finitos (los normaliza a `float` para que la cota no se desborde), los expone como solo lectura y rechaza los que permitan que `|Eval|` alcance la utilidad de una victoria. Así se garantiza `Eval(ganar) > Eval(empate) > Eval(perder)`, el primer criterio de diseño del teórico.
- **Evidencia** — `test_heuristicas.py` (22 pruebas). Una de ellas verifica en posiciones aleatorias que `capturas` coincide exactamente con las fichas que convierte el simulador. CNT-003 mide costo y correlación de cada término: `lineas_de_3` (r = 0,21) y `centro` (r = 0,22) son los más informativos y `lineas_posibles` tiene r = 0,11.

### 2026-12-02 — COUNTER — Implementación de la búsqueda adversarial

- **Tarea** — C04, C05, C06 y C07.
- **Decisión** — `ConnectFour/busqueda.py` implementa MiniMax, Alpha-Beta (Russell y Norvig, cap. 5) y ExpectiMax con profundidad acotada sobre el `Board` del simulador: los sucesores se generan con `clone()` y `add_tile()`, así la búsqueda aplica exactamente las reglas del juego, incluida la captura. `AgenteBusqueda` deduce su número de jugador por la paridad de celdas ocupadas (las capturas no cambian esa cantidad). Las columnas se exploran en orden centro (3, 2, 4, 1, 5, 0, 6). ExpectiMax recibe `π_oponente` como parámetro (uniforme por defecto).
- **Motivo** — Reutilizar el simulador evita reimplementar la regla de captura con riesgo de diferencias. Deducir el jugador del tablero evita el problema de número de jugador que tiene Stratego (CNT-002). El orden centro reduce a la mitad los nodos de Alpha-Beta (CNT-004).
- **Alternativas consideradas** — Recibir el jugador en el constructor, como Stratego: se descartó por ese mismo riesgo. Ordenar las jugadas con la evaluación: se deja como posible mejora, porque CNT-004 muestra margen (factor efectivo 3,7 contra el ideal de 2,65).
- **Evidencia** — `test_busqueda.py`: victoria inmediata (también por captura), bloqueo, columna llena, última jugada, límite de profundidad, cálculo de ExpectiMax y equivalencia de Alpha-Beta con MiniMax. CNT-004: misma jugada y valor en 1 200 comparaciones; a profundidad 5, Alpha-Beta con orden centro visita el 7 % de los nodos de MiniMax.

### 2026-12-02 — COUNTER — Utilidad ajustada por la distancia al final

- **Tarea** — C09.
- **Decisión** — Los agentes de búsqueda usan `preferir_rapidez=True`: un estado final a `k` jugadas de la raíz vale `±(1 000 000 + 43 − k)`, de modo que se prefiere ganar antes y perder después.
- **Motivo** — En CNT-005 todas las derrotas venían de "rendirse": ante una derrota forzada dentro del horizonte, todas las jugadas valían −1 000 000 y se elegía la primera del orden, aunque Stratego no juega perfecto.
- **Alternativas consideradas** — Mantener la utilidad del teórico sin ajuste (±1 000 000); se conserva como opción (`preferir_rapidez=False`) para reproducir CNT-005.
- **Impacto o limitaciones** — Se mantiene `Eval(ganar) > Eval(no final) > Eval(perder)`, porque el valor ajustado nunca baja de la utilidad de una victoria. Alpha-Beta sigue coincidiendo con MiniMax.
- **Evidencia** — CNT-006 repite CNT-005 cambiando solo este ajuste: de 288 a 294 victorias de 294, y entre 1,6 y 3 jugadas menos por partida. Prueba `test_busqueda.PreferirRapidez`.

### 2026-12-02 — COUNTER — Protocolo de partidas y banco para comparar heurísticas

- **Tarea** — C08 y C09.
- **Decisión** — Cada variante juega como jugador 1 contra `load_enemy_agent()` en las 49 aperturas de `arena.aperturas(2)` (la primera jugada propia y la primera de Stratego quedan forzadas). Para comparar evaluaciones se baja **nuestra** profundidad (1 a 3) en lugar de cambiar de rival.
- **Motivo** — Como los dos agentes son deterministas, sin aperturas forzadas habría una sola partida por configuración. A profundidad 4 casi todas las heurísticas ganan las 49 partidas (efecto techo en CNT-005 y CNT-006), así que el Stratego oficial no distingue entre ellas. El equipo eligió bajar nuestra profundidad para no apartarse del rival entregado.
- **Alternativas consideradas** — Un torneo entre nuestras propias variantes, o usar `Stratego(1, 4)`, que juega mejor (CNT-002), como sparring. El equipo no las eligió (2026-12-02).
- **Impacto o limitaciones** — Con 49 partidas por variante, las diferencias de 1–2 victorias no son significativas (intervalos de Wilson solapados). Las conclusiones sobre heurísticas valen para este rival.
- **Evidencia** — CNT-005 a CNT-008 en `experimentos/counter/registro.md`.

### 2026-12-02 — COUNTER — Peso del término de capturas

- **Tarea** — C09.
- **Decisión** — Las evaluaciones candidatas dan a `capturas` un peso igual o mayor que a `lineas_de_3`: W4 = 5·`lineas_de_3` + 5·`capturas`, y W2 = 1·`lineas_posibles` + 5·`lineas_de_3` + 2·`centro` + 10·`capturas`.
- **Motivo** — Contra Stratego, a poca profundidad el 81 % de las derrotas (147 de 182) las **causa** una captura del rival: sin la conversión de esa última jugada no habría ganador (CNT-007, métrica corregida tras la revisión del PR #20; el 84 % que se informó antes contaba las derrotas cuya última jugada incluyó alguna captura, aunque no fuera la causa). Subir el peso de `capturas` de 2 a 10 lleva las victorias a d = 1 de 29 a 48 de 49 (CNT-008).
- **Alternativas consideradas** — Seguir la correlación de CNT-003, que ubicaba a `capturas` entre los términos menos informativos. Se descartó porque esa correlación se midió en partidas aleatorias y no anticipó lo que pasa contra un rival real.
- **Evidencia** — CNT-007 y CNT-008, con su `analisis_capturas.json` (`experimentos_busqueda.py capturas`).

### 2026-12-02 — COUNTER — Modelo del oponente en ExpectiMax y configuración propuesta

- **Tarea** — C06, C11 y C12.
- **Decisión** — ExpectiMax se compara con dos modelos de `π_oponente`: uniforme (el del teórico por defecto) y ε-greedy a un paso (`modelo_epsilon_greedy`). Se **propone** como agente final Alpha-Beta a profundidad 4 (la de Stratego) con W4 = 5·`lineas_de_3` + 5·`capturas`, orden centro y `preferir_rapidez=True`. La elección final queda a confirmar por el equipo.
- **Motivo** — ExpectiMax uniforme pierde porque promedia una refutación del rival con varias respuestas malas (CNT-009, 11 de 11 derrotas analizadas a d = 3–4). Con ε = 0,5 mejora de 139 a 146 victorias de 147, pero el extremo ε = 0 vuelve a empeorar (CNT-010). En CNT-011, con 343 aperturas, los tres finalistas empatan dentro del error. En las 247 aperturas sin derrota forzada detectada a 8 jugadas, Alpha-Beta gana las 247. Contra este Stratego igual tiene derrotas evitables: pierde 3 (W4) o 2 (W2) aperturas que otra variante ganó, todas entre las que tienen derrota forzada frente a un rival perfecto. Alpha-Beta no necesita suponer cómo juega el rival y es el más barato. Entre W4 y W2 se prefiere W4 por usar solo dos términos.
- **Alternativas consideradas** — ExpectiMax con ε = 0,5: igual de efectivo en CNT-011, pero depende de un modelo del rival calibrado contra este Stratego, y a igual profundidad cuesta unas 15 veces más tiempo (CNT-010). Alpha-Beta con más profundidad: todavía no se midió contra Stratego. Como hay derrotas evitables contra este rival en aperturas difíciles, es una mejora candidata; CNT-004 muestra que d = 6–7 cabe en un tiempo por jugada similar al de Stratego.
- **Impacto o limitaciones** — Las conclusiones valen contra el Stratego oficial. Las diferencias entre finalistas no son significativas. Las duraciones totales de CNT-008 y CNT-011 no son confiables (probable suspensión de la máquina), aunque los tiempos por decisión sí lo son.
- **Evidencia** — CNT-009, CNT-010 y CNT-011 en `experimentos/counter/registro.md`, con `analisis_capturas.json` y `analisis_aperturas.json`.

### 2026-12-05 — COUNTER — Selección de términos con un diseño factorial

- **Tarea** — C09 y C12.
- **Decisión** — Elegir los términos de la evaluación con un barrido completo: los 31 subconjuntos no vacíos de los cinco términos, con pesos normalizados por la cota de cada término (`w_i = 1000 / cota(f_i)`), y no solo con combinaciones elegidas a mano. Se mantiene W4 = 5·`lineas_de_3` + 5·`capturas`.
- **Motivo** — A profundidad 1, donde la evaluación decide casi todo, solo `lineas_de_3` (+6,6 puntos) y `capturas` (+5,6) tienen efecto principal positivo. `centro` (−18,4) y `lineas_posibles` (−8,2) restan, y agregar términos empeora la tasa media (0,53 con un término y 0,37 con cinco). La mejor combinación de las 31 es `lineas_de_3`+`capturas` (CNT-012). A d = 4 con 343 aperturas, esa combinación normalizada pierde exactamente las mismas 29 aperturas que W4. Las variantes con `lineas_de_2` ganan `0 3 0`, que W4 pierde, pero a cambio pierden una (`lineas_de_2`+`capturas`) o cuatro (`lineas_de_2`+`lineas_de_3`+`capturas`) aperturas sin derrota forzada detectada que W4 gana, y no superan su tasa total (CNT-013).
- **Alternativas consideradas** — `lineas_de_2`+`capturas` y `lineas_de_2`+`lineas_de_3`+`capturas`, las mejores a d = 2–3 en CNT-012. Se descartaron por CNT-013. Normalizar los pesos (2:1 en lugar de 1:1) no cambia ningún desenlace a d = 4 (sí 113 secuencias de jugadas y el costo, de 363 a 399 nodos por decisión), así que se conservan los pesos enteros de W4.
- **Impacto o limitaciones** — El efecto principal es una diferencia descriptiva entre grupos: sin el conjunto vacío el diseño no está balanceado y un término sin efecto no da 0, sino un desplazamiento que depende de las tasas observadas. El contraste emparejado de los 15 pares no vacíos, calculado en la revisión, mantiene el signo a d = 1 (+5,58 puntos para `lineas_de_3` y +4,08 para `capturas`). Con 49 partidas por variante, a d = 2–3 los efectos (±3,5 puntos) no se distinguen del ruido. Las conclusiones valen contra el Stratego oficial.
- **Evidencia** — CNT-012 y CNT-013 en `experimentos/counter/registro.md`.

### 2026-12-05 — COUNTER — Configuración final del agente

- **Tarea** — C12.
- **Decisión** — El agente de entrega es Alpha-Beta a profundidad 4 con W4 = 5·`lineas_de_3` + 5·`capturas`, orden de columnas desde el centro y `preferir_rapidez=True`. Se crea con `crear_agente_final()` en `ConnectFour/agente_final.py`, que también permite jugar una partida contra Stratego. El equipo confirmó esta configuración el 2026-12-05 y decidió no medir profundidades 5–6.
- **Motivo** — En CNT-011 y CNT-013 empata con los mejores finalistas: 314 de 343 victorias y ninguna derrota en las 247 aperturas sin derrota forzada detectada. El barrido de CNT-012 y CNT-013 confirma los dos términos. No necesita un modelo del rival, a diferencia de ExpectiMax (CNT-009 y CNT-010). La poda conserva la decisión de Minimax con alrededor del 7 % de los nodos (CNT-004), y cuesta unos 0,01–0,02 s por decisión.
- **Alternativas consideradas** — ExpectiMax a d = 3 con ε = 0,5 (equivalente en resultados, pero más caro y dependiente de un modelo calibrado contra este rival), W2 (equivalente, pero con cuatro términos) y Alpha-Beta con más profundidad (descartada por el equipo por tiempo).
- **Impacto o limitaciones** — Quedan 3 derrotas evitables contra Stratego (`0 3 0`, `3 2 5`, `5 2 3`), todas en aperturas con derrota forzada frente a un rival perfecto. No se midió si más profundidad las recupera. Las conclusiones valen contra el Stratego oficial.
- **Evidencia** — CNT-004 y CNT-009 a CNT-013 en `experimentos/counter/registro.md`. Pruebas en `test_busqueda.AgenteFinal`.
