"""Verifica los controles archivados y emite el plan formal de A12 por stdout."""

import json
from pathlib import Path
import sys

RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ / "Acrobot"))

import gymnasium as gym

from comparar_grillas import REPLICAS, SEMILLAS, medir_replica
from experimentos_qlearning import (
    ENTORNO, EPISODIOS_ENTRENAMIENTO, EPISODIOS_EVALUACION, MAX_PASOS,
    SEMILLA_POLITICA, SEMILLAS_EVALUACION, cargar_modelo,
)


def main():
    experimentos = RAIZ / "experimentos/acrobot"
    grilla, n = "angular", 1
    if len(SEMILLAS) != len(REPLICAS[grilla]):
        raise ValueError("Se necesita un control por semilla.")
    controles, dyna_q, finales = [], [], []
    with gym.make(ENTORNO, render_mode=None, max_episode_steps=MAX_PASOS) as entorno:
        for i, (semilla, id_control) in enumerate(zip(SEMILLAS, REPLICAS[grilla]), start=1):
            semilla_agente = 310_000 + i
            medidas = medir_replica(experimentos, id_control, grilla, semilla, semilla_agente)
            modelo = experimentos / id_control / "entrenamiento/modelo.npz"
            _, configuracion, huella = cargar_modelo(modelo, entorno, SEMILLA_POLITICA)
            controles.append({
                "id": id_control, "modelo": modelo.relative_to(RAIZ).as_posix(),
                "huella_sha256": huella, "configuracion": configuracion,
                "retorno_medio_validacion": medidas["retorno_promedio"],
                "tasa_exito_validacion": medidas["tasa_exito"],
            })
            id_dyna = f"ACR-{67 + i:03d}"
            dyna_q.append({
                "id": id_dyna, "control": id_control,
                "configuracion": {**configuracion, "algoritmo": "dyna-q", "pasos_planificacion": n},
                "episodios_validacion": EPISODIOS_EVALUACION,
            })
            finales.extend([
                {"id": id_control, "metodo": "qlearning"},
                {"id": id_dyna, "metodo": "dyna-q"},
            ])
    finales.append({"id": "aleatoria", "metodo": "aleatoria"})
    print(json.dumps({
        "controles_qlearning": controles,
        "entrenamientos_dyna_q_previstos": dyna_q,
        "evaluacion_final_prevista": {
            "politicas": finales, "episodios_por_politica": EPISODIOS_EVALUACION,
            "primera_semilla_entorno": SEMILLAS_EVALUACION["final"], "semilla_politica": SEMILLA_POLITICA,
        },
        "presupuesto_maximo": {
            "pasos_reales_entrenamiento": len(dyna_q) * EPISODIOS_ENTRENAMIENTO * MAX_PASOS,
            "actualizaciones_simuladas": len(dyna_q) * EPISODIOS_ENTRENAMIENTO * MAX_PASOS * n,
            "pasos_validacion": len(dyna_q) * EPISODIOS_EVALUACION * MAX_PASOS,
            "pasos_evaluacion_final": len(finales) * EPISODIOS_EVALUACION * MAX_PASOS,
        },
    }, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
