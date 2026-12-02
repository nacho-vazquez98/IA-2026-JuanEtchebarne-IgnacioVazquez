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
