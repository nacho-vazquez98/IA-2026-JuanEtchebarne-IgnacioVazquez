"""Guardado de resultados crudos de experimentos en ``experimentos/counter/<ID>/``."""
import csv
import json
import platform
import shutil
import subprocess
import sys
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

RAIZ_REPO = Path(__file__).resolve().parent.parent
CARPETA_EXPERIMENTOS = RAIZ_REPO / "experimentos" / "counter"


def commit_actual():
    try:
        salida = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=RAIZ_REPO, capture_output=True, text=True, check=True,
        )
        # Los resultados de experimentos no cuentan como cambios de código.
        sucio = subprocess.run(
            ["git", "status", "--porcelain", "--", ".", ":(exclude)experimentos"],
            cwd=RAIZ_REPO, capture_output=True, text=True, check=True,
        ).stdout.strip()
        return salida.stdout.strip() + ("-sucio" if sucio else "")
    except (OSError, subprocess.CalledProcessError):
        return "desconocido"


def guardar_corrida(id_experimento, configuracion, filas, resumen, carpeta_base=None):
    """Escribe ``config.json``, ``partidas.csv`` y ``resumen.json``; devuelve la carpeta."""
    carpeta = Path(carpeta_base or CARPETA_EXPERIMENTOS) / id_experimento
    carpeta.mkdir(parents=True, exist_ok=True)

    metadatos = {
        "id": id_experimento,
        "fecha": datetime.now().isoformat(timespec="seconds"),
        "commit": commit_actual(),
        "python": sys.version.split()[0],
        "plataforma": platform.platform(),
        "configuracion": configuracion,
    }
    (carpeta / "config.json").write_text(
        json.dumps(metadatos, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    (carpeta / "resumen.json").write_text(
        json.dumps(resumen, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    if filas:
        with open(carpeta / "partidas.csv", "w", newline="", encoding="utf-8") as archivo:
            escritor = csv.DictWriter(archivo, fieldnames=list(filas[0].keys()))
            escritor.writeheader()
            escritor.writerows(filas)
    return carpeta


def reservar_carpeta(id_experimento, carpeta_base=None):
    """Crea ``<carpeta_base>/<id_experimento>`` con un ``mkdir`` exclusivo y la devuelve.

    El ``mkdir`` es atómico en el sistema de archivos: si la carpeta ya existe, o
    si otro proceso la reservó primero, lanza ``FileExistsError`` sin tocar nada,
    así una corrida registrada no se sobrescribe.
    """
    base = Path(carpeta_base or CARPETA_EXPERIMENTOS)
    base.mkdir(parents=True, exist_ok=True)
    carpeta = base / id_experimento
    carpeta.mkdir()
    return carpeta


@contextmanager
def borrar_si_falla(carpeta):
    """Elimina ``carpeta`` si el bloque falla, para no dejar una corrida parcial.

    Usar solo con una carpeta que este proceso reservó con ``reservar_carpeta``.
    """
    try:
        yield carpeta
    except BaseException:
        shutil.rmtree(carpeta, ignore_errors=True)
        raise
