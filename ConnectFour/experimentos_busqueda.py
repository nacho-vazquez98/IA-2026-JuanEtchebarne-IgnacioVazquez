"""Experimentos de búsqueda adversarial (C08–C11).

Uso, desde ``ConnectFour/``:
    poetry run python experimentos_busqueda.py CNT-004 [--posiciones 60] [--id CNT-004-r1]

Si la carpeta de salida ya existe, el comando falla sin escribir nada.

CNT-004 compara MiniMax con y sin poda Alpha-Beta sobre las mismas posiciones,
profundidades, órdenes de columnas y funciones de evaluación.
"""
import argparse
import random
import statistics
import time
from pathlib import Path

from agentes_base import AgenteAleatorio
from arena import jugar_partida
from busqueda import ORDENES, Buscador, jugador_en_turno
from experimentos_heuristicas import posiciones_de_partida
from heuristicas import FuncionEvaluacion
from registro import CARPETA_EXPERIMENTOS, borrar_si_falla, guardar_corrida, reservar_carpeta

# Evaluaciones usadas para medir la poda: la del ejemplo del curso y una
# combinación con los dos términos más informativos según CNT-003.
EVALUACIONES_CNT_004 = {
    "lineas_posibles": FuncionEvaluacion({"lineas_posibles": 1}, nombre="lineas_posibles"),
    "combinada": FuncionEvaluacion(
        {"lineas_posibles": 1, "lineas_de_3": 5, "centro": 2}, nombre="combinada"),
}


def muestrear_posiciones(cantidad, semilla=0):
    """Una posición no final por partida aleatoria, en una jugada elegida al azar.

    Las partidas son ``AgenteAleatorio(s)`` contra ``AgenteAleatorio(10000 + s)``,
    las mismas de CNT-003. Devuelve ``(partida, jugada, tablero)``.
    """
    rng, muestra, s = random.Random(semilla), [], 0
    while len(muestra) < cantidad:
        jugadas = jugar_partida(AgenteAleatorio(s), AgenteAleatorio(10_000 + s)).jugadas
        candidatas = list(posiciones_de_partida(jugadas))
        if candidatas:
            numero, tablero = rng.choice(candidatas)
            muestra.append((s, numero, tablero))
        s += 1
    return muestra


def medir(tablero, evaluacion, algoritmo, orden, profundidad):
    buscador = Buscador(evaluacion, jugador_en_turno(tablero), ORDENES[orden])
    inicio = time.perf_counter()
    accion, valor, _ = buscador.decidir(tablero, profundidad, algoritmo)
    return accion, valor, buscador.estadisticas, time.perf_counter() - inicio


def cnt_004(posiciones, profundidades_minimax, profundidades_alfabeta):
    muestra = muestrear_posiciones(posiciones)
    filas = []
    for indice, (partida, jugada, tablero) in enumerate(muestra):
        for nombre_eval, evaluacion in EVALUACIONES_CNT_004.items():
            for orden in ORDENES:
                referencia = {}
                for algoritmo, profundidades in (("minimax", profundidades_minimax),
                                                 ("alfabeta", profundidades_alfabeta)):
                    for d in profundidades:
                        accion, valor, est, segundos = medir(tablero, evaluacion, algoritmo, orden, d)
                        if algoritmo == "minimax":
                            referencia[d] = (accion, valor, est.nodos)
                        ref = referencia.get(d)
                        filas.append({
                            "posicion": indice, "partida": partida, "jugada": jugada,
                            "evaluacion": nombre_eval, "orden": orden, "algoritmo": algoritmo,
                            "profundidad": d, "accion": accion, "valor": valor,
                            "nodos": est.nodos, "hojas": est.hojas, "segundos": round(segundos, 6),
                            "coincide_accion": None if ref is None else accion == ref[0],
                            "coincide_valor": None if ref is None else valor == ref[1],
                            "fraccion_nodos_vs_minimax": None if ref is None else round(est.nodos / ref[2], 6),
                        })

    resumen = {"posiciones": len(muestra), "grupos": []}
    claves = dict.fromkeys((f["evaluacion"], f["orden"], f["algoritmo"], f["profundidad"]) for f in filas)
    for ev, orden, alg, d in claves:
        g = [f for f in filas if (f["evaluacion"], f["orden"], f["algoritmo"], f["profundidad"]) == (ev, orden, alg, d)]
        comparables = [f for f in g if f["coincide_accion"] is not None]
        nodos = [f["nodos"] for f in g]
        resumen["grupos"].append({
            "evaluacion": ev, "orden": orden, "algoritmo": alg, "profundidad": d,
            "nodos_media": round(statistics.fmean(nodos), 1),
            "nodos_mediana": statistics.median(nodos),
            "nodos_max": max(nodos),
            "factor_ramificacion_efectivo": round(statistics.fmean(nodos) ** (1 / d), 3),
            "segundos_media": round(statistics.fmean(f["segundos"] for f in g), 5),
            "segundos_max": round(max(f["segundos"] for f in g), 5),
            "comparadas_con_minimax": len(comparables),
            "coincide_accion": sum(f["coincide_accion"] for f in comparables),
            "coincide_valor": sum(f["coincide_valor"] for f in comparables),
            "fraccion_nodos_vs_minimax_media": (
                round(statistics.fmean(f["fraccion_nodos_vs_minimax"] for f in comparables), 4)
                if comparables else None),
        })

    configuracion = {
        "pregunta": (
            "¿Cuántos nodos y cuánto tiempo ahorra la poda Alpha-Beta frente a MiniMax, "
            "según la profundidad y el orden de columnas? ¿Conserva valor y jugada?"
        ),
        "posiciones": (
            f"{posiciones} posiciones no finales, una por partida AgenteAleatorio(s) contra "
            "AgenteAleatorio(10000 + s), en una jugada elegida con random.Random(0)"
        ),
        "evaluaciones": {n: dict(e.pesos) for n, e in EVALUACIONES_CNT_004.items()},
        "ordenes": {n: list(o) for n, o in ORDENES.items()},
        "profundidades_minimax": list(profundidades_minimax),
        "profundidades_alfabeta": list(profundidades_alfabeta),
        "jugador_max": "el que mueve en cada posición",
    }
    return configuracion, filas, resumen


def lista_de_enteros(texto):
    return [int(x) for x in texto.split(",")]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("experimento", choices=["CNT-004"])
    parser.add_argument("--posiciones", type=int, default=60)
    parser.add_argument("--profundidades-minimax", type=lista_de_enteros, default=[1, 2, 3, 4, 5])
    parser.add_argument("--profundidades-alfabeta", type=lista_de_enteros, default=[1, 2, 3, 4, 5, 6, 7])
    parser.add_argument("--id", dest="id_salida",
                        help="carpeta de salida (por defecto, el ID del experimento)")
    parser.add_argument("--carpeta-base", type=Path, default=CARPETA_EXPERIMENTOS)
    args = parser.parse_args()
    if args.posiciones < 1:
        parser.error("--posiciones debe ser al menos 1.")

    id_salida = args.id_salida or args.experimento
    try:
        reservada = reservar_carpeta(id_salida, args.carpeta_base)
    except FileExistsError:
        parser.error(f"Ya existe {args.carpeta_base / id_salida}; elegí otro --id.")

    with borrar_si_falla(reservada):
        inicio = time.perf_counter()
        configuracion, filas, resumen = cnt_004(
            args.posiciones, args.profundidades_minimax, args.profundidades_alfabeta)
        resumen["duracion_total_s"] = round(time.perf_counter() - inicio, 1)
        carpeta = guardar_corrida(id_salida, configuracion, filas, resumen, carpeta_base=args.carpeta_base)

    print(f"{id_salida}: {len(filas)} mediciones en {resumen['duracion_total_s']} s -> {carpeta}")
    for g in resumen["grupos"]:
        print(f"  {g['evaluacion']:15} {g['orden']:7} {g['algoritmo']:8} d={g['profundidad']}  "
              f"nodos={g['nodos_media']:>10}  b*={g['factor_ramificacion_efectivo']:<6} "
              f"t={g['segundos_media']:<8} frac={g['fraccion_nodos_vs_minimax_media']}  "
              f"coinciden={g['coincide_accion']}/{g['comparadas_con_minimax']}")


if __name__ == "__main__":
    main()
