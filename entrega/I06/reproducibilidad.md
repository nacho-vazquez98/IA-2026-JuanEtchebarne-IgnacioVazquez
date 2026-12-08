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

## Aceptación de ACR-004

Desde `Acrobot/`, con su entorno Poetry instalado, cargar el modelo en
un proceso nuevo. Elegir una carpeta de salida nueva y ejecutar los dos
comandos. La evaluación usa las 1.000 semillas archivadas de validación.
[Modelo ACR-004](../../experimentos/acrobot/ACR-004/entrenamiento/modelo.npz)

```sh
poetry run python -B experimentos_qlearning.py evaluar --modelo ../experimentos/acrobot/ACR-004/entrenamiento/modelo.npz --conjunto validacion --episodios 1000 --salida ../.CODEX/i06-acr-004
poetry run python -B ../experimentos/acrobot/A08/verificar_aceptacion.py ../experimentos/acrobot/ACR-004 ../.CODEX/i06-acr-004
```

La aceptación exige la huella SHA-256 del NPZ, la política greedy y
la coincidencia de las semillas. Las tolerancias absolutas son 5 puntos
de retorno medio sin descuento y 1 punto porcentual de tasa de éxito.
La opción `--exacta` agrega la igualdad por episodio para repeticiones
en el mismo entorno. [Procedimiento de A08](../../experimentos/acrobot/A08/aceptacion.md)

- En la instalación limpia preliminar sobre `a2c24f0` se reprodujeron
  exactamente las primeras 20 filas de validación. [Evidencia preliminar](aceptacion-acrobot.json)
- En Linux con Python 3.12.14 se verificó la aceptación sobre `795fe6d`,
  usando el entorno de Acrobot instalado en Codex Cloud. Pasaron las 30
  pruebas. Los 1.000 episodios reprodujeron un retorno medio de −286,194
  y un éxito de 100 %, con la misma huella y sin diferencias por episodio.
  [Evidencia de aceptación en Linux](aceptacion-acrobot-linux.json)
- Juan verificó en Windows con Python 3.11.8 la misma huella y un retorno
  medio de −286,222, con 100 % de éxito y 35 episodios distintos. Cumplió
  las tolerancias. [Evidencia de la revisión en Windows](https://github.com/nacho-vazquez98/IA-2026-JuanEtchebarne-IgnacioVazquez/pull/19#pullrequestreview-6204242368)

## Verificación del código integrado

Se repitió la instalación desde los dos lockfiles sobre una extracción
limpia de `8df42dc`, que ya incluye el agente final de COUNTER. Se
usaron Linux, Python 3.12.14 y Poetry 2.1.1. Pasaron las 30 pruebas de
Acrobot y las 63 de Connect Four. La aceptación exacta de ACR-004
reprodujo los 1.000 episodios de validación con retorno medio −286,194
y 100 % de éxito.
[Evidencia de ACR-004](aceptacion-acrobot-integrado.json)

Desde `ConnectFour/`, el agente final con Alpha-Beta a profundidad 4
y W4 completó una partida contra Stratego. Ganó el jugador 1 con las
jugadas `3 0 2 4 5`.

```sh
poetry run python -B agente_final.py --sin-tablero
```

Para cerrar I06, queda repetir la verificación con el código y los
modelos del ZIP definitivo una vez armado, tras la revisión cruzada.
