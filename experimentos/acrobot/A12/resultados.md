# A12 — Resultados de la comparación final

Se compararon tres controles de Q-Learning de A06 y tres réplicas
Dyna-Q con un paso de planificación. El control de cero pasos de
cada par fue el Q-Learning archivado de A06, que usa las mismas
decisiones y actualizaciones que Dyna-Q sin planificación. Cada par
compartió grilla angular,
α = 0,5, γ = 0,99, ε lineal de 1 a 0,05, 10.000 episodios y semillas
de entrenamiento. Los seis NPZ se fijaron con la validación antes de
evaluar las siete políticas en las semillas 200.000–200.999.
[Protocolo y comandos](protocolo_comparacion.md) · [Modelos y huellas](modelos_finales.json)

## Rendimiento final

| Semilla de entrenamiento | Q-Learning, retorno / éxito | Dyna-Q, retorno / éxito | Diferencia de retorno Dyna-Q − Q-Learning |
| ---: | ---: | ---: | ---: |
| 10.000 | −439,091 / 96,0 % | −296,051 / 99,4 % | +143,040 |
| 20.000 | −285,778 / 100,0 % | −364,151 / 95,3 % | −78,373 |
| 30.000 | −264,538 / 98,6 % | −447,776 / 96,5 % | −183,238 |
| **Media** | **−329,802 / 98,20 %** | **−369,326 / 97,07 %** | **−39,524** |

La política aleatoria obtuvo −691,145 y 7,3 % de éxito. El retorno medio
descontado fue −93,925 para Q-Learning, −95,572 para Dyna-Q y −99,884
para la aleatoria. La desviación muestral del retorno entre réplicas fue
95,241 para Q-Learning y 75,995 para Dyna-Q. La desviación de las
diferencias emparejadas fue 166,572 puntos. Dyna-Q mejoró en un par y
empeoró en dos. Los 1.000 episodios por modelo miden la política ya
entrenada. La variación del entrenamiento se observa en tres pares.
[Detalle de métricas](comparacion_final.json) · [CSV por política](evaluacion_final/)

![Retorno y éxito de las políticas en el conjunto final, por par de semillas](evaluacion.png)

## Aprendizaje y costo

Ambos métodos mejoraron durante el entrenamiento. La tabla promedia
entre réplicas la ventana de 100 episodios completada más cerca de cada
corte, sin superar el número de pasos del corte. Los retornos de las curvas
incluyen exploración. El estudio dispone de políticas greedy comparables
al cierre del entrenamiento.

| Interacciones reales acumuladas | Q-Learning, retorno móvil medio | Dyna-Q, retorno móvil medio |
| ---: | ---: | ---: |
| 1.000.000 | −673,86 | −684,19 |
| 3.000.000 | −544,60 | −589,37 |
| 5.000.000 | −359,95 | −396,98 |

![Media móvil de retorno por episodios e interacciones reales](aprendizaje.png)

En los tres entrenamientos, Q-Learning hizo 16.019.106 actualizaciones
reales. Dyna-Q hizo 16.637.847 reales y 16.637.847 simuladas, alrededor
de 2,08 veces las actualizaciones totales de Q-Learning. Las tablas Q
ocupan 221.184 bytes por modelo. Los segundos de entrenamiento por
réplica fueron 503,33–944,22 para Q-Learning y 445,08–450,44 para
Dyna-Q. Se midieron con distinta concurrencia en Cloud. La comparación
de costo se apoya en los conteos de pasos y actualizaciones. El costo
observado de cada ejecución y los tamaños de los NPZ quedan registrados.
[Costos por réplica](costos.csv) · [Condiciones de las corridas de A06](../registro.md#acr-004-a-acr-008--comparación-de-grillas-iteración-1)

## Selección

Se conserva [ACR-004](../ACR-004/entrenamiento/modelo.npz) como modelo de
entrega de Q-Learning. Su retorno final fue −285,778 y completó 1.000 de
1.000 episodios. [ACR-069](../ACR-069/entrenamiento/modelo.npz) se
conserva como representante de Dyna-Q por su retorno mediano en validación
(−361,969). Los otros NPZ permiten repetir la comparación entre réplicas.
Con tres pares y esa dispersión, la comparación no muestra un beneficio
consistente de añadir un paso de planificación. Se mantiene Q-Learning
por su menor número de actualizaciones y porque prescinde del modelo
de transiciones. La comparación se limita a esta grilla y este presupuesto.
