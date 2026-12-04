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

El NPZ estaba archivado desde A06. Se cargó desde un proceso nuevo y
reprodujo exactamente los primeros 20 episodios greedy de validación
(100.000–100.019, con la semilla de política 300.000), con retorno
medio −292,30 y éxito en los 20 episodios. Se recalcularon los
agregados de las 1.000 filas archivadas y se verificó la misma
huella SHA-256 antes y después de evaluar. Las semillas finales
200.000–200.999 quedan reservadas para A12.
[Verificación y huella](verificacion-modelo.json)

Desde `Acrobot/`, con el entorno Poetry sincronizado y una ruta de
salida nueva:

```sh
poetry run python -B experimentos_qlearning.py evaluar \
    --modelo ../experimentos/acrobot/ACR-004/entrenamiento/modelo.npz \
    --conjunto validacion --episodios 20 --salida ../.CODEX/a08-acr-004
```

Los [episodios archivados](../ACR-004/validacion/episodios.csv), el
[resumen](../ACR-004/validacion/resumen.json) y el
[gráfico de utilidad](../ACR-004/validacion/utilidad.png) permiten
cotejar la evaluación del modelo sin volver a entrenarlo.
