"""Fija los modelos de A12 con validación y verifica la evaluación final archivada."""

import argparse
import json
import math
from pathlib import Path
from statistics import mean, stdev
import sys

RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ / "Acrobot"))

import gymnasium as gym

from comparar_grillas import leer_episodios, leer_json, medir_validacion
from experimentos_qlearning import (
    ENTORNO, GAMMA_EVALUACION, MAX_PASOS, cargar_modelo, resumir_evaluacion,
)


A12 = Path(__file__).resolve().parent
EXPERIMENTOS = A12.parent


def fijar_modelos(plan):
    controles = {fila["id"]: fila for fila in plan["controles_qlearning"]}
    replicas = {fila["id"]: fila for fila in plan["entrenamientos_dyna_q_previstos"]}
    evaluacion = plan["evaluacion_final_prevista"]
    modelos = []
    with gym.make(ENTORNO, render_mode=None, max_episode_steps=MAX_PASOS) as entorno:
        for politica in evaluacion["politicas"]:
            id_corrida = politica["id"]
            if politica["metodo"] == "aleatoria":
                modelos.append({**politica, "modelo": None, "sha256_modelo": None, "configuracion": None})
                continue

            especificacion = (controles if politica["metodo"] == "qlearning" else replicas)[id_corrida]
            carpeta = EXPERIMENTOS / id_corrida
            ruta = carpeta / "entrenamiento/modelo.npz"
            _, config, huella = cargar_modelo(ruta, entorno, evaluacion["semilla_politica"])
            entrenamiento = leer_json(carpeta / "entrenamiento", "config.json")
            datos_validacion = leer_json(carpeta / "validacion", "config.json")
            if (config != especificacion["configuracion"]
                    or any(entrenamiento.get(campo) != valor for campo, valor in config.items())
                    or datos_validacion["sha256_modelo"] != huella):
                raise ValueError(f"Configuración o huella incompatible en {id_corrida}.")
            validacion = medir_validacion(carpeta / "validacion", "greedy")
            retorno, exito = validacion["retorno_promedio"], validacion["tasa_exito"]
            if id_corrida in controles and (
                huella != especificacion["huella_sha256"]
                or retorno != especificacion["retorno_medio_validacion"]
                or exito != especificacion["tasa_exito_validacion"]
            ):
                raise ValueError(f"El control archivado {id_corrida} difiere de la matriz.")
            modelos.append({
                **politica, "modelo": ruta.relative_to(RAIZ).as_posix(), "sha256_modelo": huella,
                "configuracion": config, "commit_entrenamiento": entrenamiento["commit"],
                "retorno_medio_validacion": retorno, "tasa_exito_validacion": exito,
            })

    dyna = sorted(
        (modelo for modelo in modelos if modelo["metodo"] == "dyna-q"),
        key=lambda modelo: (modelo["retorno_medio_validacion"], modelo["id"]),
    )
    if len(dyna) != 3:
        raise ValueError("Se necesitan tres modelos Dyna-Q para elegir la réplica mediana.")
    return {
        "conjunto": "final",
        "primera_semilla_entorno": evaluacion["primera_semilla_entorno"],
        "episodios_por_politica": evaluacion["episodios_por_politica"],
        "semilla_politica": evaluacion["semilla_politica"],
        "representante_qlearning": "ACR-004",
        "representante_dyna_q": dyna[1]["id"],
        "criterio_representante_dyna_q": "Mediana del retorno medio de validación; desempate por ID.",
        "modelos": modelos,
    }


def verificar_evaluacion(carpeta, modelo, manifiesto):
    config = leer_json(carpeta, "config.json")
    aprendida = modelo["modelo"] is not None
    primera_semilla = manifiesto["primera_semilla_entorno"]
    episodios = manifiesto["episodios_por_politica"]
    esperado = {
        "entorno": ENTORNO, "max_pasos": MAX_PASOS, "episodios": episodios,
        "conjunto": manifiesto["conjunto"], "semilla_entorno_inicial": primera_semilla,
        "semilla_politica": manifiesto["semilla_politica"], "gamma_evaluacion": GAMMA_EVALUACION,
        "politica": "greedy" if aprendida else "aleatoria", "epsilon": 0 if aprendida else None,
        "modelo": modelo["configuracion"], "sha256_modelo": modelo["sha256_modelo"],
    }
    if any(config.get(campo) != valor for campo, valor in esperado.items()) or not config["commit"]:
        raise ValueError(f"Configuración final incompatible en {carpeta}.")

    filas = []
    for episodio, fila in enumerate(leer_episodios(carpeta, primera_semilla, episodios), start=1):
        retorno = float(fila["retorno"])
        descuento = float(fila["retorno_descontado"])
        valor_q = float(fila["max_q_inicial"]) if fila["max_q_inicial"] else None
        descuento_esperado = -(1 - GAMMA_EVALUACION ** (-retorno)) / (1 - GAMMA_EVALUACION)
        if (int(fila["episodio"]) != episodio
                or not math.isclose(descuento, descuento_esperado, abs_tol=1e-10)
                or (valor_q is not None) != aprendida
                or (valor_q is not None and not math.isfinite(valor_q))):
            raise ValueError(f"Datos finales incompatibles en {carpeta}, episodio {episodio}.")
        filas.append({
            "retorno": retorno, "retorno_descontado": descuento, "max_q_inicial": valor_q,
            "terminado": fila["terminado"] == "True", "pasos": int(fila["pasos"]),
        })

    medido = resumir_evaluacion(filas)
    guardado = leer_json(carpeta, "resumen.json")
    for nombre, valor in medido.items():
        archivado = guardado[nombre]
        coincide = archivado is None if valor is None else math.isclose(archivado, valor, abs_tol=1e-10)
        if not coincide:
            raise ValueError(f"La métrica {nombre} difiere en {carpeta}.")

    segundos = guardado["segundos"]
    if not math.isfinite(segundos) or segundos < 0:
        raise ValueError(f"Tiempo de evaluación inválido en {carpeta}.")
    return config, {**medido, "segundos_evaluacion": segundos}


def resumir_comparacion(plan, manifiesto, carpeta):
    resultados = {}
    versiones = set()
    for modelo in manifiesto["modelos"]:
        id_corrida = modelo["id"]
        config, resultados[id_corrida] = verificar_evaluacion(carpeta / id_corrida, modelo, manifiesto)
        versiones.add((config["commit"], config["gymnasium"], config["numpy"]))
    if len(versiones) != 1:
        raise ValueError("Las evaluaciones deben compartir código, Gymnasium y NumPy.")

    metodos = {}
    for metodo in ("qlearning", "dyna-q"):
        grupo = [resultados[m["id"]] for m in manifiesto["modelos"] if m["metodo"] == metodo]
        retornos = [fila["retorno_promedio"] for fila in grupo]
        metodos[metodo] = {
            "replicas": len(grupo), "retorno_medio": mean(retornos),
            "desviacion_muestral_retorno": stdev(retornos),
            "tasa_exito_media": mean(fila["tasa_exito"] for fila in grupo),
            "retorno_descontado_medio": mean(fila["retorno_descontado_promedio"] for fila in grupo),
        }

    pares = []
    for replica in plan["entrenamientos_dyna_q_previstos"]:
        control, dyna = replica["control"], replica["id"]
        base, planificacion = resultados[control], resultados[dyna]
        pares.append({
            "semilla_entorno_entrenamiento": replica["configuracion"]["semilla_entorno_inicial"],
            "control": control, "dyna_q": dyna,
            "diferencia_retorno": planificacion["retorno_promedio"] - base["retorno_promedio"],
            "diferencia_exito": planificacion["tasa_exito"] - base["tasa_exito"],
        })
    diferencias = [par["diferencia_retorno"] for par in pares]
    commit, gymnasium, numpy = versiones.pop()
    return {
        "commit_evaluacion": commit, "gymnasium": gymnasium, "numpy": numpy,
        "por_politica": resultados, "por_metodo_entrenado": metodos, "pares": pares,
        "media_diferencias_retorno": mean(diferencias),
        "desviacion_muestral_diferencias_retorno": stdev(diferencias),
    }


def graficar_evaluacion(resumen, destino):
    from matplotlib.figure import Figure

    figura = Figure(figsize=(10, 4), layout="constrained")
    ejes = figura.subplots(1, 2)
    resultados, pares = resumen["por_politica"], resumen["pares"]
    posiciones = range(len(pares))
    etiquetas = [f"{par['semilla_entorno_entrenamiento']:,}".replace(",", ".") for par in pares]
    medidas = (
        ("retorno_promedio", "Retorno medio sin descuento", 1),
        ("tasa_exito", "Episodios exitosos (%)", 100),
    )
    for eje, (campo, etiqueta, escala) in zip(ejes, medidas):
        for posicion, par in zip(posiciones, pares):
            par_resultados = [resultados[par[metodo]][campo] * escala for metodo in ("control", "dyna_q")]
            eje.plot(
                [posicion - 0.12, posicion + 0.12], par_resultados,
                color="#87929c", linewidth=1.1, zorder=2,
            )
        for clave, desplazamiento, color, marcador, nombre in (
            ("control", -0.12, "#286987", "o", "Q-Learning"),
            ("dyna_q", 0.12, "#9f481f", "s", "Dyna-Q"),
        ):
            eje.scatter(
                [i + desplazamiento for i in posiciones],
                [resultados[par[clave]][campo] * escala for par in pares],
                color=color, marker=marcador, zorder=3, label=nombre,
            )
        eje.axhline(
            resultados["aleatoria"][campo] * escala, color="#61696e", linestyle="--", label="Aleatoria",
        )
        eje.set(xticks=list(posiciones), xticklabels=etiquetas, xlabel="Semilla de entrenamiento",
                ylabel=etiqueta, xlim=(-0.45, len(pares) - 0.55))
        eje.yaxis.grid(True, alpha=0.25)
    ejes[0].legend(loc="best")
    figura.suptitle("Evaluación final de Acrobot · 1.000 episodios por política")
    figura.savefig(destino, dpi=150)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    accion = parser.add_mutually_exclusive_group(required=True)
    accion.add_argument("--fijar", action="store_true", help="Emite la selección previa al conjunto final.")
    accion.add_argument("--evaluaciones", type=Path, help="Directorio con los resultados finales.")
    parser.add_argument("--grafico", type=Path, help="Guarda una figura de la comparación final.")
    args = parser.parse_args()
    if args.grafico and args.fijar:
        parser.error("--grafico requiere --evaluaciones.")
    plan = leer_json(A12, "plan_formal.json")
    manifiesto = fijar_modelos(plan)
    if args.fijar:
        salida = manifiesto
    else:
        if manifiesto != leer_json(A12, "modelos_finales.json"):
            parser.error("Los modelos disponibles no coinciden con la selección previa.")
        salida = resumir_comparacion(plan, manifiesto, args.evaluaciones)
        if args.grafico:
            graficar_evaluacion(salida, args.grafico)
    print(json.dumps(salida, indent=2, ensure_ascii=False, allow_nan=False))


if __name__ == "__main__":
    main()
