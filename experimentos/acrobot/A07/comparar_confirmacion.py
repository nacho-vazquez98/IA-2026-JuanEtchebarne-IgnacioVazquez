"""Valida y compara la confirmación de A07 con las réplicas formales de A06."""

import argparse
import csv
import json
from pathlib import Path
from statistics import mean, stdev
import sys

RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ / "Acrobot"))

import gymnasium as gym
import numpy as np

from comparar_grillas import (
    REFERENCIA, REPLICAS, SEMILLAS, leer_episodios, leer_json, medir_replica, medir_validacion,
)
from experimentos_qlearning import (
    ENTORNO, EPISODIOS_ENTRENAMIENTO, MAX_PASOS, SEMILLA_POLITICA, VERSION_MODELO, cargar_modelo,
)


CONJUNTOS = ("referencia", "candidata")
GRILLAS = ("angular", "directa")


def resumir_grilla(grupos):
    semillas = [f["semilla_entorno"] for f in grupos["referencia"]]
    if semillas != [f["semilla_entorno"] for f in grupos["candidata"]]:
        raise ValueError("Las dos configuraciones deben compartir semillas de entrenamiento.")
    agregados = {}
    for nombre, filas in grupos.items():
        retornos = [f["retorno_promedio"] for f in filas]
        agregados[nombre] = {
            "retorno_promedio": mean(retornos), "desviacion_muestral": stdev(retornos),
            "tasa_exito": mean(f["tasa_exito"] for f in filas),
            "pasos_entrenamiento": mean(f["pasos_entrenamiento"] for f in filas),
        }
    diferencias = {
        c["semilla_entorno"]: c["retorno_promedio"] - r["retorno_promedio"]
        for r, c in zip(grupos["referencia"], grupos["candidata"])
    }
    return {
        **agregados, "diferencias_por_semilla": diferencias,
        "diferencia_media": mean(diferencias.values()),
        "desviacion_muestral_diferencias": stdev(diferencias.values()),
    }


def graficar(replicas, aleatoria, destino):
    from matplotlib.figure import Figure

    figura = Figure(figsize=(9.5, 4.2), layout="constrained")
    ejes = figura.subplots(1, 2, sharey=True)
    for grilla, eje in zip(GRILLAS, ejes):
        for semilla, color in zip(SEMILLAS, ("#1b6e91", "#a84826", "#4b7450")):
            filas = [f for f in replicas if f["grilla"] == grilla and f["semilla_entorno"] == semilla]
            eje.plot([0, 1], [f["retorno_promedio"] for f in filas], marker="o", color=color, label=semilla)
        eje.axhline(aleatoria["retorno_promedio"], color="#666666", linestyle="--", label="Aleatoria")
        eje.set_xticks([0, 1], ["Referencia", "Candidata"])
        eje.set_title("Angular" if grilla == "angular" else "Directa uniforme")
        eje.grid(axis="y", alpha=0.25)
    ejes[0].set_ylabel("Retorno medio sin descuento")
    ejes[1].legend(title="Semilla de entrenamiento", loc="best", fontsize=8)
    figura.suptitle("Q-Learning en Acrobot-v1 · 10.000 episodios de entrenamiento por réplica")
    figura.savefig(destino, dpi=150)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("datos", type=Path)
    parser.add_argument("salida", type=Path)
    parser.add_argument("--archivado", action="store_true", help="Lee las seis corridas bajo sus IDs ACR.")
    args = parser.parse_args()
    base = RAIZ / "experimentos/acrobot"
    filas, grillas = [], {}
    for posicion, grilla in enumerate(GRILLAS):
        grupos = {nombre: [] for nombre in CONJUNTOS}
        if len(SEMILLAS) != len(REPLICAS[grilla]):
            raise ValueError(f"La grilla {grilla} debe tener un control por semilla.")
        for i, (semilla, control) in enumerate(zip(SEMILLAS, REPLICAS[grilla])):
            semilla_agente = 310_001 + i
            id_candidato = f"ACR-{50 + posicion * len(SEMILLAS) + i:03d}"
            candidata = args.datos / (id_candidato if args.archivado else f"{grilla}/semilla-{semilla}")
            grupos["referencia"].append(medir_replica(base, control, grilla, semilla, semilla_agente))
            entrenamiento, validacion = candidata / "entrenamiento", candidata / "validacion"
            metadatos = leer_json(entrenamiento, "config.json")
            modelo_npz = entrenamiento / "modelo.npz"
            with gym.make(ENTORNO, render_mode=None, max_episode_steps=MAX_PASOS) as entorno:
                agente, config, huella = cargar_modelo(modelo_npz, entorno, SEMILLA_POLITICA)
            esperado = {
                "version": VERSION_MODELO, "entorno": ENTORNO, "max_pasos": MAX_PASOS,
                "algoritmo": "qlearning", "grilla": grilla, "alpha": 0.25, "gamma": 0.995,
                "epsilon_inicial": 1, "epsilon_final": 0.20, "decaimiento": "lineal_por_episodio",
                "episodios": EPISODIOS_ENTRENAMIENTO, "semilla_entorno_inicial": semilla,
                "semilla_agente": semilla_agente,
            }
            if config != esperado or any(metadatos[k] != v for k, v in esperado.items()):
                raise ValueError(f"Entrenamiento incompatible en {candidata}.")
            metadatos_validacion = leer_json(validacion, "config.json")
            if (metadatos_validacion["modelo"] != config or metadatos_validacion["sha256_modelo"] != huella
                    or metadatos_validacion["commit"] != metadatos["commit"]):
                raise ValueError(f"Procedencia de validación incompatible en {candidata}.")
            episodios = leer_episodios(entrenamiento, semilla, EPISODIOS_ENTRENAMIENTO)
            np.testing.assert_array_equal(
                [float(f["epsilon"]) for f in episodios], np.linspace(1, 0.20, EPISODIOS_ENTRENAMIENTO),
            )
            exitos = [f["terminado"] == "True" for f in episodios]
            resumen_entrenamiento = leer_json(entrenamiento, "resumen.json")
            if (resumen_entrenamiento["tasa_exito"] != mean(exitos)
                    or resumen_entrenamiento["retorno_promedio"] != mean(float(f["retorno"]) for f in episodios)):
                raise ValueError(f"Métricas de entrenamiento incompatibles en {candidata}.")
            grupos["candidata"].append({
                "id": id_candidato, "grilla": grilla, "semilla_entorno": semilla, "semilla_agente": semilla_agente,
                "pasos_entrenamiento": sum(int(f["pasos"]) for f in episodios),
                "tasa_exito_entrenamiento": mean(exitos), "exitos_ultimos_1000_entrenamiento": sum(exitos[-1000:]),
                "segundos_entrenamiento": resumen_entrenamiento["segundos"],
                "bytes_tabla_q": agente.q.nbytes, "bytes_modelo_npz": modelo_npz.stat().st_size,
                "celdas_q_no_nulas": int(np.count_nonzero(agente.q)),
                **medir_validacion(validacion, "greedy"),
            })
        for nombre, grupo in grupos.items():
            filas.extend({"configuracion": nombre, **f} for f in grupo)
        grillas[grilla] = resumir_grilla(grupos)

    aleatoria = medir_validacion(base / REFERENCIA / "validacion", "aleatoria")
    orden = sorted(
        [(grilla, config) for grilla in GRILLAS for config in CONJUNTOS],
        key=lambda p: (
            grillas[p[0]][p[1]]["retorno_promedio"], grillas[p[0]][p[1]]["tasa_exito"],
            -grillas[p[0]][p[1]]["desviacion_muestral"],
        ),
        reverse=True,
    )
    grilla, nombre = orden[0]
    elegidas = [f for f in filas if (f["grilla"], f["configuracion"]) == (grilla, nombre)]
    modelo = sorted(elegidas, key=lambda fila: (fila["retorno_promedio"], fila["semilla_entorno"]))[1]
    resumen = {
        "referencia_aleatoria": aleatoria, "grillas": grillas,
        "seleccion": {"grilla": grilla, "configuracion": nombre, "replica_mediana": modelo["id"]},
    }

    args.salida.mkdir()
    (args.salida / "resumen.json").write_text(json.dumps(resumen, indent=2) + "\n", encoding="utf-8")
    with (args.salida / "replicas.csv").open("w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=filas[0].keys(), lineterminator="\n")
        escritor.writeheader()
        escritor.writerows(filas)
    graficar(filas, aleatoria, args.salida / "comparacion.png")


if __name__ == "__main__":
    main()
