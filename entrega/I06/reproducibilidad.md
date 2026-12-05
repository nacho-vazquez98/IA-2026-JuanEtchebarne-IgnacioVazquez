# I06 — Comprobación en una copia limpia

La comprobación preliminar se hizo en Codex Cloud sobre el commit
`a2c24f0` de `main`. Se partió de una copia de trabajo Git nueva sin
entornos virtuales. Se usaron Linux, Python 3.12.14 y Poetry 2.1.1. Cada
subproyecto creó su propia `.venv` e instaló desde su `poetry.lock`.

| Proyecto | Verificación | Resultado |
| --- | --- | --- |
| ACROBAT | Instalación, pruebas y carga del modelo en otro proceso | 30 pruebas correctas. ACR-004 reprodujo 20 episodios de validación |
| COUNTER | Instalación y pruebas de la versión integrada | 33 pruebas correctas |

## Instalación y pruebas

Ejecutar desde la raíz de una copia limpia del commit que se quiera
verificar. Estos comandos requieren un ejecutable compatible de Python
y Poetry disponibles en la ruta del sistema.

```sh
python_proyecto="$(command -v python3.12)"
for proyecto in Acrobot ConnectFour; do
    (
        cd "$proyecto" &&
        poetry env use "$python_proyecto" &&
        poetry check --lock &&
        poetry sync --no-interaction &&
        poetry run python -B -m unittest -q
    ) || exit
done
```

Desde `Acrobot/`, cargar el [NPZ de ACR-004](../../experimentos/acrobot/ACR-004/entrenamiento/modelo.npz)
en un proceso nuevo. Usar una ruta de salida nueva para la comprobación.

```sh
poetry run python -B experimentos_qlearning.py evaluar \
    --modelo ../experimentos/acrobot/ACR-004/entrenamiento/modelo.npz \
    --conjunto validacion --episodios 20 --salida ../.CODEX/i06-acr-004
```

La comprobación reprodujo exactamente las primeras 20 filas del
[registro de validación](../../experimentos/acrobot/ACR-004/validacion/episodios.csv).
La huella SHA-256 del archivo coincidió antes y después de la carga.
[Metadatos de la comprobación](aceptacion-acrobot.json)

La coincidencia exacta de estas 20 filas corresponde al entorno Linux
comprobado. Juan observó diferencias de trayectoria en Windows con la
misma huella del NPZ y métricas agregadas similares. Para aceptar el
modelo en otro entorno se usa el [procedimiento de 1.000 episodios de A08](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/pull/19),
que verifica huella, retorno medio y tasa de éxito con tolerancias explícitas.

Para cerrar I06, repetir la instalación y los comandos de evaluación
sobre la revisión final de la entrega, después de I05. Comprobar el
contenido del ZIP extraído, los modelos seleccionados y los agentes
definitivos de COUNTER.
