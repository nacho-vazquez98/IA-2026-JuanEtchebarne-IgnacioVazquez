# A11 — Experimentación con Dyna-Q

## ACR-023 a ACR-028 — Piloto de planificación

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
| [ACR-023](../ACR-023/) | Angular | 0 | −628,75 | −374,25 | 100 % | 8.020 | 0 | 0,774 |
| [ACR-024](../ACR-024/) | Angular | 5 | −683,00 | −543,75 | 50 % | 8.323 | 41.615 | 1,168 |
| [ACR-025](../ACR-025/) | Angular | 15 | −461,00 | −588,25 | 50 % | 8.372 | 125.580 | 1,787 |
| [ACR-026](../ACR-026/) | Directa uniforme | 0 | −536,00 | −334,75 | 100 % | 8.014 | 0 | 0,815 |
| [ACR-027](../ACR-027/) | Directa uniforme | 5 | −494,00 | −700,00 | 0 % | 7.680 | 38.400 | 1,104 |
| [ACR-028](../ACR-028/) | Directa uniforme | 15 | −700,00 | −276,00 | 100 % | 7.972 | 119.580 | 1,676 |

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
queda registrada en el [resumen del piloto](resumen_piloto.json).

**Decisión** — Empezar el estudio con la grilla angular y tres réplicas
emparejadas para estimar la dispersión del efecto de la planificación.
La grilla directa uniforme queda disponible para comprobar si los
resultados se mantienen con otra representación.

### Reproducción del piloto

Con Dyna-Q de A10 disponible, desde `Acrobot/`, usar una carpeta nueva.
El script conserva el procedimiento del piloto y crea subcarpetas por
grilla, cantidad de pasos simulados y punto de control. Los datos
archivados en ACR-023–028 registran el commit original y la huella de cada
modelo.

```sh
poetry run python -B ../experimentos/acrobot/A11/reproducir_piloto.py ../.CODEX/piloto-a11-repeticion
```

## Diseño de la primera ronda exploratoria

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

### Ejecución de la primera ronda

Desde `Acrobot/`, la opción `--plan` muestra la matriz y el presupuesto
sin entrenar. El comando con `--salida` requiere que se haya integrado el
PR #13. Cada réplica conserva el entrenamiento, la validación y la huella
del modelo. El `resumen.json` de la ronda se escribe cuando finalizan las
nueve réplicas.

```sh
poetry run python -B experimentos_dyna_q.py --plan
poetry run python -B experimentos_dyna_q.py --salida ../experimentos/acrobot/A11/ronda-1
```

## ACR-041 a ACR-049 — Primera ronda exploratoria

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
| 0 | [041](../ACR-041/), [044](../ACR-044/), [047](../ACR-047/) | −368,81 ± 91,35 | 88,67 % | 0,00 | 129,29 |
| 5 | [042](../ACR-042/), [045](../ACR-045/), [048](../ACR-048/) | −479,12 ± 190,09 | 66,33 % | −110,31 | 166,20 |
| 15 | [043](../ACR-043/), [046](../ACR-046/), [049](../ACR-049/) | −423,01 ± 94,74 | 87,00 % | −54,20 | 216,74 |
| Aleatoria | [003](../ACR-003/) | −697,14 | 5,00 % | — | — |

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

**Evidencia** — [Métricas por réplica](ronda-1/replicas.csv),
[matriz](ronda-1/plan.json) y [resumen emparejado](ronda-1/resumen.json).
Además de verificar semillas, episodios, conteos y huellas, se cotejaron
los tres controles n = 0 con las referencias ACR-029, ACR-033 y ACR-037
de A07. Las tablas Q y las filas de entrenamiento y validación
coincidieron exactamente para las tres semillas.

## ACR-056 a ACR-067 — Segunda ronda con dos grillas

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
| Angular | 0 | [041](../ACR-041/), [044](../ACR-044/), [047](../ACR-047/) | −368,81 ± 91,35 | 88,67 % | 0,00 | 129,29 |
| Angular | 1 | [056](../ACR-056/), [057](../ACR-057/), [058](../ACR-058/) | −405,96 ± 99,27 | 93,00 % | −37,15 | 100,38 |
| Angular | 15 | [043](../ACR-043/), [046](../ACR-046/), [049](../ACR-049/) | −423,01 ± 94,74 | 87,00 % | −54,20 | 216,74 |
| Directa uniforme | 0 | [059](../ACR-059/), [062](../ACR-062/), [065](../ACR-065/) | −475,55 ± 196,61 | 63,67 % | 0,00 | 82,99 |
| Directa uniforme | 1 | [060](../ACR-060/), [063](../ACR-063/), [066](../ACR-066/) | −445,57 ± 165,29 | 73,00 % | +29,98 | 116,29 |
| Directa uniforme | 15 | [061](../ACR-061/), [064](../ACR-064/), [067](../ACR-067/) | −597,80 ± 92,98 | 45,67 % | −122,25 | 224,65 |
| [Aleatoria](../ACR-003/) | — | Mismas 100 semillas | −697,14 | 5,00 % | — | — |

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
[Comparación por réplica](ronda-2/comparacion.png)

**Evidencia** — [Plan](ronda-2/plan.json),
[réplicas](ronda-2/replicas.csv) y [agregados](ronda-2/resumen.json).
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

### Hipótesis sobre el modelo y alcance de los tiempos

La grilla agrupa estados continuos distintos bajo un mismo estado
discreto. Para el mismo estado y acción discretos pueden observarse
transiciones diferentes. El modelo de última transición podría
repetir un resultado que represente mal ese conjunto y amplificar
el efecto con más pasos de planificación. Es una explicación
plausible de los resultados de A11, todavía sin comprobar. Una
comparación futura podría muestrear entre las transiciones observadas
para cada par (S, A). [Sutton y Barto, §8.3](../../../Acrobot/diseno_dyna_q.md)

La comparación entre rondas usa como medida principal los conteos
de actualizaciones reales y simuladas. Los tiempos angulares de
A11 son descriptivos porque las corridas tuvieron cargas distintas.
Para atribuir diferencias de reloj harían falta mediciones
secuenciales bajo las mismas condiciones.
