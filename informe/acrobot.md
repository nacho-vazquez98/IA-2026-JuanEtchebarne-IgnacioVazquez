# ACROBAT — Borrador para el informe

## Entorno y representación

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
[Validación y decisiones de discretización](../documentación.md)

## Aprendizaje y evaluación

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
[Diseño de Dyna-Q](../Acrobot/diseno_dyna_q.md)

La evaluación greedy usa la tabla Q fija y las mismas semillas iniciales
de entorno para todas las políticas. El retorno medio sin descuento es la
métrica principal. Se mide también la tasa de éxito, el retorno descontado
con γ de evaluación = 0,99 y la cantidad de pasos entre los episodios
exitosos. Cada réplica de entrenamiento es una unidad independiente para
medir dispersión. La validación permite comparar y seleccionar
configuraciones. Las semillas finales se reservan hasta cerrar la selección.
[Protocolo y semillas](../experimentos/acrobot/protocolo.md)

## Proceso experimental y resultados disponibles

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
[Registro de corridas y gráfico de A06](../experimentos/acrobot/registro.md#acr-004-a-acr-008--comparación-de-grillas-iteración-1)

En la segunda iteración se conservaron los seis intervalos por velocidad,
con bordes más finos cerca de cero. La variante no uniforme aumentó la
tasa de éxito de entrenamiento de 27,94 % a 47,10 % y redujo 7,9 % las
interacciones necesarias. En validación greedy obtuvo un retorno menor
en los tres pares de semillas, con una diferencia media de −116,78. Una
réplica truncó los 1.000 episodios de validación. Se conservaron la
angular y la directa uniforme para la búsqueda de hiperparámetros.
[Segunda iteración de A06](../experimentos/acrobot/registro.md#acr-011-a-acr-013--segunda-iteración-formal-de-grillas)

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

## Comparación final y modelo de entrega

Se compararon las tres réplicas angulares de Q-Learning de A06 con
Dyna-Q de un paso de planificación. Los controles de Q-Learning
equivalen a Dyna-Q con cero pasos de planificación. Cada par compartió
semillas, α = 0,5, γ = 0,99, ε lineal de 1 a 0,05 y 10.000 episodios
de entrenamiento. Las huellas de los seis NPZ se fijaron según la
validación antes de evaluar las siete políticas con las mismas 1.000
semillas reservadas, 200.000–200.999.
[Protocolo de A12](../experimentos/acrobot/A12/protocolo_comparacion.md)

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
reales de Q-Learning. Los tiempos de reloj son descriptivos porque
las corridas tuvieron distinta concurrencia.
[Curvas, costos y resultados por réplica](../experimentos/acrobot/A12/resultados.md)

Se conserva ACR-004 como modelo de entrega. En la evaluación final
obtuvo −285,778 y completó los 1.000 episodios. ACR-069 quedó como
representante de Dyna-Q por su retorno mediano en validación. Juan
repitió su evaluación final en Windows con Python 3.11.8 y obtuvo
−363,759 y 95,7 % de éxito, frente a −364,151 y 95,3 % en Linux.
[Revisión de A12](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/pull/16#pullrequestreview-6205783123)
[Modelo ACR-004 y aceptación](../experimentos/acrobot/A08/seleccion.md)

## Integración del informe

Incorporar el capítulo de COUNTER, la declaración de uso de IA y el
anexo de experimentos de ambos proyectos, incluidas las configuraciones
descartadas. El equipo debe cotejar los capítulos con el código y las
corridas antes de generar el PDF final.
