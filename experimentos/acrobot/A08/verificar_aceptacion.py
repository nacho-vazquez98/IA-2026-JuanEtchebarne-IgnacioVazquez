"""Comprueba la aceptación portable de un NPZ archivado de ACROBAT."""

import argparse
import hashlib
import json
from pathlib import Path
import platform
import sys

RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ / "Acrobot"))

from comparar_grillas import leer_episodios, leer_json, medir_validacion
from experimentos_qlearning import EPISODIOS_EVALUACION, SEMILLAS_EVALUACION


TOLERANCIAS = {"retorno_promedio": 5.0, "tasa_exito": 0.01}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("experimento", type=Path, help="Corrida original con entrenamiento y validación.")
    parser.add_argument("evaluacion", type=Path, help="Validación nueva de 1.000 episodios.")
    parser.add_argument("--exacta", action="store_true", help="Exige igualdad por episodio en el mismo entorno.")
    args = parser.parse_args()

    modelo = args.experimento / "entrenamiento/modelo.npz"
    huella = hashlib.sha256(modelo.read_bytes()).hexdigest()
    archivada = args.experimento / "validacion"
    for carpeta in (archivada, args.evaluacion):
        config = leer_json(carpeta, "config.json")
        if config["sha256_modelo"] != huella:
            parser.error(f"La huella de la evaluación no coincide con el NPZ en {carpeta}.")

    original = medir_validacion(archivada, "greedy")
    repetida = medir_validacion(args.evaluacion, "greedy")
    metricas = {}
    for nombre, tolerancia in TOLERANCIAS.items():
        diferencia = abs(repetida[nombre] - original[nombre])
        if diferencia > tolerancia + 1e-12:
            parser.error(f"{nombre}: diferencia {diferencia:.8g}, tolerancia {tolerancia:.8g}.")
        metricas[nombre] = {
            "archivada": original[nombre], "reproducida": repetida[nombre],
            "diferencia_absoluta": diferencia, "tolerancia": tolerancia,
        }
    semilla = SEMILLAS_EVALUACION["validacion"]
    esperadas = leer_episodios(archivada, semilla, EPISODIOS_EVALUACION)
    observadas = leer_episodios(args.evaluacion, semilla, EPISODIOS_EVALUACION)
    distintos = sum(e != o for e, o in zip(esperadas, observadas))
    if args.exacta and distintos:
        parser.error(f"Difieren {distintos} episodios de la validación archivada.")

    print(json.dumps({
        "id": args.experimento.name, "sha256_modelo": huella,
        "plataforma_verificacion": platform.system(), "python_verificacion": platform.python_version(),
        "commit_evaluacion": leer_json(args.evaluacion, "config.json")["commit"],
        "episodios": EPISODIOS_EVALUACION, "primera_semilla": semilla,
        "episodios_distintos": distintos, "metricas": metricas,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
