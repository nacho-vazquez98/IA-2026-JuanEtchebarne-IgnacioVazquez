# A07 — Búsqueda de hiperparámetros de Q-Learning

## ACR-014 a ACR-022 — Piloto factorial en la grilla angular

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
  alto indica un mejor resultado. La [política aleatoria](../ACR-003/)
  obtuvo −693,94 en esas mismas 16 semillas.

| Corrida | α | γ | ε final | Retorno greedy medio | Éxito greedy | Entrenamiento (s) | Validación (s) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [ACR-014](../ACR-014/) · Referencia A06 | 0,50 | 0,990 | 0,05 | −432,56 | 87,50 % | 4,25 | 0,65 |
| [ACR-015](../ACR-015/) | 0,25 | 0,970 | 0,02 | −448,06 | 81,25 % | 3,59 | 0,76 |
| [ACR-016](../ACR-016/) | 0,25 | 0,970 | 0,20 | −442,94 | 87,50 % | 3,63 | 0,75 |
| [ACR-017](../ACR-017/) | 0,25 | 0,995 | 0,02 | −641,75 | 37,50 % | 3,53 | 1,01 |
| [ACR-018](../ACR-018/) | 0,25 | 0,995 | 0,20 | −329,88 | 93,75 % | 3,41 | 0,54 |
| [ACR-019](../ACR-019/) | 0,75 | 0,970 | 0,02 | −488,94 | 62,50 % | 3,55 | 0,80 |
| [ACR-020](../ACR-020/) | 0,75 | 0,970 | 0,20 | −343,75 | 100,00 % | 3,80 | 0,53 |
| [ACR-021](../ACR-021/) | 0,75 | 0,995 | 0,02 | −700,00 | 0,00 % | 3,62 | 1,08 |
| [ACR-022](../ACR-022/) | 0,75 | 0,995 | 0,20 | −549,19 | 62,50 % | 3,68 | 0,89 |

El piloto duró 51,78 segundos de reloj. Se comprobaron las huellas
de los nueve modelos evaluados y se recalculó el retorno desde los CSV.
El [resumen](resumen_piloto.json) y la [tabla de comparación](comparacion_piloto.csv)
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

## Ronda exploratoria con tres semillas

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

## ACR-029 a ACR-040 — Resultados de la ronda exploratoria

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
| Referencia A06 | [029](../ACR-029/), [033](../ACR-033/), [037](../ACR-037/) | −368,81 ± 91,35 | 88,67 % | 0,00 |
| ACR-018 | [030](../ACR-030/), [034](../ACR-034/), [038](../ACR-038/) | −277,12 ± 50,02 | 99,00 % | +91,69 |
| ACR-020 | [031](../ACR-031/), [035](../ACR-035/), [039](../ACR-039/) | −482,78 ± 59,67 | 86,67 % | −113,97 |
| Intermedia | [032](../ACR-032/), [036](../ACR-036/), [040](../ACR-040/) | −534,72 ± 161,65 | 58,33 % | −165,91 |
| Aleatoria ACR-003 (mismas 100 semillas) | [003](../ACR-003/) | −697,14 | 5,00 % | — |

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

**Evidencia** — [Métricas por réplica](ronda-1/replicas.csv) y
[resumen emparejado](ronda-1/resumen.json). Se verificaron los CSV y las
12 huellas SHA-256. El agregado calculado a partir de la salida de la
ronda y el obtenido de los datos archivados son idénticos.

Desde `Acrobot/`, con una ruta de salida nueva en `.CODEX`:

```sh
poetry run python -B ../experimentos/acrobot/A07/analizar_ronda.py \
    --archivado ../experimentos/acrobot ../.CODEX/a07-ronda-1-recalculo
```

## ACR-050 a ACR-055 — Confirmación formal en dos grillas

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
| Angular | Referencia | [002](../ACR-002/), [004](../ACR-004/), [005](../ACR-005/) | −327,40 ± 96,61 | 97,67 % |
| Angular | Candidata | [050](../ACR-050/), [051](../ACR-051/), [052](../ACR-052/) | −370,68 ± 282,35 | 66,93 % |
| Directa uniforme | Referencia | [006](../ACR-006/), [007](../ACR-007/), [008](../ACR-008/) | −337,91 ± 127,25 | 95,60 % |
| Directa uniforme | Candidata | [053](../ACR-053/), [054](../ACR-054/), [055](../ACR-055/) | −424,92 ± 181,15 | 81,77 % |
| [Aleatoria](../ACR-003/) | — | Mismas 1.000 semillas | −691,55 | 6,30 % |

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

**Evidencia** — [Métricas por réplica](confirmacion/replicas.csv),
[resumen](confirmacion/resumen.json) y [gráfico](confirmacion/comparacion.png).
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

### Alcance del criterio de selección

La candidata angular superó al control en dos pares. Si se ordenaran
las configuraciones angulares por la mediana de sus tres retornos, la
candidata quedaría por delante (−219,77 frente a −286,19). Se mantuvo
la media como criterio de selección para que también pese el costo
de una réplica de bajo rendimiento, como ACR-052.

En el piloto, ε final = 0,20 superó a 0,02 en los cuatro pares a α
y γ fijos. La confirmación formal cambió α, γ y ε final a la vez.
El efecto aislado de ε final frente al valor de referencia (0,05)
en el horizonte de 10.000 episodios queda abierto.
