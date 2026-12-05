# A08 — Selección y aceptación del modelo de Q-Learning

La configuración de entrega se eligió con los resultados formales
de A07. [Modelo seleccionado y verificación de aceptación](seleccion.md).
El procedimiento siguiente también conserva ACR-002 como ejercicio
previo de carga y ejecución.

## Selección con los resultados de A07

1. Comparar las configuraciones confirmadas en A07 bajo el mismo
   [protocolo](../protocolo.md). Usar el retorno medio sin descuento en
   validación y las diferencias emparejadas por semilla de entrenamiento.
   Considerar además la dispersión, la tasa de éxito y el tiempo de cada
   réplica. Incluir las grillas y configuraciones descartadas en el registro.
2. Fijar la configuración y el criterio para identificar el modelo de entrega
   con los datos de validación. Si se conservan las réplicas para la comparación
   de A12, identificar el NPZ de cada una y registrar las semillas correspondientes.
3. Registrar el commit, las versiones, los hiperparámetros, las semillas y la
   huella SHA-256 de cada NPZ elegido. Conservar el CSV por episodio y los
   resúmenes, tiempos y gráficos de los experimentos. Reutilizar el modelo ya
   guardado cuando su configuración y procedencia correspondan a la selección.
4. Comprobar la carga y la política greedy como en el ejemplo siguiente.
   Reservar las semillas 200.000–200.999 para la evaluación final una vez
   fijadas las configuraciones que se van a comparar en A12.

## Comprobación reproducible de carga

Desde `Acrobot/`, con el entorno Poetry instalado, usar una carpeta de
salida nueva. Los comandos funcionan con Poetry en Linux y Windows.

```sh
poetry run python -B experimentos_qlearning.py evaluar --modelo ../experimentos/acrobot/ACR-004/entrenamiento/modelo.npz --conjunto validacion --episodios 1000 --salida ../.CODEX/a08-acr-004
poetry run python -B ../experimentos/acrobot/A08/verificar_aceptacion.py ../experimentos/acrobot/ACR-004 ../.CODEX/a08-acr-004
```

La aceptación exige la misma huella SHA-256, la política greedy y las
1.000 semillas de validación archivadas. Luego compara dos métricas con
tolerancia absoluta de **5 puntos de retorno medio sin descuento** y **1
punto porcentual de éxito**. Son márgenes operativos para detectar
desviaciones del rendimiento agregado en una escala de retornos de
−700 a 0. La opción `--exacta` agrega la igualdad por episodio, útil
cuando se repite en el mismo entorno. Para otro modelo se cambia el NPZ y
el directorio de la corrida original por los que correspondan.

## Evidencia de la comprobación

En Linux con Python 3.12.14, ACR-002 reprodujo exactamente los 20 episodios de validación con
las semillas 100.000–100.019. En esa muestra obtuvo un retorno medio sin
descuento de −462,85 y alcanzó el objetivo en 19 episodios. Se comprobó que
la huella del archivo coincide con la validación archivada y con la nueva.
La prueba usa el mismo prefijo del CSV de ACR-002 y conserva el modelo en
su ubicación original. [Evidencia y procedencia](verificacion-referencia.json)
