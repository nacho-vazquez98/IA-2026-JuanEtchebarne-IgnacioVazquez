"""Genera curvas emparejadas y costos a partir del entrenamiento archivado."""

import argparse
import csv
from pathlib import Path
import sys

RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ / "Acrobot"))

import numpy as np

from comparar_grillas import leer_episodios, leer_json


METODOS = ("Q-Learning", "Dyna-Q")


def leer_entrenamiento(carpeta, metodo, semilla, ventana):
    entrenamiento = carpeta / "entrenamiento"
    config = leer_json(entrenamiento, "config.json")
    if config["semilla_entorno_inicial"] != semilla:
        raise ValueError(f"La semilla de entrenamiento no coincide en {carpeta}.")
    n = config.get("pasos_planificacion", 0)
    esperado = 0 if metodo == "Q-Learning" else 1
    if n != esperado or config["algoritmo"] not in ("qlearning", "dyna-q"):
        raise ValueError(f"El algoritmo o la planificación no coinciden en {carpeta}.")
    if esperado > 0 and config["algoritmo"] != "dyna-q":
        raise ValueError(f"Se esperaba un modelo Dyna-Q en {carpeta}.")
    filas = leer_episodios(entrenamiento, semilla, config["episodios"])
    if not 1 <= ventana <= len(filas):
        raise ValueError(f"La ventana debe estar entre 1 y {len(filas)}.")
    pasos = np.cumsum([int(f["pasos"]) for f in filas])
    retornos = np.array([float(f["retorno"]) for f in filas])
    acumulados = np.concatenate(([0], np.cumsum(retornos)))
    promedios = (acumulados[ventana:] - acumulados[:-ventana]) / ventana
    resumen = leer_json(entrenamiento, "resumen.json")
    total = int(pasos[-1])
    simuladas = n * total
    if (resumen.get("actualizaciones_reales", total) != total
            or resumen.get("actualizaciones_simuladas", simuladas) != simuladas):
        raise ValueError(f"Conteos de actualización incompatibles en {carpeta}.")
    costo = {
        "id": carpeta.name, "metodo": metodo, "semilla_entorno": semilla,
        "episodios": len(filas), "pasos_reales": total, "actualizaciones_simuladas": simuladas,
        "segundos_entrenamiento": resumen["segundos"],
        "segundos_por_millon_de_pasos_reales": resumen["segundos"] / total * 1_000_000,
        "bytes_tabla_q": resumen["bytes_tabla_q"],
        "bytes_npz": (entrenamiento / "modelo.npz").stat().st_size,
    }
    return config, pasos[ventana - 1:], promedios, costo


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("salida", type=Path, help="Carpeta nueva para el gráfico y el CSV de costos.")
    parser.add_argument("--datos", type=Path, default=RAIZ / "experimentos/acrobot")
    parser.add_argument("--ventana", type=int, default=100, help="Episodios para la media móvil.")
    parser.add_argument("--ensayo", action="store_true", help="Usa las réplicas angulares archivadas de A11.")
    args = parser.parse_args()

    if args.ensayo:
        archivo = leer_json(args.datos / "A11/ronda-2", "resumen.json")
        angulares = archivo["grillas"]["angular"]["replicas"]
        por_configuracion = {(f["semilla_entorno"], f["n"]): f["id"] for f in angulares}
        pares = [
            (semilla, control, por_configuracion[semilla, 1])
            for (semilla, n), control in sorted(por_configuracion.items()) if n == 0
        ]
    else:
        plan = leer_json(RAIZ / "experimentos/acrobot/A12", "plan_formal.json")
        pares = [
            (f["configuracion"]["semilla_entorno_inicial"], f["control"], f["id"])
            for f in plan["entrenamientos_dyna_q_previstos"]
        ]

    if len(pares) != 3 or len({p[0] for p in pares}) != 3:
        raise ValueError("Se esperan tres pares con semillas de entrenamiento diferentes.")
    from matplotlib.figure import Figure

    figura = Figure(figsize=(10.5, 4.4), layout="constrained")
    por_episodio, por_paso = figura.subplots(1, 2, sharey=True)
    campos_comunes = (
        "entorno", "version", "grilla", "alpha", "gamma", "epsilon_inicial", "epsilon_final",
        "decaimiento", "episodios", "max_pasos", "semilla_entorno_inicial", "semilla_agente",
    )
    costos = []
    for i, (semilla, control, dyna) in enumerate(pares):
        muestras = [
            leer_entrenamiento(args.datos / id_corrida, metodo, semilla, args.ventana)
            for id_corrida, metodo in zip((control, dyna), METODOS, strict=True)
        ]
        primera, segunda = (m[0] for m in muestras)
        if any(primera[c] != segunda[c] for c in campos_comunes):
            raise ValueError(f"Las dos corridas de la semilla {semilla} no son comparables.")
        if primera["episodios"] != (500 if args.ensayo else 10_000) or primera["grilla"] != "angular":
            raise ValueError(f"Horizonte o grilla incompatibles para la semilla {semilla}.")
        for (_, pasos, retorno, costo), color in zip(muestras, ("#286987", "#9f481f"), strict=True):
            estilo = {"color": color, "alpha": 0.75, "label": costo["metodo"] if i == 0 else "_nolegend_"}
            por_episodio.plot(range(args.ventana, costo["episodios"] + 1), retorno, **estilo)
            por_paso.plot(pasos / 1_000_000, retorno, **estilo)
            costos.append(costo)

    por_episodio.set_xlabel("Episodios de entrenamiento")
    por_paso.set_xlabel("Interacciones reales acumuladas (millones)")
    por_episodio.set_ylabel(f"Retorno medio móvil ({args.ventana} episodios)")
    por_episodio.legend(loc="best")
    por_episodio.grid(axis="y", alpha=0.25)
    por_paso.grid(axis="y", alpha=0.25)
    horizonte = "ensayo archivado de A11" if args.ensayo else "comparación formal de A12"
    figura.suptitle(f"Aprendizaje con exploración · {horizonte}")

    args.salida.mkdir()
    figura.savefig(args.salida / "aprendizaje.png", dpi=150)
    with (args.salida / "costos.csv").open("w", newline="", encoding="utf-8") as archivo_costos:
        escritor = csv.DictWriter(archivo_costos, fieldnames=costos[0].keys(), lineterminator="\n")
        escritor.writeheader()
        escritor.writerows(costos)


if __name__ == "__main__":
    main()
