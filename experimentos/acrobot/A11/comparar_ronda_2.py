"""Recalcula la segunda ronda de Dyna-Q desde el plan y los archivos crudos."""

import argparse
import csv
import json
from pathlib import Path
from statistics import mean
import sys

RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ / "Acrobot"))

import gymnasium as gym
import numpy as np
from matplotlib.figure import Figure

from comparar_grillas import REFERENCIA, leer_episodios, leer_json
from experimentos_dyna_q import (
    EPISODIOS, PARES_SEMILLAS, VALIDACIONES, cargar_replicas_angulares, resumir_replicas,
)
from experimentos_qlearning import (
    ENTORNO, EPISODIOS_EVALUACION, GAMMA_EVALUACION, MAX_PASOS, SEMILLA_POLITICA,
    SEMILLAS_EVALUACION, VERSION_MODELO, cargar_modelo,
)

GRILLAS = ("angular", "directa")
NIVELES = (0, 1, 15)


def graficar(grillas, aleatoria, destino):
    figura = Figure(figsize=(9.5, 4.2), layout="constrained")
    ejes = figura.subplots(1, 2, sharey=True)
    for grilla, eje in zip(GRILLAS, ejes, strict=True):
        replicas = grillas[grilla]["replicas"]
        for (semilla, _), color in zip(PARES_SEMILLAS, ("#1b6e91", "#a84826", "#4b7450"), strict=True):
            grupo = [f for f in replicas if f["semilla_entorno"] == semilla]
            eje.plot(range(len(NIVELES)), [f["retorno_greedy"] for f in grupo], marker="o", label=semilla, color=color)
        eje.axhline(aleatoria["retorno_greedy"], color="#666666", ls="--", label="Aleatoria")
        eje.set_xticks(range(len(NIVELES)), NIVELES)
        eje.set_xlabel("Pasos de planificación por interacción real")
        eje.set_title("Angular" if grilla == "angular" else "Directa uniforme")
        eje.grid(axis="y", alpha=0.25)
    ejes[0].set_ylabel("Retorno medio sin descuento")
    ejes[1].legend(title="Semilla de entrenamiento", loc="best", fontsize=8)
    figura.suptitle("Dyna-Q en Acrobot-v1 · 500 episodios de entrenamiento por réplica")
    figura.savefig(destino, dpi=150)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("datos", type=Path)
    parser.add_argument("salida", type=Path)
    parser.add_argument("--archivado", action="store_true", help="Lee los datos nuevos bajo sus IDs ACR.")
    args = parser.parse_args()
    experimentos = RAIZ / "experimentos/acrobot"
    crudos = leer_json(args.datos, "plan.json")
    controles = cargar_replicas_angulares()
    plan = [
        (grilla, n, semilla, agente)
        for grilla in GRILLAS for semilla, agente in PARES_SEMILLAS
        for n in NIVELES if (grilla, n, semilla) not in controles
    ]
    if (crudos["corridas"] != [
        {"grilla": g, "n": n, "semilla_entorno": s, "semilla_agente": a} for g, n, s, a in plan
    ] or crudos["reutilizadas"] != [fila["id"] for fila in controles.values()]):
        raise ValueError("La salida no corresponde a la matriz autorizada de A11.")

    filas = {k: {**f, "origen": "ronda-1"} for k, f in controles.items()}
    for indice, (g, n, s, a) in enumerate(plan, start=56):
        id_corrida = f"ACR-{indice:03d}"
        ruta = experimentos / id_corrida if args.archivado else args.datos / f"{g}/semilla-{s}/n-{n}"
        entreno, validacion = ruta / "entrenamiento", ruta / "validacion"
        with gym.make(ENTORNO, render_mode=None, max_episode_steps=MAX_PASOS) as entorno:
            _, modelo, huella = cargar_modelo(entreno / "modelo.npz", entorno, SEMILLA_POLITICA)
        config = leer_json(entreno, "config.json")
        metadatos = leer_json(validacion, "config.json")
        esperado = {
            "version": VERSION_MODELO, "entorno": ENTORNO, "max_pasos": MAX_PASOS,
            "algoritmo": "dyna-q", "grilla": g, "alpha": 0.5, "gamma": 0.99,
            "episodios": EPISODIOS, "semilla_entorno_inicial": s, "semilla_agente": a,
            "pasos_planificacion": n, "decaimiento": "lineal_por_episodio",
            "epsilon_inicial": 1.0, "epsilon_final": 0.05,
        }
        if modelo != esperado or any(config[k] != v for k, v in esperado.items()):
            raise ValueError(f"Modelo o entrenamiento incompatible en {ruta}.")
        if (metadatos["modelo"] != modelo or metadatos["sha256_modelo"] != huella
                or metadatos["commit"] != config["commit"] or metadatos["epsilon"] != 0
                or metadatos["conjunto"] != "validacion" or metadatos["politica"] != "greedy"
                or metadatos["semilla_politica"] != SEMILLA_POLITICA
                or metadatos["gamma_evaluacion"] != GAMMA_EVALUACION
                or metadatos["episodios"] != VALIDACIONES):
            raise ValueError(f"Validación incompatible en {ruta}.")
        episodios = leer_episodios(entreno, s, EPISODIOS)
        leidos = leer_episodios(validacion, SEMILLAS_EVALUACION["validacion"], VALIDACIONES)
        np.testing.assert_array_equal(
            [float(f["epsilon"]) for f in episodios], np.linspace(1, 0.05, EPISODIOS),
        )
        pasos = sum(int(f["pasos"]) for f in episodios)
        resumen = leer_json(entreno, "resumen.json")
        evaluacion = leer_json(validacion, "resumen.json")
        if (resumen["actualizaciones_reales"] != pasos or resumen["actualizaciones_simuladas"] != n * pasos
                or evaluacion["retorno_promedio"] != mean(float(f["retorno"]) for f in leidos)
                or evaluacion["tasa_exito"] != mean(f["terminado"] == "True" for f in leidos)):
            raise ValueError(f"Las métricas o los conteos no coinciden en {ruta}.")
        filas[g, n, s] = {
            "id": id_corrida, "grilla": g, "origen": "ronda-2", "n": n,
            "semilla_entorno": s, "semilla_agente": a, "episodios_entrenamiento": len(episodios),
            "episodios_validacion": len(leidos), "pasos_entrenamiento": pasos,
            "pasos_validacion": sum(int(f["pasos"]) for f in leidos), "actualizaciones_simuladas": n * pasos,
            "segundos_entrenamiento": resumen["segundos"], "segundos_validacion": evaluacion["segundos"],
            "retorno_greedy": evaluacion["retorno_promedio"], "exito_greedy": evaluacion["tasa_exito"],
            "commit": config["commit"], "sha256_modelo": huella,
        }

    grillas = {
        g: resumir_replicas([filas[g, n, s] for s, _ in PARES_SEMILLAS for n in NIVELES], NIVELES)
        for g in GRILLAS
    }
    referencia = leer_episodios(
        experimentos / REFERENCIA / "validacion", SEMILLAS_EVALUACION["validacion"], EPISODIOS_EVALUACION,
    )[:VALIDACIONES]
    aleatoria = {
        "retorno_greedy": mean(float(f["retorno"]) for f in referencia),
        "exito_greedy": mean(f["terminado"] == "True" for f in referencia),
    }
    candidatos = [(g, f) for g, m in grillas.items() for f in m["agregados"] if f["n"] > 0]
    grilla, elegida = max(candidatos, key=lambda p: (p[1]["retorno_greedy"], p[1]["exito_greedy"], -p[1]["n"]))
    resumen = {
        "grillas": grillas, "referencia_aleatoria": aleatoria,
        "seleccion_con_planificacion": {"grilla": grilla, "n": elegida["n"]},
    }
    args.salida.mkdir()
    (args.salida / "resumen.json").write_text(json.dumps(resumen, indent=2) + "\n", encoding="utf-8")
    replicadas = [f for resultados in grillas.values() for f in resultados["replicas"]]
    with (args.salida / "replicas.csv").open("w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=replicadas[0].keys(), lineterminator="\n")
        escritor.writeheader()
        escritor.writerows(replicadas)
    graficar(grillas, aleatoria, args.salida / "comparacion.png")


if __name__ == "__main__":
    main()
