# Anexo experimental · ACROBAT y COUNTER

Este anexo reúne los registros de las corridas, incluidas las variantes descartadas, y sus enlaces a las configuraciones, registros por episodio o partida y resultados. En COUNTER, las secciones de corrección posteriores actualizan la interpretación de los análisis de capturas y aperturas.

## ACROBAT · Base, grillas y comparación final

El [protocolo de Acrobot](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/protocolo.md) define las métricas, semillas y
presupuestos por fase. Los resultados crudos están en las carpetas de cada ID.

### ACR-001 — Verificación de entrenamiento, persistencia y evaluación

- **Fecha y autor** — 2026-11-26, Codex en Codex Cloud.
- **Tarea** — A05. Verificar que un modelo entrenado se cargue en otro proceso
  y que el evaluador calcule todas las métricas a partir de las mismas
  trayectorias, tanto con el modelo como con una política aleatoria.
- **Configuración** — Código `275dd12`, grilla angular, α = 0,5 y γ = 0,99
  para Q-Learning. Entrenamiento de 20 episodios con ε lineal de 1 a 0,05,
  semillas de entorno 10.000 a 10.019 y semilla del agente 310.001. Cada
  política se evaluó en las mismas 10 semillas de entorno (100.000 a 100.009)
  y con semilla de política 300.000. El descuento para evaluación fue 0,99
  y el límite, 700 pasos.
- **Evidencia** — [Entrenamiento](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-001/entrenamiento/resumen.json),
  [evaluación greedy](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-001/validacion/resumen.json) y
  [evaluación aleatoria](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-001/aleatorio/resumen.json). El entrenamiento
  duró 1,29 s y produjo una tabla con 2.868 celdas distintas de cero.

| Política de evaluación | Retorno medio | Retorno descontado medio | Éxitos | Pasos medios entre éxitos | Máximo Q inicial medio | Tiempo |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Greedy | −489,2 | −98,52 | 8/10 | 437,5 | −6,16 | 0,51 s |
| Aleatoria | −700,0 | −99,91 | 0/10 | — | — | 0,41 s |

- **Conclusión** — El ciclo completo funcionó y los datos quedaron
  registrados por episodio. La muestra es una prueba de desarrollo.
  La evaluación formal y la referencia aleatoria de P06 usan 1.000 episodios.

### ACR-002 — Primera corrida formal de Q-Learning

- **Fecha y autor** — 2026-11-26, Codex en Codex Cloud.
- **Tarea** — A05. Obtener una primera medición de rendimiento y costo
  del ciclo formal con la grilla angular.
- **Configuración** — Código `82ebb03`, α = 0,5, γ = 0,99, ε lineal de 1 a
  0,05, Acrobot-v1 con 700 pasos como máximo. Entrenamiento de 10.000
  episodios con semillas de entorno 10.000 a 19.999 y semilla de agente
  310.001. Validación greedy en un proceso nuevo con semillas de entorno
  100.000 a 100.999, semilla de política 300.000 y γ de evaluación = 0,99.
- **Entrenamiento** — 503,33 s, retorno promedio −534,94 y 6.138 éxitos de
  10.000. La tabla ocupa 221.184 bytes y terminó con 8.865 valores distintos
  de cero. Los primeros 1.000 episodios tuvieron retorno medio −687,98 y
  85 éxitos. Los últimos 1.000 tuvieron retorno medio −348,76 y 955 éxitos,
  con un ε más bajo.
- **Validación greedy** — 42,39 s, retorno promedio −437,778 (desviación
  estándar por episodio de 117,77), retorno descontado promedio −97,95,
  941 éxitos de 1.000 y 422,34 pasos en promedio entre éxitos. El máximo Q
  inicial medio fue −55,36, 42,59 puntos por encima del retorno descontado
  observado con el mismo γ.
- **Evidencia y verificación** — [Configuración de entrenamiento](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-002/entrenamiento/config.json),
  [modelo](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-002/entrenamiento/modelo.npz),
  [resumen de validación](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-002/validacion/resumen.json) y
  [gráfico de utilidad](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-002/validacion/utilidad.png). Se recalcularon
  las métricas a partir de los registros por episodio, se verificó el hash
  del modelo cargado y se comprobaron los valores Q iniciales de las
  1.000 semillas de validación.
- **Conclusión** — El ciclo formal completo tomó aproximadamente 9 min 6 s
  de simulación y actualización. La grilla angular tiene una réplica formal.
  Para comparar grillas en A06, falta usar las dos variantes y las réplicas
  previstas en el protocolo.

### ACR-003 — Referencia aleatoria en validación

- **Fecha y autor** — 2026-11-26, Codex en Codex Cloud.
- **Tarea** — P06. Medir una política uniforme sobre las acciones
  disponibles con el mismo conjunto de validación de ACR-002.
- **Configuración** — Código `82ebb03`, Acrobot-v1 y 700 pasos máximos
  por episodio. 1.000 episodios con semillas de entorno 100.000 a 100.999
  y semilla de política 300.000. γ de evaluación = 0,99.
- **Resultado** — 42,22 s, retorno promedio −691,552 (desviación estándar
  por episodio de 42,18), retorno descontado promedio −99,87, 63 éxitos
  de 1.000 y 566,90 pasos en promedio entre éxitos. Se verificaron las
  métricas desde el CSV y la coincidencia de semillas con ACR-002.
- **Evidencia** — [Configuración](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-003/validacion/config.json),
  [resumen](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-003/validacion/resumen.json) y [gráfico](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-003/validacion/utilidad.png).
- **Comparación** — ACR-002 obtuvo 253,77 puntos más de retorno sin
  descuento y 87,8 puntos porcentuales más de éxito en las mismas semillas.
  La diferencia en retorno descontado fue de 1,92 puntos. Queda reservada
  la evaluación final para después de seleccionar las configuraciones.

### ACR-004 a ACR-008 — Comparación de grillas, iteración 1

- **Fecha y autor** — 2026-11-27, Codex en Codex Cloud.
- **Tarea e hipótesis** — A06, primera iteración. La grilla angular propuesta
  en A02 elimina combinaciones de seno y coseno incompatibles con el círculo
  unitario y refina los bordes de velocidad cerca de cero. Se esperaba que
  esa resolución mejorara el aprendizaje y, posiblemente, el retorno greedy
  al mantener fijo el tamaño nominal de la tabla.
- **Configuración** — Código `2d2aa4f` para las cinco corridas nuevas y
  `82ebb03` para ACR-002. Los archivos del agente, las grillas y el lock
  coinciden en ambos commits. Se mantuvieron α = 0,5, γ = 0,99, ε lineal de
  1 a 0,05 y 700 pasos máximos por episodio. Cada réplica entrenó 10.000
  episodios y se validó con ε = 0 en las mismas 1.000 semillas que ACR-003.
  Las semillas de agente correspondientes a las de entorno 10.000, 20.000
  y 30.000 fueron 310.001, 310.002 y 310.003.

| Corrida | Grilla | Semilla | Éxito en entrenamiento | Éxitos en los últimos 1.000 | Retorno greedy | Éxito greedy | Pasos de entrenamiento |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [ACR-002](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-002) | Angular | 10.000 | 61,38 % | 955 | −437,78 | 94,1 % | 5.355.582 |
| [ACR-004](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-004) | Angular | 20.000 | 61,55 % | 972 | −286,19 | 100,0 % | 5.322.403 |
| [ACR-005](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-005) | Angular | 30.000 | 61,02 % | 953 | −258,23 | 98,9 % | 5.341.121 |
| [ACR-006](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-006) | Directa | 10.000 | 27,94 % | 659 | −268,20 | 98,7 % | 6.386.171 |
| [ACR-007](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-007) | Directa | 20.000 | 27,49 % | 660 | −484,78 | 88,1 % | 6.397.993 |
| [ACR-008](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-008) | Directa | 30.000 | 28,40 % | 674 | −260,75 | 100,0 % | 6.369.273 |

Las métricas agregadas dan el mismo peso a cada réplica. Los pasos por episodio
exitoso se calculan primero dentro de cada réplica y luego se promedian.
El retorno sin descuento incluye la desviación estándar muestral entre réplicas.

| Política | Retorno sin descuento | Retorno descontado | Éxito greedy | Pasos por episodio exitoso | Máximo Q inicial | Millones de pasos de entrenamiento |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Angular | −327,40 ± 96,61 | −93,78 | 97,7 % | 321,28 | −57,17 | 5,34 |
| Directa | −337,91 ± 127,25 | −93,37 | 95,6 % | 327,32 | −76,34 | 6,38 |
| Aleatoria (ACR-003) | −691,55 | −99,87 | 6,3 % | 566,90 | — | — |

- **Entrenamiento** — Con el mismo ε decreciente, la angular obtuvo 61,32 %
  de éxito en promedio y 960 éxitos en los últimos 1.000 episodios por réplica.
  La directa obtuvo 27,94 % y 664,33 éxitos, respectivamente. La angular
  tuvo 16,4 % menos interacciones en los 10.000 episodios porque alcanzó
  el objetivo antes del límite con mayor frecuencia. El panel de entrenamiento
  del gráfico muestra tasas desde cero.
- **Validación emparejada** — Las diferencias de retorno angular menos
  directa fueron −169,58, +198,58 y +2,52 para las semillas 10.000, 20.000 y
  30.000. La media de 10,51 puntos queda muy por debajo de la desviación
  muestral de 184,21 y del error estándar de 106,35 (tres pares). Con
  descuento, la directa queda 0,41 por encima y el error estándar es 3,79.
  La muestra es insuficiente para distinguir las políticas greedy.
- **Uso efectivo de la tabla** — Ambas grillas reservan 9.216 estados y
  27.648 celdas Q. La tabla densa ocupa 221.184 bytes (216 KiB). Al final
  quedaron, en promedio, 8.789 celdas Q con valor distinto de cero en la
  angular y 2.386 en la directa (3,68 veces más en la angular). Los modelos
  comprimidos promediaron 68,8 kB y 20,1 kB, respectivamente. Las celdas
  con valor distinto de cero son un indicador indirecto del uso de la tabla.
  Las combinaciones trigonométricas imposibles y los intervalos de velocidad
  más anchos de la grilla directa son explicaciones plausibles. Para la
  segunda se necesitarían observaciones por estado para medir la ocupación.
- **Costo y tiempos** — Las cinco corridas nuevas tomaron 26 min 29 s de
  reloj con hasta cuatro procesos concurrentes. ACR-002 corrió sola. En las
  cinco corridas nuevas se midió cada fase con `time -p` de Bash. Los
  [tiempos por fase](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/A06/tiempos_proceso.csv) incluyen el proceso completo
  y registran `real`, `user` y `sys`. El campo `segundos` de los resúmenes
  se mide dentro del programa y empieza con el bucle de episodios.
- **Siguiente iteración de A06** — Mantener la representación directa y
  sus 6 intervalos por velocidad, con bordes en las fracciones
  `[-1, -0.5, -0.125, 0, 0.125, 0.5, 1]` de cada velocidad máxima.
  La hipótesis es que estos bordes aumentarán el uso de la tabla cerca de
  cero y mejorarán la tasa de éxito de entrenamiento frente a la directa
  uniforme. Compararlas con la misma representación, tamaño, parámetros y
  semillas separa el efecto de los bordes de velocidad. La validación
  greedy permitirá comprobar si ese efecto se traslada a la política. Ambas
  grillas iniciales se conservan como referencia y el conjunto final queda
  reservado para después de la selección.
- **Evidencia** — [Comparación visual](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/A06/comparacion.png),
  [tabla por réplica](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/A06/replicas.csv) y [agregados](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/A06/resumen.json).
  Desde `Acrobot/`, el resumen se puede reconstruir con
  `poetry run python comparar_grillas.py --salida /ruta/a/una/carpeta-nueva`.

En Codex Cloud se midió con Bash y el intérprete de la `.venv` de Poetry.
Para reproducir ACR-004 y sus dos mediciones de proceso:

```sh
salida="$(mktemp -d)"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MPLBACKEND=Agg
(time -p .venv/bin/python -B experimentos_qlearning.py entrenar --grilla angular --episodios 10000 --semilla 20000 --semilla-agente 310002 --alpha 0.5 --gamma 0.99 --epsilon-inicial 1 --epsilon-final 0.05 --salida "$salida/entrenamiento") 2> "$salida/entrenamiento.tiempo"
(time -p .venv/bin/python -B experimentos_qlearning.py evaluar --conjunto validacion --episodios 1000 --modelo "$salida/entrenamiento/modelo.npz" --salida "$salida/validacion") 2> "$salida/validacion.tiempo"
```

### ACR-009 y ACR-010 — Piloto de la segunda iteración de grillas

- **Fecha y autor** — 2026-11-27, Codex en Codex Cloud.
- **Tarea** — A06, iteración 2. Comprobar el ciclo de entrenamiento y evaluación
  de `directa_no_uniforme` y examinar si vale la pena ejecutar el protocolo formal.
- **Hipótesis** — Bordes de velocidad más finos cerca de cero pueden aumentar
  el uso efectivo de la tabla y mejorar el aprendizaje de la grilla directa.
  La variante conserva los senos y cosenos, sus intervalos y seis intervalos
  para cada velocidad. Los bordes de velocidad son las fracciones
  `[-1, -0.5, -0.125, 0, 0.125, 0.5, 1]` de su máximo declarado.
  La tabla tiene 27.648 celdas y ocupa 216 KiB en las dos variantes.
- **Configuración** — Commit `cdab502` para las dos corridas. 100 episodios
  de entrenamiento, semillas de entorno 10.000–10.099 y semilla del agente
  310.001, α = 0,5, γ = 0,99 y ε lineal de 1 a 0,05. Validación greedy en
  otro proceso con las mismas 30 semillas de entorno (100.000–100.029) y
  semilla de la política 300.000. Se usaron 700 pasos máximos por episodio.
  La referencia aleatoria es el subconjunto de ACR-003 con las mismas
  30 semillas de validación.

| Variante | Éxitos en entrenamiento | Celdas Q distintas de cero | Retorno greedy medio | Éxitos greedy | Pasos por episodio exitoso |
| --- | ---: | ---: | ---: | ---: | ---: |
| [ACR-009, directa uniforme](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-009) | 30/100 | 1.505 | −698,90 | 1/30 | 668,00 |
| [ACR-010, directa no uniforme](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-010) | 42/100 | 3.758 | −432,20 | 25/30 | 379,64 |
| [ACR-003, referencia aleatoria](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-003) | — | — | −696,77 | 1/30 | 604,00 |

- **Tiempo** — La directa uniforme tardó 6,61 s en entrenar y 2,12 s en
  validar. La no uniforme tardó 5,81 s y 1,24 s, respectivamente.
- **Verificación** — Se reconstruyeron las métricas de ambos CSV y se
  comprobaron las semillas, la forma de las tablas Q y las huellas de los
  dos modelos. Las configuraciones de entrenamiento difieren solo en la
  grilla. Pasaron 21 pruebas, incluidas dos nuevas para forma, representación
  trigonométrica, repetibilidad, fronteras y saturación.
- **Conclusión** — La variante funcionó y produjo más celdas Q con valor
  distinto de cero y un mejor retorno en este piloto. La única semilla de
  entrenamiento y el horizonte reducido limitan la comparación. La prueba
  formal necesita tres réplicas de 10.000 episodios, emparejadas con
  ACR-006–ACR-008, y 1.000 episodios de validación por réplica. Con ese
  resultado se decidirá qué discretizaciones pasar a A07.

Para reproducir el piloto desde `Acrobot/`, con una carpeta de salida nueva
por variante:

```sh
salida="$(mktemp -d)"
for grilla in directa directa_no_uniforme; do
    poetry run python -B experimentos_qlearning.py entrenar --grilla "$grilla" --episodios 100 --semilla 10000 --semilla-agente 310001 --alpha 0.5 --gamma 0.99 --epsilon-inicial 1 --epsilon-final 0.05 --salida "$salida/$grilla/entrenamiento"
    poetry run python -B experimentos_qlearning.py evaluar --conjunto validacion --episodios 30 --modelo "$salida/$grilla/entrenamiento/modelo.npz" --salida "$salida/$grilla/validacion"
done
```

### ACR-011 a ACR-013 — Segunda iteración formal de grillas

- **Fecha y autor** — 2026-11-27, Codex en Codex Cloud.
- **Tarea e hipótesis** — A06, iteración 2. Los bordes más finos cerca de
  velocidad cero pueden aumentar el uso de la tabla de la grilla directa y
  mejorar el aprendizaje. El piloto ACR-009/010 justificó probar ese
  efecto con el protocolo formal y las mismas semillas que la directa
  uniforme de ACR-006–ACR-008.
- **Configuración** — Las tres corridas de `directa_no_uniforme` usaron el
  commit `f7c37f4`. Se conservaron α = 0,5, γ de entrenamiento = 0,99,
  ε lineal de 1 a 0,05, el máximo de 700 pasos y 10.000 episodios de
  entrenamiento por réplica. Las semillas de agente 310.001, 310.002 y
  310.003 se emparejaron con semillas de entorno iniciales 10.000, 20.000 y
  30.000. Cada política se validó en un proceso nuevo con ε = 0, semillas
  100.000–100.999 y la misma referencia aleatoria ACR-003.
- **Resultados por réplica** — Cada corrida ocupa 216 KiB de tabla Q densa.

| Corrida | Semilla de entrenamiento | Éxito en entrenamiento | Celdas Q distintas de cero | Retorno greedy | Éxito greedy | Entrenamiento (s) | Validación (s) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [ACR-011](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-011) | 10.000 | 47,60 % | 5.364 | −293,81 | 97,1 % | 854,68 | 34,20 |
| [ACR-012](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-012) | 20.000 | 46,76 % | 5.334 | −700,00 | 0,0 % | 846,63 | 76,37 |
| [ACR-013](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-013) | 30.000 | 47,10 % | 5.384 | −370,25 | 91,1 % | 593,76 | 39,14 |

| Política | Retorno greedy sin descuento | Retorno greedy descontado | Éxito greedy | Pasos por episodio exitoso | Máximo Q inicial | Éxito en entrenamiento |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Angular | −327,40 ± 96,61 | −93,78 | 97,7 % | 321,28 | −57,17 | 61,32 % |
| Directa uniforme | −337,91 ± 127,25 | −93,37 | 95,6 % | 327,32 | −76,34 | 27,94 % |
| Directa no uniforme | −454,69 ± 215,86 | −95,72 | 62,7 % | 310,86 | −69,00 | 47,15 % |
| Aleatoria (ACR-003) | −691,55 | −99,87 | 6,3 % | 566,90 | — | — |

El retorno sin descuento muestra la media y la desviación muestral de las
tres réplicas de entrenamiento. La media de pasos por episodio exitoso
usa las réplicas con al menos un éxito. Para la directa no uniforme se
calcula con ACR-011 y ACR-013. El descuento de evaluación es 0,99.

- **Diferencias emparejadas** — El retorno sin descuento de la no uniforme
  quedó 25,61, 215,22 y 109,50 puntos por debajo de la uniforme en las
  semillas 10.000, 20.000 y 30.000. La diferencia media fue −116,78
  (desviación muestral de 95,02 y error estándar de 54,86). La muestra tiene
  tres réplicas de entrenamiento y la diferencia varió entre ellas.
- **Uso de la tabla y costo** — La no uniforme dejó 5.361 celdas Q
  distintas de cero en promedio, frente a 2.386 de la uniforme y 8.789
  de la angular. Alcanzó el objetivo en 19,21 puntos porcentuales más de
  episodios de entrenamiento que la uniforme y realizó 7,9 % menos pasos
  por cada 10.000 episodios (5,88 millones frente a 6,38 millones). Las tres
  corridas paralelas tardaron 15 min 25 s de reloj. Los tiempos por fase
  están en los resúmenes individuales.
- **Verificación** — Se recalcularon los agregados desde los CSV y se
  comprobaron las semillas, los parámetros de cada fase y las huellas de
  los modelos con `medir_replica` y `medir_validacion` de
  `Acrobot/comparar_grillas.py`. Para ACR-012, las 1.000 filas registran
  truncamiento al paso 700. Una comprobación con el modelo guardado
  reprodujo el resultado y el máximo Q inicial en las primeras cinco
  semillas de validación.
- **Decisión** — Pasar a A07 con angular y directa uniforme. Con los
  parámetros de esta prueba, la no uniforme mejoró el éxito durante la
  exploración y el uso de la tabla frente a la uniforme. Su retorno
  greedy fue menor en los tres pares, y una réplica falló en todas las
  semillas de validación. Se conserva el resultado como variante
  descartada para la búsqueda inicial. La evaluación final sigue reservada.
- **Evidencia** — [Gráfico por semilla](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/A06/iteracion-2/comparacion.png),
  [métricas por réplica](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/A06/iteracion-2/replicas.csv) y
  [agregados y diferencias](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/A06/iteracion-2/resumen.json).

Para reproducir ACR-011 desde `Acrobot/`, usar una carpeta de salida nueva:

```sh
salida="$(mktemp -d)"
poetry run python -B experimentos_qlearning.py entrenar --grilla directa_no_uniforme --episodios 10000 --semilla 10000 --semilla-agente 310001 --alpha 0.5 --gamma 0.99 --epsilon-inicial 1 --epsilon-final 0.05 --salida "$salida/entrenamiento"
poetry run python -B experimentos_qlearning.py evaluar --conjunto validacion --episodios 1000 --modelo "$salida/entrenamiento/modelo.npz" --salida "$salida/validacion"
```

Para reproducir ACR-012 y ACR-013, usar las respectivas parejas de semillas
20.000/310.002 y 30.000/310.003. Cada agregado es la media de las
mediciones por réplica. Para los intervalos de dispersión, se trata cada
entrenamiento como una réplica. En las diferencias, se resta la medición
uniforme de la no uniforme con la misma semilla.

### ACR-068 a ACR-070 — Comparación formal de Dyna-Q y Q-Learning

- **Fecha y autor** — 2026-12-05, Codex en Codex Cloud. Linux,
  Python 3.12.14, Gymnasium 1.1.1 y NumPy 1.26.4.
- **Hipótesis** — Un paso de planificación con la grilla angular puede
  adelantar el aprendizaje por interacción real y mejorar el rendimiento
  final frente a Q-Learning.
- **Diseño** — Réplicas emparejadas con ACR-002, ACR-004 y ACR-005, con
  grilla angular, α = 0,5, γ = 0,99, ε lineal de 1 a 0,05, 10.000
  episodios de entrenamiento y 1.000 de validación greedy. Semillas de
  entorno 10.000, 20.000 y 30.000, y del agente 310.001, 310.002 y
  310.003. El entrenamiento Dyna-Q usó `333777d`, con tres procesos
  concurrentes y un hilo numérico por proceso. La prueba previa de
  desarrollo usó cuatro episodios de entrenamiento y tres de validación,
  comprobó la huella al recargar y rechazó una validación vacía.
  [Configuraciones y presupuesto](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/A12/plan_formal.json)

| Réplica | Pasos reales | Actualizaciones simuladas | Entrenamiento | Validación | Retorno greedy de validación | Éxito |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [ACR-068](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-068) | 5.575.738 | 5.575.738 | 445,08 s | 22,26 s | −298,243 | 99,3 % |
| [ACR-069](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-069) | 5.532.818 | 5.532.818 | 449,08 s | 27,18 s | −361,969 | 95,7 % |
| [ACR-070](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-070) | 5.529.291 | 5.529.291 | 450,44 s | 34,28 s | −454,901 | 95,8 % |

- **Verificación** — El comando que esperó los procesos devolvió código 1.
No se identificó la causa de ese código. Cada proceso informó cierre y entregó sus 10.000 episodios, 1.000
  validaciones y el commit previsto. Se volvieron a leer los registros,
  se recalcularon las métricas de validación y se verificaron las huellas.
- **Evaluación final** — Se fijaron los seis NPZ en `6d9b880` y se
  evaluaron en procesos nuevos. Cada política recorrió las semillas
  200.000–200.999 con semilla de política 300.000. El promedio de las
  réplicas fue −329,802 para Q-Learning y −369,326 para Dyna-Q. La brecha
  Dyna-Q menos Q-Learning fue +143,040, −78,373 y −183,238 por par.
  La política aleatoria obtuvo −691,145. Se verificaron las semillas,
  la huella de cada modelo y las métricas de los 7.000 episodios.
  [Selección previa](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/A12/modelos_finales.json) · [Resultados finales](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/A12/resultados.md)
- **Decisión** — Conservar ACR-004 como agente de entrega y ACR-069
  como representante de Dyna-Q según la mediana de validación. Se
  mantienen las seis réplicas para reproducir la comparación.
  [Comandos](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/A12/protocolo_comparacion.md) · [Curvas](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/A12/aprendizaje.png) · [Costos](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/A12/costos.csv)

## ACROBAT · Exploración de hiperparámetros

### ACR-014 a ACR-022 — Piloto factorial en la grilla angular

- **Fecha y autor** — 28/11/2026, Codex en Codex Cloud.
- **Hipótesis** — La tasa de aprendizaje α, el horizonte fijado por γ y
  la exploración al final del entrenamiento pueden cambiar el retorno
  greedy aun con la misma grilla. Un diseño factorial permite comparar
  cada nivel de ε final con los mismos α y γ.
- **Código y entorno** — Commit `bbdb86ebf39a7baf54539f4f8d0a82bfc022e008`,
  Gymnasium 1.1.1, NumPy 1.26.4 y dependencias de `Acrobot/poetry.lock`.
  Las funciones de Acrobot que se usaron y su archivo de bloqueo coinciden
  con el `main` de partida de esta rama (`6350654`).
- **Entrenamiento** — Acrobot-v1 sin renderizado, grilla angular, tope de
  700 interacciones por episodio y 60 episodios por configuración.
  Semillas de entorno 10.000–10.059 y semilla de agente 310.001. El
  episodio de índice `i` desde cero usa
  `ε(i) = 1 + (ε_final − 1) × i / (N − 1)`, con `N = 60`.
- **Validación** — Evaluación greedy en un proceso nuevo, con
  semillas de entorno 100.000–100.015 y semilla 300.000 para el desempate.
  La métrica principal es el retorno medio sin descuento y un valor más
  alto indica un mejor resultado. La [política aleatoria](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-003)
  obtuvo −693,94 en esas mismas 16 semillas.

| Corrida | α | γ | ε final | Retorno greedy medio | Éxito greedy | Entrenamiento (s) | Validación (s) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [ACR-014](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-014) · Referencia A06 | 0,50 | 0,990 | 0,05 | −432,56 | 87,50 % | 4,25 | 0,65 |
| [ACR-015](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-015) | 0,25 | 0,970 | 0,02 | −448,06 | 81,25 % | 3,59 | 0,76 |
| [ACR-016](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-016) | 0,25 | 0,970 | 0,20 | −442,94 | 87,50 % | 3,63 | 0,75 |
| [ACR-017](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-017) | 0,25 | 0,995 | 0,02 | −641,75 | 37,50 % | 3,53 | 1,01 |
| [ACR-018](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-018) | 0,25 | 0,995 | 0,20 | −329,88 | 93,75 % | 3,41 | 0,54 |
| [ACR-019](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-019) | 0,75 | 0,970 | 0,02 | −488,94 | 62,50 % | 3,55 | 0,80 |
| [ACR-020](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-020) | 0,75 | 0,970 | 0,20 | −343,75 | 100,00 % | 3,80 | 0,53 |
| [ACR-021](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-021) | 0,75 | 0,995 | 0,02 | −700,00 | 0,00 % | 3,62 | 1,08 |
| [ACR-022](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-022) | 0,75 | 0,995 | 0,20 | −549,19 | 62,50 % | 3,68 | 0,89 |

El piloto duró 51,78 segundos de reloj. Se comprobaron las huellas
de los nueve modelos evaluados y se recalculó el retorno desde los CSV.
El [resumen](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/A07/resumen_piloto.json) y la [tabla de comparación](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/A07/comparacion_piloto.csv)
conservan los tiempos, el retorno descontado y las diferencias frente a
las referencias. Las etiquetas `referencia` y `factorial-01` a `factorial-08`
corresponden, en ese orden, a `ACR-014` a `ACR-022`.

- **Resultado** — ACR-018 y ACR-020 superaron a la referencia de Q-Learning
  por 102,69 y 88,81 puntos respectivamente. ε final de 0,20 dio mayor
  retorno que 0,02 en los cuatro pares con los mismos α y γ. ACR-021
  truncó los 16 episodios con un retorno 6,06 puntos menor que el de la
  referencia aleatoria.
- **Decisión** — Replicar ACR-018 y ACR-020 y ensayar una combinación
  intermedia de α y γ con ε final de 0,20. El horizonte abreviado y la
  única semilla de entrenamiento mantienen abierta la selección de
  hiperparámetros.

### Ronda exploratoria con tres semillas

Se ejecutó después de integrar el
[PR #12 de A06](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/pull/12).
Las cuatro configuraciones se prueban en la grilla angular con las mismas
semillas en cada fase.

| Configuración | α | γ | ε final |
| --- | ---: | ---: | ---: |
| Referencia A06 | 0,50 | 0,990 | 0,05 |
| ACR-018 | 0,25 | 0,995 | 0,20 |
| ACR-020 | 0,75 | 0,970 | 0,20 |
| Intermedia | 0,50 | 0,985 | 0,20 |

- **Entrenamiento** — 500 episodios con ε inicial de 1 y descenso lineal
  hasta el ε final de cada combinación. En cada réplica se empareja la
  semilla inicial de entorno con la del agente. Los tres pares son
  10.000/310.001, 20.000/310.002 y 30.000/310.003.
- **Validación** — 100 episodios greedy por réplica en las semillas
  100.000–100.099, con la semilla de desempate del protocolo y ACR-003
  en el mismo subconjunto. Se registra el retorno medio sin descuento,
  la diferencia frente a la referencia en cada réplica, la desviación
  estándar muestral entre réplicas y la tasa de éxito.
- **Presupuesto** — 12 corridas, con un máximo de 4.200.000 interacciones
  de entrenamiento y 840.000 de validación. El tiempo secuencial
  estimado es de 8–15 minutos.
- **Confirmación formal** — Los candidatos de la ronda exploratoria se
  vuelven a contrastar en las grillas angular y directa uniforme con
  10.000 episodios de entrenamiento y 1.000 de validación. Se reutilizan
  los resultados de A06 para controles idénticos. Las semillas finales
  se mantienen reservadas para después de la selección.

Desde `Acrobot/` con el entorno Poetry del proyecto, el lanzador muestra
los comandos exactos de cada fase sin iniciar entrenamiento.

```sh
poetry run python -B ../experimentos/acrobot/A07/ejecutar.py piloto --plan
poetry run python -B ../experimentos/acrobot/A07/ejecutar.py ronda-1 --plan
```

Para ejecutar una fase se indica `--salida` con una carpeta nueva. La
`ronda-1` se ejecuta una vez integrada A06 en `main` y actualizada la rama.

```sh
poetry run python -B ../experimentos/acrobot/A07/ejecutar.py piloto --salida ../.CODEX/a07-piloto-reproducido
poetry run python -B ../experimentos/acrobot/A07/ejecutar.py ronda-1 --salida ../.CODEX/a07-ronda-1
```

### ACR-029 a ACR-040 — Resultados de la ronda exploratoria

- **Fecha y procedencia** — 2026-12-02 (UTC), Codex en Cloud, código
  `245c67b`. Las 12 corridas entrenaron 500 episodios y evaluaron 100
  en las semillas de validación del diseño anterior.
- **Hipótesis** — Replicar la ventaja de ACR-018 y ACR-020 sobre la
  referencia y determinar si una combinación intermedia conserva el
  beneficio. Cada variante compartió semilla de entorno y agente con
  el control de hiperparámetros de A06.
- **Costo medido** — En conjunto se registraron 3.471.521 interacciones
  de entrenamiento y 500.024 de validación. La suma de los tiempos
  internos de las fases fue 396,55 s de entrenamiento y 53,61 s de
  validación. A07 y A11 se ejecutaron en paralelo en Cloud.

| Configuración | IDs en orden de semilla | Retorno greedy medio ± desviación muestral | Éxito greedy | Diferencia media vs. control |
| --- | --- | ---: | ---: | ---: |
| Referencia A06 | [029](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-029), [033](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-033), [037](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-037) | −368,81 ± 91,35 | 88,67 % | 0,00 |
| ACR-018 | [030](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-030), [034](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-034), [038](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-038) | −277,12 ± 50,02 | 99,00 % | +91,69 |
| ACR-020 | [031](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-031), [035](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-035), [039](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-039) | −482,78 ± 59,67 | 86,67 % | −113,97 |
| Intermedia | [032](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-032), [036](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-036), [040](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-040) | −534,72 ± 161,65 | 58,33 % | −165,91 |
| Aleatoria ACR-003 (mismas 100 semillas) | [003](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-003) | −697,14 | 5,00 % | — |

Las diferencias de ACR-018 respecto al control fueron +85,51, +141,92 y
+47,64 puntos (desviación muestral de 47,44). Los dos casos de mejor
retorno en el piloto se separaron al aumentar el horizonte y las
réplicas. ACR-020 empeoró la media, y la variante intermedia truncó
los 100 episodios de validación de la semilla de entrenamiento 20.000.
El descenso de ε se completó en 500 episodios, por lo que la diferencia
puede cambiar al distribuirlo sobre 10.000.

**Decisión** — Confirmar ACR-018 (α = 0,25, γ = 0,995, ε final = 0,20)
en las grillas angular y directa uniforme, con tres réplicas de 10.000
episodios y validación de 1.000 por grilla. Reutilizar ACR-002 y
ACR-004–008 como controles en las mismas semillas y comparar contra la
referencia aleatoria. La confirmación agrega seis entrenamientos y no
usa el conjunto final de evaluación. ACR-020 y la intermedia quedan
registradas como variantes descartadas en esta etapa.

**Evidencia** — [Métricas por réplica](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/A07/ronda-1/replicas.csv) y
[resumen emparejado](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/A07/ronda-1/resumen.json). Se verificaron los CSV y las
12 huellas SHA-256. El agregado calculado a partir de la salida de la
ronda y el obtenido de los datos archivados son idénticos.

Desde `Acrobot/`, con una ruta de salida nueva en `.CODEX`:

```sh
poetry run python -B ../experimentos/acrobot/A07/analizar_ronda.py \
    --archivado ../experimentos/acrobot ../.CODEX/a07-ronda-1-recalculo
```

### ACR-050 a ACR-055 — Confirmación formal en dos grillas

- **Fecha y procedencia** — 2026-12-04 (UTC), Codex Cloud, código
  `11b727c` para las seis corridas nuevas. Los controles son ACR-002,
  ACR-004–008 y la política aleatoria ACR-003, ya archivados en A06.
- **Hipótesis** — La ventaja observada con α = 0,25, γ = 0,995 y
  ε final = 0,20 podría sostenerse al distribuir el decaimiento en
  10.000 episodios e interactuar con la grilla. Se comparó con
  α = 0,5, γ = 0,99 y ε final = 0,05 en las dos grillas.
- **Configuración** — Ambas configuraciones partieron de ε = 1 y
  lo redujeron linealmente una vez por episodio. Para el episodio i
  desde cero se usó ε = 1 + (ε final − 1) × i / (10.000 − 1).
  Se reutilizaron los pares 10.000/310.001, 20.000/310.002 y
  30.000/310.003 por grilla. Cada modelo se validó en las mismas
  1.000 semillas 100.000–100.999, con ε = 0 y desempate con semilla
  300.000. El límite del entorno fue 700 pasos.
- **Costo de las seis corridas nuevas** — 33.043.352 pasos de
  entrenamiento. La suma de los tiempos internos fue 2.840,56 s de
  entrenamiento y 274,61 s de validación. El lote duró 28 min 42 s
  con dos procesos de A07, uno por grilla. Durante parte del lote
  también se ejecutó A11.

| Grilla | Parámetros | IDs por semilla | Retorno sin descuento ± desviación entre réplicas | Éxito greedy |
| --- | --- | --- | ---: | ---: |
| Angular | Referencia | [002](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-002), [004](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-004), [005](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-005) | −327,40 ± 96,61 | 97,67 % |
| Angular | Candidata | [050](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-050), [051](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-051), [052](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-052) | −370,68 ± 282,35 | 66,93 % |
| Directa uniforme | Referencia | [006](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-006), [007](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-007), [008](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-008) | −337,91 ± 127,25 | 95,60 % |
| Directa uniforme | Candidata | [053](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-053), [054](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-054), [055](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-055) | −424,92 ± 181,15 | 81,77 % |
| [Aleatoria](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-003) | — | Mismas 1.000 semillas | −691,55 | 6,30 % |

En la angular, las diferencias de la candidata frente al control
fueron +218,00, +90,34 y −438,19 puntos (media −43,28). En la
directa fueron −332,32, +49,20 y +22,07 (media −87,01). La candidata
angular de la semilla 30.000 solo alcanzó el objetivo en 12 de los
1.000 episodios. La mejora observada con 500 episodios dejó de
sostenerse en promedio al confirmar con 10.000.

**Selección para A08** — Ranking por retorno medio sin descuento,
con tasa de éxito y menor dispersión como desempates. La grilla
angular con los parámetros de referencia quedó primera. Se
identificó ACR-004 como modelo representativo por tener el retorno
mediano de sus tres réplicas de validación. Las semillas finales
se mantienen reservadas para A12.

**Evidencia** — [Métricas por réplica](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/A07/confirmacion/replicas.csv),
[resumen](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/A07/confirmacion/resumen.json) y [gráfico](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/A07/confirmacion/comparacion.png).
Se comprobaron las semillas, el calendario de ε y las huellas de
los modelos. El recálculo desde los archivos archivados reprodujo
el CSV, el resumen y el gráfico. Pasaron las 30 pruebas de Acrobot.

Ejemplo de reproducción de ACR-050 desde `Acrobot/`. Para las otras
cinco corridas se cambia la grilla o el par de semillas de la tabla.

```sh
salida="../.CODEX/a07-formal-050"
poetry run python -B experimentos_qlearning.py entrenar --grilla angular \
    --episodios 10000 --alpha 0.25 --gamma 0.995 --epsilon-inicial 1 \
    --epsilon-final 0.20 --semilla 10000 --semilla-agente 310001 \
    --salida "$salida/entrenamiento"
poetry run python -B experimentos_qlearning.py evaluar --conjunto validacion \
    --episodios 1000 --modelo "$salida/entrenamiento/modelo.npz" \
    --salida "$salida/validacion"
poetry run python -B ../experimentos/acrobot/A07/comparar_confirmacion.py \
    --archivado ../experimentos/acrobot ../.CODEX/a07-confirmacion-recalculo
```

#### Alcance del criterio de selección

La candidata angular superó al control en dos pares. Si se ordenaran
las configuraciones angulares por la mediana de sus tres retornos, la
candidata quedaría por delante (−219,77 frente a −286,19). Se mantuvo
la media como criterio de selección para que también pese el costo
de una réplica de bajo rendimiento, como ACR-052.

En el piloto, ε final = 0,20 superó a 0,02 en los cuatro pares a α
y γ fijos. La confirmación formal cambió α, γ y ε final a la vez.
El efecto aislado de ε final frente al valor de referencia (0,05)
en el horizonte de 10.000 episodios queda abierto.

## ACROBAT · Exploración de Dyna-Q

### ACR-023 a ACR-028 — Piloto de planificación

**Fecha y autor** — 27/11/2026, Codex en Codex Cloud. Dyna-Q y las
funciones compartidas de Acrobot se ejecutaron desde
`bbdb86ebf39a7baf54539f4f8d0a82bfc022e008`.

**Hipótesis** — Reutilizar transiciones puede acelerar el aprendizaje por
interacción real y aumentar el costo por paso. El piloto prueba que sea
posible medir ambos efectos con puntos de control y estimar el costo de la
primera ronda.

**Configuración** — Acrobot-v1 sin renderizado y con un máximo de 700 pasos
por episodio. Grillas angular y directa uniforme, con 0, 5 y 15
actualizaciones simuladas por paso real. Cada caso usó α = 0,5, γ = 0,99,
ε lineal de 1 a 0,05 en 12 episodios, semillas de entrenamiento de entorno
10.000 a 10.011 y semilla de agente 310.001. Tras los episodios 6 y 12
se evaluó la tabla Q guardada en un entorno independiente, con ε = 0,
semilla de desempate 300.000 y las cuatro semillas de validación
100.000–100.003.

| Corrida | Grilla | Pasos simulados por paso real | Retorno greedy, episodio 6 | Retorno greedy, episodio 12 | Éxito greedy, episodio 12 | Pasos reales acumulados | Actualizaciones simuladas acumuladas | Tiempo de entrenamiento (s) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [ACR-023](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-023) | Angular | 0 | −628,75 | −374,25 | 100 % | 8.020 | 0 | 0,774 |
| [ACR-024](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-024) | Angular | 5 | −683,00 | −543,75 | 50 % | 8.323 | 41.615 | 1,168 |
| [ACR-025](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-025) | Angular | 15 | −461,00 | −588,25 | 50 % | 8.372 | 125.580 | 1,787 |
| [ACR-026](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-026) | Directa uniforme | 0 | −536,00 | −334,75 | 100 % | 8.014 | 0 | 0,815 |
| [ACR-027](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-027) | Directa uniforme | 5 | −494,00 | −700,00 | 0 % | 7.680 | 38.400 | 1,104 |
| [ACR-028](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-028) | Directa uniforme | 15 | −700,00 | −276,00 | 100 % | 7.972 | 119.580 | 1,676 |

**Resultado** — A los 12 episodios, el costo de entrenamiento por paso
real fue de 1,41–1,45 veces el del control con cinco actualizaciones
simuladas, y de 2,07–2,21 veces con quince. El retorno cambió entre puntos
de control y grillas. Por ejemplo, directa con quince actualizaciones
pasó de cuatro truncamientos en el primer control a cuatro éxitos en el
segundo. Una semilla de entrenamiento y cuatro episodios de validación
por punto de control son insuficientes para elegir una cantidad de pasos
de planificación.

**Verificación** — Cada punto de control conservó su NPZ y los resultados
por episodio. En la grilla angular con cinco pasos simulados, la
comparación con una corrida continua reprodujo la tabla Q, el retorno, los
pasos y las banderas de todos los episodios. La verificación adicional
queda registrada en el [resumen del piloto](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/A11/resumen_piloto.json).

**Decisión** — Empezar el estudio con la grilla angular y tres réplicas
emparejadas para estimar la dispersión del efecto de la planificación.
La grilla directa uniforme queda disponible para comprobar si los
resultados se mantienen con otra representación.

#### Reproducción del piloto

Con Dyna-Q de A10 disponible, desde `Acrobot/`, usar una carpeta nueva.
El script conserva el procedimiento del piloto y crea subcarpetas por
grilla, cantidad de pasos simulados y punto de control. Los datos
archivados en ACR-023–028 registran el commit original y la huella de cada
modelo.

```sh
poetry run python -B ../experimentos/acrobot/A11/reproducir_piloto.py ../.CODEX/piloto-a11-repeticion
```

### Diseño de la primera ronda exploratoria

**Hipótesis** — Con el mismo presupuesto de episodios, un número pequeño de
pasos de planificación puede mejorar el retorno greedy. Las mediciones de
interacciones reales, simulaciones y reloj mostrarán el costo de esa
mejora.

**Diseño** — Grilla angular, α = 0,5, γ = 0,99 y decaimiento lineal de
ε = 1 a ε = 0,05 por episodio. Se prueban 0, 5 y 15 pasos de planificación
con las mismas tres parejas de semillas de entorno y agente, 10.000/310.001,
20.000/310.002 y 30.000/310.003. Cada réplica entrena 500 episodios y evalúa
el modelo guardado en 100 episodios greedy, con semillas de entorno
100.000–100.099 y semilla de desempate 300.000. Las semillas de evaluación
final se mantienen reservadas.

**Presupuesto** — Nueve corridas, con hasta 3,15 millones de interacciones
de entrenamiento, 21 millones de actualizaciones simuladas y 630.000 pasos
de validación. El piloto estima alrededor de ocho minutos de entrenamiento
secuencial, antes de validar y escribir resultados. Esta ronda exploratoria
usa un horizonte de ε propio de 500 episodios. La comparación final
requiere un horizonte común para los métodos que se comparen.

**Criterio de análisis** — Medir retorno sin descuento, diferencias
emparejadas frente a cero pasos de planificación, dispersión entre
réplicas, tasa de éxito y segundos por millón de interacciones reales.
Conservar tiempos de cada fase, conteos de actualizaciones y resultados por
episodio para elegir la siguiente prueba. Los resultados de esta primera
ronda determinarán qué niveles de planificación, grillas o hiperparámetros
se probarán a continuación.

#### Ejecución de la primera ronda

Desde `Acrobot/`, la opción `--plan` muestra la matriz y el presupuesto
sin entrenar. El comando con `--salida` requiere que se haya integrado el
PR #13. Cada réplica conserva el entrenamiento, la validación y la huella
del modelo. El `resumen.json` de la ronda se escribe cuando finalizan las
nueve réplicas.

```sh
poetry run python -B experimentos_dyna_q.py --plan
poetry run python -B experimentos_dyna_q.py --salida ../experimentos/acrobot/A11/ronda-1
```

### ACR-041 a ACR-049 — Primera ronda exploratoria

- **Fecha y procedencia** — 2026-12-02 (UTC), Codex en Cloud, código
  `9f8ce61`. Las nueve corridas se ejecutaron tras integrar A10. Cada
  réplica entrenó 500 episodios y evaluó 100 en las semillas de validación.
- **Hipótesis** — Controlando la grilla y los hiperparámetros, explorar
  si 5 o 15 actualizaciones simuladas por interacción mejoran la
  política frente a cero pasos de planificación.
- **Costo medido** — En total hubo 2.635.592 pasos reales de
  entrenamiento, 18.073.160 actualizaciones simuladas y 382.007 pasos
  de validación. La suma de tiempos internos fue 452,98 s de
  entrenamiento y 43,41 s de validación. Los tiempos son de esta ronda en
  Cloud, con parte del trabajo simultáneo a A07.

| Pasos de planificación | IDs en orden de semilla | Retorno greedy medio ± desviación muestral | Éxito greedy | Diferencia media vs. n = 0 | Segundos de entrenamiento por millón de pasos reales |
| ---: | --- | ---: | ---: | ---: | ---: |
| 0 | [041](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-041), [044](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-044), [047](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-047) | −368,81 ± 91,35 | 88,67 % | 0,00 | 129,29 |
| 5 | [042](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-042), [045](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-045), [048](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-048) | −479,12 ± 190,09 | 66,33 % | −110,31 | 166,20 |
| 15 | [043](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-043), [046](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-046), [049](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-049) | −423,01 ± 94,74 | 87,00 % | −54,20 | 216,74 |
| Aleatoria | [003](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-003) | −697,14 | 5,00 % | — | — |

Con cinco pasos, las diferencias emparejadas fueron −88,16, +139,59 y
−382,37. Con quince fueron −211,94, +112,77 y −63,44. Ambas
configuraciones de planificación quedaron por debajo del control en
retorno medio y por encima en tiempo por paso real. La semilla 20.000
mostró una mejora con ambas cantidades de planificación. Con tres
entrenamientos por configuración queda variación entre réplicas.

**Decisión** — Probar un solo paso de planificación para evaluar si una
dosis menor conserva el aprendizaje con menor costo. Contrastar
n = 0, 1 y 15 en angular y directa uniforme. Con los mismos parámetros
y 500 episodios pueden reutilizarse las tres réplicas angulares de n = 0
y las tres de n = 15. La ronda requiere 12 nuevos entrenamientos
(tres angulares y nueve directos) y 100 episodios de validación por
modelo. Los 15 pasos se conservan porque fueron la mejor configuración
con planificación en esta ronda. Los 5 pasos quedan documentados como
variante descartada para este contraste. Las semillas finales continúan
reservadas.

**Evidencia** — [Métricas por réplica](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/A11/ronda-1/replicas.csv),
[matriz](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/A11/ronda-1/plan.json) y [resumen emparejado](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/A11/ronda-1/resumen.json).
Además de verificar semillas, episodios, conteos y huellas, se cotejaron
los tres controles n = 0 con las referencias ACR-029, ACR-033 y ACR-037
de A07. Las tablas Q y las filas de entrenamiento y validación
coincidieron exactamente para las tres semillas.

### ACR-056 a ACR-067 — Segunda ronda con dos grillas

- **Fecha y procedencia** — 2026-12-04 (UTC), Codex Cloud, código
  `44c144b` para las doce corridas nuevas. Se reutilizaron ACR-041,
  ACR-043, ACR-044, ACR-046, ACR-047 y ACR-049 en la grilla angular.
- **Hipótesis** — Una actualización simulada por paso real puede
  conservar parte del beneficio de reutilizar transiciones con un costo
  menor que quince. La discretización puede cambiar el efecto de
  planificar, así que se compararon angular y directa uniforme.
- **Configuración** — n = 0, 1 y 15 con α = 0,5, γ = 0,99 y
  ε lineal de 1 a 0,05. Cada configuración tiene los tres pares de
  semillas 10.000/310.001, 20.000/310.002 y 30.000/310.003. Cada
  réplica tiene 500 episodios de entrenamiento y 100 de validación
  greedy en las semillas 100.000–100.099. Se mantuvo el límite de
  700 pasos por episodio. Las semillas finales siguen reservadas.
- **Costo de las corridas nuevas** — 3.762.253 pasos reales,
  16.892.607 actualizaciones simuladas y 578.292 pasos de validación.
  La suma de tiempos por fase fue 501,34 s de entrenamiento y 55,06 s
  de validación. Durante la segunda ronda también se ejecutó A07.

| Grilla | n | IDs por semilla | Retorno medio ± desviación muestral | Éxito greedy | Diferencia media frente a cero pasos | Segundos por millón de pasos reales |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| Angular | 0 | [041](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-041), [044](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-044), [047](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-047) | −368,81 ± 91,35 | 88,67 % | 0,00 | 129,29 |
| Angular | 1 | [056](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-056), [057](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-057), [058](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-058) | −405,96 ± 99,27 | 93,00 % | −37,15 | 100,38 |
| Angular | 15 | [043](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-043), [046](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-046), [049](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-049) | −423,01 ± 94,74 | 87,00 % | −54,20 | 216,74 |
| Directa uniforme | 0 | [059](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-059), [062](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-062), [065](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-065) | −475,55 ± 196,61 | 63,67 % | 0,00 | 82,99 |
| Directa uniforme | 1 | [060](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-060), [063](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-063), [066](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-066) | −445,57 ± 165,29 | 73,00 % | +29,98 | 116,29 |
| Directa uniforme | 15 | [061](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-061), [064](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-064), [067](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-067) | −597,80 ± 92,98 | 45,67 % | −122,25 | 224,65 |
| [Aleatoria](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/tree/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/ACR-003) | — | Mismas 100 semillas | −697,14 | 5,00 % | — | — |

En la angular, el efecto de un paso frente al control fue −23,06,
+119,93 y −208,33 puntos. En la directa uniforme fue +115,76, +247,81
y −273,64. Con quince pasos en la directa, el retorno medio empeoró
122,25 puntos frente al control; la semilla 20.000 truncó 99 episodios.
El resultado de un paso depende de la grilla y la semilla. En la
directa, un paso costó 1,40 veces el tiempo por interacción real de
su control y quince costaron 2,71 veces, según los tiempos de esta
máquina. Los tiempos de los grupos angulares mezclan la primera y
la segunda ronda y reflejan distintas condiciones de carga.

**Selección para A12** — Entre las variantes con planificación, la
angular con n = 1 tuvo el mayor retorno greedy medio. Es la candidata
para confirmar en A12. En caso de igualdad se compara la tasa de
éxito y luego la menor cantidad de planificación. Su control angular
con n = 0 conservó mejor retorno medio en este horizonte. El costo y
la variación entre tres entrenamientos son parte de la comparación.
[Comparación por réplica](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/A11/ronda-2/comparacion.png)

**Evidencia** — [Plan](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/A11/ronda-2/plan.json),
[réplicas](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/A11/ronda-2/replicas.csv) y [agregados](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/experimentos/acrobot/A11/ronda-2/resumen.json).
Se validaron los modelos, huellas, semillas y conteos de actualizaciones
de las doce corridas nuevas y la procedencia de las seis reutilizadas.
El recálculo desde los archivos versionados produjo el mismo CSV,
resumen y gráfico que el recálculo desde la salida original.

Desde `Acrobot/`, con una carpeta de salida nueva para cada comando:

```sh
poetry run python -B experimentos_dyna_q.py --ronda 2 --plan
poetry run python -B experimentos_dyna_q.py --ronda 2 --salida ../.CODEX/a11-ronda-2
poetry run python -B ../experimentos/acrobot/A11/comparar_ronda_2.py --archivado \
    ../experimentos/acrobot/A11/ronda-2 ../.CODEX/a11-ronda-2-recalculo
```

#### Hipótesis sobre el modelo y alcance de los tiempos

La grilla agrupa estados continuos distintos bajo un mismo estado
discreto. Para el mismo estado y acción discretos pueden observarse
transiciones diferentes. El modelo de última transición podría
repetir un resultado que represente mal ese conjunto y amplificar
el efecto con más pasos de planificación. Es una explicación
plausible de los resultados de A11, todavía sin comprobar. Una
comparación futura podría muestrear entre las transiciones observadas
para cada par (S, A). [Sutton y Barto, §8.3](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/6a627131451283f1ddd9e5a1514665a3cf5d5537/Acrobot/diseno_dyna_q.md)

La comparación entre rondas usa como medida principal los conteos
de actualizaciones reales y simuladas. Los tiempos angulares de
A11 son descriptivos porque las corridas tuvieron cargas distintas.
Para atribuir diferencias de reloj harían falta mediciones
secuenciales bajo las mismas condiciones.

## COUNTER · Registro completo

Registro de **todas** las corridas de COUNTER, incluidas las exploratorias, fallidas o descartadas. No se borran ni reescriben entradas: si una conclusión cambia, se agrega una entrada nueva que la corrige. Las decisiones importantes se resumen además en `documentación.md`.

### Protocolo común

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

#### CNT-001 — Agente aleatorio contra Stratego oficial (baseline, P06)

- **Fecha / autor:** 2026-11-24 · Juan Etchebarne (con Claude Code)
- **Tarea:** P06
- **Pregunta:** ¿qué resultado obtiene un agente sin estrategia contra el rival oficial? Es el piso con el que se compararán todas las variantes.
- **Configuración:** `AgenteAleatorio(semilla)` como jugador 1 contra `load_enemy_agent()`. Semillas 0–99, sin apertura. Commit `5fd8882`.
  - Comando: `poetry run python experimentos_base.py CNT-001 --partidas 100`
- **Resultados:** 14 victorias, 86 derrotas, 0 empates. Tasa de victoria 0,14 (IC 95 %: 0,085–0,221). Las partidas duran 11,6 jugadas en promedio.
- **Tiempo:** 79,8 s para 100 partidas; Stratego insume casi todo.
- **Conclusión:** el agente aleatorio gana el 14 % de las partidas contra el Stratego oficial y pierde rápido. Cualquier agente propuesto debe superar claramente esa cifra.
- **Próximo paso:** usar este valor como referencia en C09–C11.

#### CNT-002 — Número de jugador de Stratego según su constructor (C01)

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

##### Actualización de CNT-002 (2026-11-24)

Juan Etchebarne confirmó que la asignación de jugador del Stratego oficial es **intencional**. Ya no queda nada pendiente sobre este punto. Las conclusiones de CNT-002 se mantienen: el rival oficial es la configuración "no coincidente" y se lo usa sin modificaciones.

##### Nota sobre el commit registrado en CNT-002 (2026-11-24)

El `config.json` de CNT-002 indica `5fd8882-sucio`. El código era el del commit `5fd8882` sin cambios. La marca se debió a que los resultados de CNT-001 todavía no estaban commiteados. Desde el commit que agrega esta nota, `registro.commit_actual()` ignora la carpeta `experimentos/` al decidir si el árbol tiene cambios.

#### CNT-003 — Costo y correlación de cada término de evaluación (C03)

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

#### CNT-004 — Efecto de la poda Alpha-Beta y del orden de columnas (C05, C10)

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

#### CNT-005 — Primera ronda contra Stratego: términos de evaluación con Alpha-Beta a profundidad 4 (C08, C09)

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

#### CNT-006 — Utilidad ajustada por la distancia a la victoria o la derrota (C09, iteración 2)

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

#### CNT-007 — Heurísticas con menor profundidad contra Stratego (C09, iteración 3)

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

#### CNT-008 — Pesos de `capturas` y `centro` (C09, iteración 4)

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

#### CNT-009 — ExpectiMax con oponente uniforme contra Alpha-Beta (C06, C11, iteración 1)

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

#### CNT-010 — ExpectiMax con `π_oponente` ε-greedy (C11, iteración 2)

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

#### CNT-011 — Confirmación de los finalistas con 343 aperturas (C11, C12)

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

#### Corrección de CNT-007, CNT-008 y CNT-011 tras la revisión del PR #20 (2026-12-04)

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

##### Nota sobre la caché de `clasificar_aperturas` (2026-12-05)

En la revisión del PR #20, Ignacio Vázquez detectó que la reutilización de la clasificación solo comparaba la profundidad y la cantidad de aperturas. Si se cambiaba una apertura por otra (por ejemplo `0 3 0` por su espejo `6 3 6`), se reutilizaba un resultado ajeno. Ahora `analisis_aperturas.json` guarda `huella_aperturas`, el SHA-256 del conjunto de aperturas de la corrida. Solo se reutiliza si coinciden la profundidad y la huella; un archivo del formato anterior, sin huella, se recalcula. Hay una prueba que cubre el mismo conjunto en otro orden (se reutiliza), una apertura sustituida y el formato anterior (en ambos casos se recalcula). Se recalculó desde cero la clasificación de CNT-011: las 96 aperturas con derrota forzada detectada y todas las métricas por variante coinciden con las publicadas.

#### CNT-012 — Diseño factorial de los términos de evaluación (C09, iteración 5)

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

#### CNT-013 — Confirmación de las mejores combinaciones a profundidad 4 (C09, C12)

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

## COUNTER · Las 31 combinaciones de CNT-012

Victorias de 49 aperturas para cada combinación y profundidad. lp significa líneas posibles, l2 líneas de dos, l3 líneas de tres, c centro y cap capturas.

| Combinación | Profundidad 1 | Profundidad 2 | Profundidad 3 |
| --- | ---: | ---: | ---: |
| c | 17 | 43 | 42 |
| cap | 35 | 43 | 46 |
| l2 | 24 | 39 | 44 |
| l3 | 32 | 46 | 46 |
| lp | 21 | 41 | 45 |
| c+cap | 20 | 45 | 44 |
| l2+c | 16 | 46 | 42 |
| l2+cap | 30 | 48 | 49 |
| l2+l3 | 28 | 45 | 43 |
| l3+c | 20 | 45 | 48 |
| l3+cap | 44 | 47 | 48 |
| lp+c | 19 | 45 | 43 |
| lp+cap | 22 | 40 | 45 |
| lp+l2 | 20 | 41 | 44 |
| lp+l3 | 26 | 42 | 45 |
| l2+c+cap | 18 | 46 | 42 |
| l2+l3+c | 18 | 45 | 45 |
| l2+l3+cap | 33 | 48 | 49 |
| l3+c+cap | 20 | 47 | 48 |
| lp+c+cap | 19 | 46 | 44 |
| lp+l2+c | 18 | 45 | 43 |
| lp+l2+cap | 20 | 41 | 44 |
| lp+l2+l3 | 25 | 43 | 44 |
| lp+l3+c | 19 | 44 | 44 |
| lp+l3+cap | 26 | 44 | 45 |
| l2+l3+c+cap | 18 | 45 | 45 |
| lp+l2+c+cap | 18 | 45 | 44 |
| lp+l2+l3+c | 18 | 45 | 44 |
| lp+l2+l3+cap | 26 | 44 | 44 |
| lp+l3+c+cap | 19 | 45 | 44 |
| lp+l2+l3+c+cap | 18 | 45 | 44 |

[Datos y costos por variante](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/blob/2258dee330f096f70c7f1aecfaf5d48dcd1fcebc/experimentos/counter/CNT-012/resumen.json)
