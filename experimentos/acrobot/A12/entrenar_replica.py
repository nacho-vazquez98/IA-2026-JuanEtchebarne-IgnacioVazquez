"""Entrena una réplica Dyna-Q de A12 con la configuración de la matriz formal."""

import argparse
import json
from pathlib import Path
import sys

RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ / "Acrobot"))

from comparar_grillas import leer_json, medir_validacion
from dyna_q import AgenteDynaQ
from experimentos_dyna_q import ejecutar_corrida


def main():
    plan = leer_json(Path(__file__).resolve().parent, "plan_formal.json")
    corridas = {fila["id"]: fila for fila in plan["entrenamientos_dyna_q_previstos"]}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("id", choices=corridas, help="Réplica Dyna-Q de la matriz")
    parser.add_argument("salida", type=Path, help="Directorio que contendrá la carpeta de la réplica")
    args = parser.parse_args()
    replica = corridas[args.id]
    config = replica["configuracion"]
    carpeta = args.salida / args.id
    carpeta.mkdir(parents=True)

    resumen = ejecutar_corrida(
        carpeta, AgenteDynaQ, config["pasos_planificacion"],
        config["semilla_entorno_inicial"], config["semilla_agente"], grilla=config["grilla"],
        episodios_entrenamiento=config["episodios"],
        episodios_validacion=replica["episodios_validacion"],
    )
    guardada = leer_json(carpeta / "entrenamiento", "config.json")
    if any(guardada.get(campo) != valor for campo, valor in config.items()):
        raise ValueError(f"La configuración entrenada de {args.id} difiere de la matriz.")
    medir_validacion(carpeta / "validacion", "greedy")
    print(json.dumps({"id": args.id, **resumen}, indent=2))


if __name__ == "__main__":
    main()
