# A08 — Modelo de Q-Learning para la entrega

El modelo seleccionado es [ACR-004](../ACR-004/entrenamiento/modelo.npz).
Usa la grilla angular, α = 0,5, γ = 0,99 y ε lineal de 1 a 0,05 durante
10.000 episodios. El primer episodio usó la semilla de entorno 20.000
y el agente usó 310.002.

La selección se hizo por el retorno medio sin descuento de tres
réplicas en A07. Esa configuración obtuvo −327,40 de retorno medio
y 97,67 % de éxito en las 1.000 semillas de validación por réplica.
ACR-004 tiene el retorno mediano (−286,19) y alcanzó el objetivo en
los 1.000 episodios registrados. Se conservaron ACR-002 y ACR-005
para evaluar las tres réplicas en A12.
[Confirmación de A07](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/pull/15)

El NPZ se conserva desde A06. En Linux con Python 3.12.14, un proceso
nuevo reprodujo exactamente 20 episodios greedy de validación y la
comprobación completa reprodujo los 1.000. En la revisión, Juan obtuvo
la misma huella en Windows con Python 3.11.8. Allí difirieron 35
episodios, con retorno medio de −286,22 frente al −286,19 archivado
y 100 % de éxito en ambos casos. Las diferencias numéricas entre
plataformas pueden alterar trayectorias. La aceptación compara huella
y métricas agregadas con tolerancias explícitas.
[Revisión en Windows](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/pull/19)

La [verificación en Linux](verificacion-aceptacion-linux.json) y el
[procedimiento multiplataforma](aceptacion.md#comprobación-reproducible-de-carga)
usan semillas de validación. Las semillas finales 200.000–200.999
quedan reservadas para A12.

Los [episodios archivados](../ACR-004/validacion/episodios.csv), el
[resumen](../ACR-004/validacion/resumen.json) y el
[gráfico de utilidad](../ACR-004/validacion/utilidad.png) permiten
cotejar la evaluación del modelo sin volver a entrenarlo.
