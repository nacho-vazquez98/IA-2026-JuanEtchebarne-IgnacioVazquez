"""Verifica y agrega los resultados de la primera ronda de A07."""

import argparse
import csv
import hashlib
import json
from pathlib import Path
from statistics import mean, stdev
import sys

from ejecutar import planificar

RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ / "Acrobot"))

import numpy as np

from comparar_grillas import leer_episodios, leer_json
from experimentos_qlearning import (
    ENTORNO, EPISODIOS_EVALUACION, GAMMA_EVALUACION, MAX_PASOS, SEMILLA_POLITICA,
    SEMILLAS_EVALUACION, VERSION_MODELO, resumir_evaluacion,
)


def medir_corrida(carpeta, parametros, semillas, episodios, validaciones):
    entrenamiento, validacion = carpeta / "entrenamiento", carpeta / "validacion"
    alpha, gamma, epsilon = parametros
    semilla_entorno, semilla_agente = semillas
    config = leer_json(entrenamiento, "config.json")
    esperado = {
        "version": VERSION_MODELO, "entorno": ENTORNO, "max_pasos": MAX_PASOS,
        "algoritmo": "qlearning", "grilla": "angular", "alpha": alpha, "gamma": gamma,
        "epsilon_inicial": 1, "epsilon_final": epsilon, "decaimiento": "lineal_por_episodio",
        "episodios": episodios, "semilla_entorno_inicial": semilla_entorno,
        "semilla_agente": semilla_agente,
    }
    if any(config[campo] != valor for campo, valor in esperado.items()):
        raise ValueError(f"Entrenamiento incompatible en {carpeta}.")

    modelo = entrenamiento / "modelo.npz"
    config_validacion = leer_json(validacion, "config.json")
    semilla_validacion = SEMILLAS_EVALUACION["validacion"]
    validacion_esperada = {
        "commit": config["commit"], "entorno": ENTORNO, "max_pasos": MAX_PASOS,
        "modelo": esperado, "sha256_modelo": hashlib.sha256(modelo.read_bytes()).hexdigest(),
        "conjunto": "validacion", "politica": "greedy", "epsilon": 0, "episodios": validaciones,
        "semilla_entorno_inicial": semilla_validacion, "semilla_politica": SEMILLA_POLITICA,
        "gamma_evaluacion": GAMMA_EVALUACION,
    }
    if any(config_validacion[campo] != valor for campo, valor in validacion_esperada.items()):
        raise ValueError(f"Validación incompatible en {carpeta}.")

    entrenadas = leer_episodios(entrenamiento, semilla_entorno, episodios)
    np.testing.assert_array_equal(
        [float(fila["epsilon"]) for fila in entrenadas], np.linspace(1, epsilon, episodios),
    )
    pasos = sum(int(fila["pasos"]) for fila in entrenadas)
    evaluadas = leer_episodios(validacion, semilla_validacion, validaciones)
    metricas = resumir_evaluacion([
        {
            "pasos": int(fila["pasos"]), "terminado": fila["terminado"] == "True",
            "retorno": float(fila["retorno"]), "retorno_descontado": float(fila["retorno_descontado"]),
            "max_q_inicial": float(fila["max_q_inicial"]),
        }
        for fila in evaluadas
    ])
    resumen_evaluacion = leer_json(validacion, "resumen.json")
    if any(resumen_evaluacion[campo] != valor for campo, valor in metricas.items()):
        raise ValueError(f"Las métricas de validación no coinciden en {carpeta}.")
    return {
        "alpha": alpha, "gamma": gamma, "epsilon_final": epsilon,
        "semilla_entorno": semilla_entorno, "semilla_agente": semilla_agente,
        "commit": config["commit"], "sha256_modelo": config_validacion["sha256_modelo"],
        "pasos_entrenamiento": pasos, "pasos_validacion": sum(int(f["pasos"]) for f in evaluadas),
        "segundos_entrenamiento": leer_json(entrenamiento, "resumen.json")["segundos"],
        "segundos_validacion": resumen_evaluacion["segundos"],
        "retorno_greedy": metricas["retorno_promedio"], "exito_greedy": metricas["tasa_exito"],
        "retorno_descontado_greedy": metricas["retorno_descontado_promedio"],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("datos", type=Path, help="Carpeta escrita por ejecutar.py ronda-1.")
    parser.add_argument("salida", type=Path, help="Carpeta nueva para el CSV y el resumen.")
    parser.add_argument(
        "--archivado", action="store_true",
        help="Lee las corridas archivadas bajo los ID ACR-029 a ACR-040.",
    )
    args = parser.parse_args()
    episodios, validaciones, matriz = planificar("ronda-1")
    replicas = []
    for numero, (ruta, parametros, semillas) in enumerate(matriz, start=29):
        id_corrida = f"ACR-{numero:03d}"
        carpeta = args.datos / (id_corrida if args.archivado else ruta)
        replicas.append({
            "id": id_corrida, "configuracion": Path(ruta).name,
            **medir_corrida(carpeta, parametros, semillas, episodios, validaciones),
        })
    control = {r["semilla_entorno"]: r["retorno_greedy"] for r in replicas if r["configuracion"] == "referencia"}
    agregados = {}
    for nombre in dict.fromkeys(r["configuracion"] for r in replicas):
        grupo = [r for r in replicas if r["configuracion"] == nombre]
        retornos = [r["retorno_greedy"] for r in grupo]
        diferencias = {r["semilla_entorno"]: r["retorno_greedy"] - control[r["semilla_entorno"]] for r in grupo}
        agregados[nombre] = {
            "retorno_greedy": mean(retornos), "desviacion_muestral": stdev(retornos),
            "exito_greedy": mean(r["exito_greedy"] for r in grupo),
            "diferencias_por_semilla": diferencias, "diferencia_media": mean(diferencias.values()),
            "desviacion_muestral_diferencias": stdev(diferencias.values()),
        }
    aleatoria = leer_episodios(
        RAIZ / "experimentos/acrobot/ACR-003/validacion",
        SEMILLAS_EVALUACION["validacion"], EPISODIOS_EVALUACION,
    )[:validaciones]
    resumen = {
        "episodios_entrenamiento": episodios, "episodios_validacion": validaciones,
        "referencia_aleatoria": {
            "retorno_greedy": mean(float(r["retorno"]) for r in aleatoria),
            "tasa_exito": mean(r["terminado"] == "True" for r in aleatoria),
        },
        "agregados": agregados,
    }
    args.salida.mkdir()
    (args.salida / "resumen.json").write_text(json.dumps(resumen, indent=2) + "\n", encoding="utf-8")
    with (args.salida / "replicas.csv").open("w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=replicas[0].keys(), lineterminator="\n")
        escritor.writeheader()
        escritor.writerows(replicas)


if __name__ == "__main__":
    main()
