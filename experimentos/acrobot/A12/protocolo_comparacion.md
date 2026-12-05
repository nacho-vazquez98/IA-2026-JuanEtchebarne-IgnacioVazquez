# A12 — Comparación de Q-Learning y Dyna-Q

La comparación final requiere la configuración de Q-Learning consolidada
en A08 y la configuración de Dyna-Q seleccionada en A11. Los modelos se
fijan con los resultados de validación. El conjunto final se usa después
de archivar la selección y las huellas.

## Comparaciones

1. **Efecto de planificar.** Comparar Dyna-Q con su control de cero pasos
   simulados usando la misma grilla, α, γ, calendario de ε, presupuesto y
   pares de semillas. Con cero pasos, el diseño reproduce las decisiones
   y actualizaciones de Q-Learning. Esta comparación atribuye las
   diferencias a habilitar el modelo y las actualizaciones simuladas.
2. **Rendimiento de las políticas seleccionadas.** Comparar los modelos de
   A08 y A11 con evaluación idéntica. Si fueron entrenados con grillas,
   otros hiperparámetros o presupuestos diferentes, conservar ese contexto
   al explicar la diferencia. Reportar la referencia aleatoria en el mismo
   conjunto final para dar escala a los retornos.

En ambos casos, el protocolo base es Acrobot-v1 sin renderizado y con
límite de 700 pasos por episodio. Los controles de entrenamiento comparten
semillas de entorno y agente por réplica. El desempate greedy durante la
evaluación usa la semilla 300.000. Se informan las versiones del entorno,
el commit, la cantidad de episodios y la huella de cada modelo.
[Protocolo de Acrobot](../protocolo.md)

## Configuración de Dyna-Q para confirmar

En A11 se eligió Dyna-Q con la grilla angular, un paso de planificación,
α = 0,5, γ = 0,99 y ε lineal de 1 a 0,05. Fue la variante con
planificación de mayor retorno medio (−405,96), 37,15 puntos por debajo
del control angular en la evaluación de 100 episodios. La selección
se hizo con tres réplicas de 500 episodios. En la grilla directa,
un paso tuvo una diferencia media de signo opuesto y amplia dispersión.
[Registro de A11](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/pull/17)

Para estimar el efecto aislado con el horizonte formal, usar tres nuevas
réplicas de Dyna-Q de 10.000 episodios y 1.000 de validación con la grilla,
los hiperparámetros y los pares de semillas de ACR-002, ACR-004 y ACR-005.
Esos modelos de Q-Learning se conservan como control de n = 0 y
corresponden a la configuración seleccionada en A07 y A08. ACR-004 es
el modelo de entrega representativo y se conservan ACR-002 y ACR-005
para el análisis entre réplicas. El mismo control permite comparar las
configuraciones seleccionadas y aislar el efecto de planificar. El
plan final incluye siete evaluaciones de 1.000 episodios (tres réplicas
de cada método y la política aleatoria).
[Selección y aceptación del modelo ACR-004](../A08/seleccion.md)

Los tiempos de A06 y de las nuevas corridas se reportarán junto con sus
condiciones de concurrencia. Las curvas de retorno durante el
entrenamiento se construirán sobre los CSV disponibles para ambos
métodos. [Controles angulares de A06](../registro.md#acr-004-a-acr-008--comparación-de-grillas-iteración-1)

## Plan de ejecución verificable

La [matriz formal](plan_formal.json) identifica los tres controles y sus
huellas SHA-256, las corridas previstas ACR-068–070 y su emparejamiento.
El presupuesto máximo es de 21 millones de pasos reales de entrenamiento,
21 millones de actualizaciones simuladas, 2,1 millones de pasos de
validación y 4,9 millones de evaluación final.

Desde `Acrobot/`, este comando carga los tres NPZ de control, verifica
sus metadatos y recalcula las métricas guardadas desde los CSV. La salida
debe coincidir con el plan archivado.

```sh
poetry run python -B ../experimentos/acrobot/A12/preparar_comparacion.py | cmp - ../experimentos/acrobot/A12/plan_formal.json
```

Esta comprobación usa los datos archivados de validación y emite el
presupuesto por fase. Para volver a entrenar una réplica, desde
`Acrobot/` usar su ID con una carpeta de destino nueva. Las corridas
formales usaron las tres invocaciones en paralelo, cada una en un
proceso con un hilo numérico.

```sh
poetry run python -B ../experimentos/acrobot/A12/entrenar_replica.py ACR-068 ../.CODEX/a12-reentrenamiento
poetry run python -B ../experimentos/acrobot/A12/entrenar_replica.py ACR-069 ../.CODEX/a12-reentrenamiento
poetry run python -B ../experimentos/acrobot/A12/entrenar_replica.py ACR-070 ../.CODEX/a12-reentrenamiento
```

Cada comando conserva la configuración, la Q, los episodios y los
resúmenes. La validación se hace con la tabla recargada. Se toma como
modelo representativo de Dyna-Q la réplica de retorno mediano en las
1.000 semillas de validación, con desempate por ID. Se mantiene ACR-004
como representante de Q-Learning y se evalúan las tres réplicas de ambos
métodos en el conjunto final.

## Eficiencia de aprendizaje y costo

- Mostrar curvas de retorno de entrenamiento con la misma ventana y,
  cuando existan, las evaluaciones greedy de las copias de Q en puntos de
  control. El retorno de entrenamiento incluye exploración. Las
  evaluaciones intermedias usan validación y un entorno independiente.
- Mostrar los puntos de control por episodio y por interacciones reales
  acumuladas. Igual cantidad de episodios puede implicar distintos
  números de pasos. Si las copias de Q se guardaron a diferentes
  cantidades de pasos, mostrar las coordenadas observadas y explicitar
  cualquier diferencia de presupuesto. Usar un corte común exacto solo
  cuando haya una política guardada en ese corte.
- Usar como medida principal T actualizaciones reales y n × T simuladas.
  Separar los tiempos de entrenamiento y evaluación, junto con segundos
  por millón de pasos reales. Tratar los tiempos históricos de distinta
  carga como descriptivos. Para atribuir un efecto al reloj se requieren
  mediciones secuenciales bajo las mismas condiciones de máquina.
  Informar los tamaños de las tablas Q y de los NPZ por separado.
  [Diseño de Dyna-Q y puntos de control](../../../Acrobot/diseno_dyna_q.md#comparación-en-a11-y-a12)

El [generador de curvas](graficar_aprendizaje.py) usa una media móvil de
100 episodios. Muestra las tres réplicas de cada método por episodios
completados y por pasos reales acumulados. La tabla de costos registra
pasos reales, actualizaciones simuladas, tiempos y tamaños. Ambas salidas
se obtienen de los registros de entrenamiento. Las curvas corresponden
a retornos con exploración durante el entrenamiento.

Desde `Acrobot/`, con A11 integrado, el ensayo usa los tres pares de 500
episodios de A11. La ejecución formal omite `--ensayo` y usa los IDs de la
matriz de A12.

```sh
poetry run python -B ../experimentos/acrobot/A12/graficar_aprendizaje.py --ensayo ../.CODEX/a12-ensayo-curvas
poetry run python -B ../experimentos/acrobot/A12/graficar_aprendizaje.py ../.CODEX/a12-curvas
```

## Evaluación final y criterio de cierre

La selección previa fija los IDs, los parámetros y las huellas de
los seis NPZ. [Modelos fijados antes de la evaluación](modelos_finales.json)

Desde `Acrobot/`, se puede regenerar el manifiesto y verificar los
resultados archivados. Ambos comandos verifican los NPZ y la validación.
El segundo también recalcula las métricas finales a partir de los CSV.

```sh
poetry run python -B ../experimentos/acrobot/A12/resumir_comparacion.py --fijar | cmp - ../experimentos/acrobot/A12/modelos_finales.json
poetry run python -B ../experimentos/acrobot/A12/resumir_comparacion.py --evaluaciones ../experimentos/acrobot/A12/evaluacion_final | cmp - ../experimentos/acrobot/A12/comparacion_final.json
```

En Windows se pueden verificar los tres archivos con el siguiente
comando desde la misma carpeta. Fuerza UTF-8 en los procesos de Python
y compara el contenido de los JSON, por lo que admite finales CRLF y LF.

```text
poetry run python -X utf8 -c "import json, subprocess, sys; from pathlib import Path; p=Path('../experimentos/acrobot/A12'); casos=[('preparar_comparacion.py', [], 'plan_formal.json'), ('resumir_comparacion.py', ['--fijar'], 'modelos_finales.json'), ('resumir_comparacion.py', ['--evaluaciones', str(p/'evaluacion_final')], 'comparacion_final.json')]; iguales=all(json.loads(subprocess.check_output([sys.executable, '-X', 'utf8', '-B', str(p/script), *args], encoding='utf-8')) == json.loads((p/archivo).read_text(encoding='utf-8')) for script, args, archivo in casos); sys.exit(0 if iguales else 'Difieren los resultados archivados')"
```

Para volver a ejecutar las evaluaciones, usar los seis modelos archivados
y la política aleatoria. Cada política recorre las mismas semillas de entorno
200.000 a 200.999. El CLI guarda retornos, terminaciones y truncamientos.

```sh
for id in ACR-002 ACR-068 ACR-004 ACR-069 ACR-005 ACR-070; do
    poetry run python -B experimentos_qlearning.py evaluar --conjunto final --episodios 1000 --modelo "../experimentos/acrobot/$id/entrenamiento/modelo.npz" --salida "../.CODEX/a12-evaluacion/$id" || exit
done
poetry run python -B experimentos_qlearning.py evaluar --conjunto final --episodios 1000 --aleatorio --salida ../.CODEX/a12-evaluacion/aleatoria
```

- Métrica principal de P05: retorno medio sin descuento. Reportar por
  réplica y como media entre réplicas, con desviación muestral entre
  entrenamientos. Para cada par restar el retorno medio de Q-Learning al
  de Dyna-Q y mostrar los valores individuales y su dispersión. Las 1.000
  trayectorias de un modelo comparten la misma Q y no son 1.000 réplicas
  independientes de entrenamiento.
- Acompañar con tasa de éxito, pasos medios entre éxitos y retorno
  descontado con γ de evaluación = 0,99. Usar `max Q(s₀,a)` como
  diagnóstico y mantener la utilidad medida con recompensas.
- Conservar al menos el modelo entregable, las configuraciones, las
  métricas por episodio, el gráfico y un comando comprobado de evaluación
  desde otro proceso. La conclusión debe identificar las configuraciones
  comparadas, el costo y las limitaciones, incluso cuando no aparezca
  una mejora consistente.

[Resultados y conclusiones de A12](resultados.md)
