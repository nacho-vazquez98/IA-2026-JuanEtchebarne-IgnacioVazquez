"""Experimentos de búsqueda adversarial (C08–C11).

Uso, desde ``ConnectFour/``:
    poetry run python experimentos_busqueda.py CNT-004 [--posiciones 60] [--id CNT-004-r1]
    poetry run python experimentos_busqueda.py CNT-005 | ... | CNT-012 [--largo-apertura 2]
    poetry run python experimentos_busqueda.py capturas CNT-007 [CNT-008 ...]
    poetry run python experimentos_busqueda.py aperturas CNT-011

Si la carpeta de salida ya existe, el comando falla sin escribir nada.

CNT-004 compara MiniMax con y sin poda Alpha-Beta sobre las mismas posiciones,
profundidades, órdenes de columnas y funciones de evaluación.
"""
import argparse
import csv
import hashlib
import itertools
import json
import random
import statistics
import sys
import time
from pathlib import Path

from agentes_base import AgenteAleatorio
from arena import aperturas, jugar_contra_stratego, jugar_partida
from board import Board
from busqueda import ORDENES, AgenteBusqueda, Buscador, jugador_en_turno, modelo_epsilon_greedy
from experimentos_base import fila_partida, resumir
from experimentos_heuristicas import posiciones_de_partida
from heuristicas import COTAS, TERMINOS, UTILIDAD_VICTORIA, FuncionEvaluacion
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


def torneo_contra_stratego(experimento, variantes, largo_apertura):
    """Juega cada variante contra el Stratego oficial en todas las aperturas de ``largo_apertura``.

    ``variantes`` mapea nombre -> función sin argumentos que crea un agente nuevo
    (uno por partida, para que las estadísticas no se mezclen).
    """
    filas = []
    for variante, crear in variantes.items():
        for indice, apertura in enumerate(aperturas(largo_apertura)):
            agente = crear()
            resultado = jugar_contra_stratego(agente, apertura=apertura)
            fila = fila_partida(experimento, variante, indice, None, 1, resultado)
            fila["apertura"] = " ".join(map(str, apertura))
            fila["decisiones"] = agente.decisiones
            fila["nodos_por_decision"] = round(agente.acumuladas.nodos / max(agente.decisiones, 1), 1)
            filas.append(fila)
    return filas


def resumir_torneo(filas):
    resumen = resumir(filas)
    for variante, datos in resumen.items():
        grupo = [f for f in filas if f["variante"] == variante]
        datos["nodos_por_decision_media"] = round(statistics.fmean(f["nodos_por_decision"] for f in grupo), 1)
        datos["tiempo_max_por_jugada_s"] = max(f["tiempo_max_s"] for f in grupo)
        datos["aperturas_perdidas"] = [f["apertura"] for f in grupo if f["desenlace"] == "derrota"]
    return resumen


def agente(pesos, profundidad=4, algoritmo="alfabeta", orden="centro", **kwargs):
    nombre = "+".join(f"{w}*{t}" for t, w in pesos.items())
    evaluacion = FuncionEvaluacion(pesos, nombre=nombre)
    return lambda: AgenteBusqueda(evaluacion, profundidad, algoritmo, orden, **kwargs)


VARIANTES_ITERACION_1 = {
    "H0_lineas_posibles": {"lineas_posibles": 1},
    "H1_lineas_de_3": {"lineas_de_3": 1},
    "H2_centro": {"centro": 1},
    "H3_capturas": {"capturas": 1},
    "H4_lp1_l3_5_c2": {"lineas_posibles": 1, "lineas_de_3": 5, "centro": 2},
    "H5_lp1_l3_5_c2_cap2": {"lineas_posibles": 1, "lineas_de_3": 5, "centro": 2, "capturas": 2},
}


def cnt_005(largo_apertura):
    """C09, iteración 1: cada término de evaluación por separado y dos combinaciones."""
    variantes = {n: agente(p) for n, p in VARIANTES_ITERACION_1.items()}
    filas = torneo_contra_stratego("CNT-005", variantes, largo_apertura)
    configuracion = {
        "pregunta": (
            "Con Alpha-Beta a la misma profundidad que Stratego (4), ¿qué términos de "
            "evaluación, solos o combinados, ganan más partidas contra el Stratego oficial?"
        ),
        "agente": "AgenteBusqueda(alfabeta, profundidad 4, orden centro) como jugador 1",
        "rival": "load_enemy_agent() = Stratego(2, 4) como jugador 2",
        "aperturas": f"arena.aperturas({largo_apertura}): {7 ** largo_apertura} partidas por variante",
        "variantes": list(variantes),
    }
    return configuracion, filas, {"variantes": resumir_torneo(filas)}


def cnt_006(largo_apertura):
    """C09, iteración 2: las variantes de CNT-005 con la utilidad ajustada por distancia."""
    variantes = {n: agente(p, preferir_rapidez=True) for n, p in VARIANTES_ITERACION_1.items()}
    filas = torneo_contra_stratego("CNT-006", variantes, largo_apertura)
    configuracion = {
        "pregunta": (
            "En CNT-005 las derrotas se debieron a que, ante una derrota forzada dentro del "
            "horizonte, todas las jugadas valían -utilidad y se elegía la primera del orden. "
            "¿Desaparecen si la utilidad prefiere ganar antes y perder después?"
        ),
        "agente": ("AgenteBusqueda(alfabeta, profundidad 4, orden centro, preferir_rapidez=True) "
                   "como jugador 1"),
        "rival": "load_enemy_agent() = Stratego(2, 4) como jugador 2",
        "aperturas": f"arena.aperturas({largo_apertura}): {7 ** largo_apertura} partidas por variante",
        "variantes": list(variantes),
        "unico_cambio_respecto_de": "CNT-005",
    }
    return configuracion, filas, {"variantes": resumir_torneo(filas)}


def cnt_007(largo_apertura):
    """C09, iteración 3: menos profundidad para que la evaluación pese más."""
    variantes = {
        f"d{d}_{n}": agente(p, profundidad=d, preferir_rapidez=True)
        for d in (1, 2, 3) for n, p in VARIANTES_ITERACION_1.items()
    }
    filas = torneo_contra_stratego("CNT-007", variantes, largo_apertura)
    configuracion = {
        "pregunta": (
            "CNT-005 y CNT-006 tienen efecto techo a profundidad 4. Con menos búsqueda, "
            "¿qué heurísticas se distinguen contra el Stratego oficial?"
        ),
        "agente": ("AgenteBusqueda(alfabeta, profundidad 1, 2 o 3, orden centro, "
                   "preferir_rapidez=True) como jugador 1"),
        "rival": "load_enemy_agent() = Stratego(2, 4) como jugador 2",
        "aperturas": f"arena.aperturas({largo_apertura}): {7 ** largo_apertura} partidas por variante",
        "variantes": list(variantes),
    }
    return configuracion, filas, {"variantes": resumir_torneo(filas)}


VARIANTES_ITERACION_4 = {
    "W0_lp1_l3_5_c2_cap2": {"lineas_posibles": 1, "lineas_de_3": 5, "centro": 2, "capturas": 2},
    "W1_lp1_l3_5_c2_cap5": {"lineas_posibles": 1, "lineas_de_3": 5, "centro": 2, "capturas": 5},
    "W2_lp1_l3_5_c2_cap10": {"lineas_posibles": 1, "lineas_de_3": 5, "centro": 2, "capturas": 10},
    "W3_lp1_l3_5_cap5": {"lineas_posibles": 1, "lineas_de_3": 5, "capturas": 5},
    "W4_l3_5_cap5": {"lineas_de_3": 5, "capturas": 5},
    "W5_l3_1_cap1": {"lineas_de_3": 1, "capturas": 1},
}


def cnt_008(largo_apertura):
    """C09, iteración 4: más peso a capturas y menos a centro."""
    variantes = {
        f"d{d}_{n}": agente(p, profundidad=d, preferir_rapidez=True)
        for d in (1, 2, 3) for n, p in VARIANTES_ITERACION_4.items()
    }
    filas = torneo_contra_stratego("CNT-008", variantes, largo_apertura)
    configuracion = {
        "pregunta": (
            "En CNT-007 el 84 % de las derrotas termina con una captura de Stratego y "
            "capturas sola es la mejor a profundidad 1. ¿Mejora la combinación si se sube "
            "el peso de capturas y se quita centro?"
        ),
        "agente": ("AgenteBusqueda(alfabeta, profundidad 1, 2 o 3, orden centro, "
                   "preferir_rapidez=True) como jugador 1"),
        "rival": "load_enemy_agent() = Stratego(2, 4) como jugador 2",
        "aperturas": f"arena.aperturas({largo_apertura}): {7 ** largo_apertura} partidas por variante",
        "variantes": {n: p for n, p in VARIANTES_ITERACION_4.items()},
        "referencia": "W0 = H5 de CNT-007",
    }
    return configuracion, filas, {"variantes": resumir_torneo(filas)}


def cnt_009(largo_apertura):
    """C11, iteración 1: ExpectiMax con oponente uniforme contra Alpha-Beta."""
    pesos = {"W2": VARIANTES_ITERACION_4["W2_lp1_l3_5_c2_cap10"],
             "W4": VARIANTES_ITERACION_4["W4_l3_5_cap5"]}
    variantes = {
        f"{algoritmo}_d{d}_{n}": agente(p, profundidad=d, algoritmo=algoritmo, preferir_rapidez=True)
        for n, p in pesos.items() for d in (2, 3, 4) for algoritmo in ("alfabeta", "expectimax")
    }
    filas = torneo_contra_stratego("CNT-009", variantes, largo_apertura)
    configuracion = {
        "pregunta": (
            "Con las mejores evaluaciones de CNT-008, ¿ExpectiMax con π_oponente uniforme "
            "gana más o menos que Alpha-Beta contra el Stratego oficial, y a qué costo?"
        ),
        "agente": "AgenteBusqueda(alfabeta o expectimax, profundidad 2-4, orden centro, preferir_rapidez=True)",
        "modelo_oponente": "uniforme sobre las columnas legales",
        "rival": "load_enemy_agent() = Stratego(2, 4) como jugador 2",
        "aperturas": f"arena.aperturas({largo_apertura}): {7 ** largo_apertura} partidas por variante",
        "pesos": pesos,
        "nota": "a profundidad 1 ExpectiMax y Alpha-Beta son idénticos (no hay nodos del oponente)",
    }
    return configuracion, filas, {"variantes": resumir_torneo(filas)}


def cnt_010(largo_apertura):
    """C11, iteración 2: ExpectiMax con π_oponente ε-greedy a un paso."""
    pesos = VARIANTES_ITERACION_4["W4_l3_5_cap5"]
    evaluacion = FuncionEvaluacion(pesos, nombre="W4")
    variantes = {}
    for epsilon in (0.5, 0.2, 0.0):
        for d in (2, 3, 4):
            modelo = modelo_epsilon_greedy(evaluacion, epsilon)
            variantes[f"expectimax_d{d}_W4_eps{epsilon}"] = (
                lambda d=d, modelo=modelo: AgenteBusqueda(
                    evaluacion, d, "expectimax", "centro", modelo_oponente=modelo, preferir_rapidez=True))
    filas = torneo_contra_stratego("CNT-010", variantes, largo_apertura)
    configuracion = {
        "pregunta": (
            "En CNT-009 ExpectiMax uniforme pierde por elegir jugadas con alto valor esperado "
            "que el rival puede refutar. ¿Mejora si π_oponente concentra probabilidad en la "
            "respuesta que más nos perjudica?"
        ),
        "agente": "AgenteBusqueda(expectimax, profundidad 2-4, orden centro, preferir_rapidez=True)",
        "modelo_oponente": ("modelo_epsilon_greedy(W4, ε): 1-ε en la respuesta que minimiza W4 "
                            "a un paso y ε uniforme; ε = 1 es CNT-009"),
        "rival": "load_enemy_agent() = Stratego(2, 4) como jugador 2",
        "aperturas": f"arena.aperturas({largo_apertura}): {7 ** largo_apertura} partidas por variante",
        "pesos": pesos,
        "referencia": "CNT-009, expectimax_d*_W4 (ε = 1) y alfabeta_d*_W4",
    }
    return configuracion, filas, {"variantes": resumir_torneo(filas)}


def cnt_011(largo_apertura):
    """C11 y C12: confirmación de los finalistas con más aperturas."""
    w2 = FuncionEvaluacion(VARIANTES_ITERACION_4["W2_lp1_l3_5_c2_cap10"], nombre="W2")
    w4 = FuncionEvaluacion(VARIANTES_ITERACION_4["W4_l3_5_cap5"], nombre="W4")
    modelo = modelo_epsilon_greedy(w4, 0.5)
    variantes = {
        "alfabeta_d4_W4": lambda: AgenteBusqueda(w4, 4, "alfabeta", "centro", preferir_rapidez=True),
        "alfabeta_d4_W2": lambda: AgenteBusqueda(w2, 4, "alfabeta", "centro", preferir_rapidez=True),
        "expectimax_d3_W4_eps0.5": lambda: AgenteBusqueda(
            w4, 3, "expectimax", "centro", modelo_oponente=modelo, preferir_rapidez=True),
    }
    filas = torneo_contra_stratego("CNT-011", variantes, largo_apertura)
    configuracion = {
        "pregunta": (
            "¿Se sostienen los resultados de los finalistas de CNT-008 a CNT-010 con más "
            "partidas (todas las aperturas de 3 jugadas)?"
        ),
        "variantes": {
            "alfabeta_d4_W4": "Alpha-Beta, profundidad 4 (la de Stratego), W4",
            "alfabeta_d4_W2": "Alpha-Beta, profundidad 4, W2",
            "expectimax_d3_W4_eps0.5": "ExpectiMax, profundidad 3, W4, π ε-greedy con ε = 0,5",
        },
        "comun": "orden centro, preferir_rapidez=True, jugador 1",
        "rival": "load_enemy_agent() = Stratego(2, 4) como jugador 2",
        "aperturas": f"arena.aperturas({largo_apertura}): {7 ** largo_apertura} partidas por variante",
    }
    return configuracion, filas, {"variantes": resumir_torneo(filas)}


ABREVIATURAS = {"lineas_posibles": "lp", "lineas_de_2": "l2", "lineas_de_3": "l3",
                "centro": "c", "capturas": "cap"}
# Cada término normalizado aporta como máximo ESCALA_CNT_012 en valor absoluto, así
# ningún término domina por tener una cota mayor y la suma (≤ 5000) nunca se acerca
# a la utilidad de una victoria.
ESCALA_CNT_012 = 1000
PROFUNDIDADES_CNT_012 = (1, 2, 3)


def combinaciones_de_terminos():
    """Los 31 subconjuntos no vacíos de ``TERMINOS``, de menor a mayor tamaño."""
    terminos = list(TERMINOS)
    return [c for k in range(1, len(terminos) + 1) for c in itertools.combinations(terminos, k)]


def pesos_normalizados(terminos):
    """``wᵢ = ESCALA_CNT_012 / cota(fᵢ)``: todos los términos con el mismo alcance."""
    return {t: ESCALA_CNT_012 / COTAS[t] for t in terminos}


def nombre_combinacion(terminos):
    return "+".join(ABREVIATURAS[t] for t in terminos)


def efectos_de_terminos(variantes, profundidades):
    """Análisis factorial de CNT-012 a partir de ``resumir_torneo``.

    Para cada profundidad y término compara la tasa de victoria media de las 16
    combinaciones que lo incluyen con la de las 15 que no lo incluyen. También
    agrupa por cantidad de términos y ordena las combinaciones por victorias.
    """
    combinaciones = combinaciones_de_terminos()
    resultado = {}
    for d in profundidades:
        tasa = {c: variantes[f"d{d}_{nombre_combinacion(c)}"]["tasa_victoria"] for c in combinaciones}
        efectos = {}
        for t in TERMINOS:
            con = statistics.fmean(v for c, v in tasa.items() if t in c)
            sin = statistics.fmean(v for c, v in tasa.items() if t not in c)
            efectos[t] = {"con": round(con, 4), "sin": round(sin, 4), "diferencia": round(con - sin, 4)}
        por_tamano = {
            k: round(statistics.fmean(v for c, v in tasa.items() if len(c) == k), 4)
            for k in range(1, len(TERMINOS) + 1)
        }
        ranking = sorted(combinaciones, key=lambda c: (-tasa[c], len(c)))
        resultado[f"d{d}"] = {
            "efecto_principal": efectos,
            "tasa_media_por_cantidad_de_terminos": por_tamano,
            "ranking": [{"combinacion": nombre_combinacion(c), "tasa_victoria": tasa[c]} for c in ranking],
        }
    return resultado


def cnt_012(largo_apertura):
    """C09, diseño factorial: todas las combinaciones de términos, solos y combinados."""
    variantes = {
        f"d{d}_{nombre_combinacion(c)}": agente(pesos_normalizados(c), profundidad=d, preferir_rapidez=True)
        for d in PROFUNDIDADES_CNT_012 for c in combinaciones_de_terminos()
    }
    filas = torneo_contra_stratego("CNT-012", variantes, largo_apertura)
    resumen = resumir_torneo(filas)
    configuracion = {
        "pregunta": (
            "Las iteraciones CNT-005 a CNT-008 probaron combinaciones elegidas a mano. "
            "Probando cada término solo y todas sus combinaciones con pesos normalizados, "
            "¿qué términos aportan victorias contra Stratego, solos y combinados?"
        ),
        "agente": ("AgenteBusqueda(alfabeta, profundidad 1, 2 o 3, orden centro, "
                   "preferir_rapidez=True) como jugador 1"),
        "rival": "load_enemy_agent() = Stratego(2, 4) como jugador 2",
        "aperturas": f"arena.aperturas({largo_apertura}): {7 ** largo_apertura} partidas por variante",
        "pesos": f"w_i = {ESCALA_CNT_012} / cota(f_i), con cotas {COTAS}",
        "abreviaturas": ABREVIATURAS,
        "combinaciones": [nombre_combinacion(c) for c in combinaciones_de_terminos()],
        "profundidades": list(PROFUNDIDADES_CNT_012),
    }
    return configuracion, filas, {
        "variantes": resumen,
        "factorial": efectos_de_terminos(resumen, PROFUNDIDADES_CNT_012),
    }


FINALISTAS_CNT_013 = (("lineas_de_3", "capturas"),
                      ("lineas_de_2", "lineas_de_3", "capturas"),
                      ("lineas_de_2", "capturas"))


def cnt_013(largo_apertura):
    """C09 y C12: confirmación de las mejores combinaciones de CNT-012 a profundidad 4."""
    variantes = {
        f"alfabeta_d4_{nombre_combinacion(c)}": agente(pesos_normalizados(c), profundidad=4,
                                                        preferir_rapidez=True)
        for c in FINALISTAS_CNT_013
    }
    filas = torneo_contra_stratego("CNT-013", variantes, largo_apertura)
    configuracion = {
        "pregunta": (
            "Las combinaciones l3+cap, l2+l3+cap y l2+cap fueron las mejores de CNT-012 a "
            "profundidad 2 y 3, pero con 49 partidas no se distinguen. Con la profundidad de "
            "entrega (4) y todas las aperturas de 3 jugadas, ¿alguna supera a W4 de CNT-011?"
        ),
        "agente": "AgenteBusqueda(alfabeta, profundidad 4, orden centro, preferir_rapidez=True) como jugador 1",
        "rival": "load_enemy_agent() = Stratego(2, 4) como jugador 2",
        "aperturas": f"arena.aperturas({largo_apertura}): {7 ** largo_apertura} partidas por variante",
        "pesos": {nombre_combinacion(c): pesos_normalizados(c) for c in FINALISTAS_CNT_013},
        "referencia": "CNT-011 alfabeta_d4_W4 (5·l3 + 5·cap), mismas aperturas y mismo rival",
    }
    return configuracion, filas, {"variantes": resumir_torneo(filas)}


EXPERIMENTOS_TORNEO = {"CNT-005": cnt_005, "CNT-006": cnt_006, "CNT-007": cnt_007, "CNT-008": cnt_008,
                       "CNT-009": cnt_009, "CNT-010": cnt_010, "CNT-011": cnt_011, "CNT-012": cnt_012,
                       "CNT-013": cnt_013}


def capturas_por_jugada(jugadas):
    """Reproduce una partida y devuelve, por jugada, ``(jugador, fichas_capturadas)``."""
    tablero, jugador, salida = Board(6, 7), 1, []
    for columna in jugadas:
        antes = tablero[:].copy()
        tablero.add_tile(columna, jugador)
        cambiadas = int(((antes != 0) & (antes != tablero[:])).sum())
        salida.append((jugador, cambiadas))
        jugador = 2 if jugador == 1 else 1
    return salida


def ganador_sin_capturas_en_la_ultima_jugada(jugadas):
    """Ganador que habría si la última jugada colocara la ficha sin capturar nada.

    ``Board.occupy_space`` calcula el ganador al colocar la ficha y recién
    después aplica las capturas. Si el ganador no cambia al deshabilitarlas en
    la última jugada, la partida ya estaba ganada por la ficha colocada y la
    captura de esa jugada no fue la causa.
    """
    tablero, jugador = Board(6, 7), 1
    for columna in jugadas[:-1]:
        tablero.add_tile(columna, jugador)
        jugador = 2 if jugador == 1 else 1
    tablero._add_connectedd_tiles = lambda celda: None  # solo en esta copia local
    tablero.add_tile(jugadas[-1], jugador)
    return int(tablero.winner)


def analizar_capturas(carpeta):
    """Cuenta, por variante, capturas por partida y su papel en el desenlace.

    Distingue dos métricas para la última jugada de cada partida decidida:

    - ``*_con_captura_en_ultima_jugada``: la jugada que terminó la partida
      convirtió al menos una ficha;
    - ``*_causadas_por_captura``: además, sin esa captura no habría ganador
      (la victoria la produjo la conversión, no la ficha colocada).

    Lee ``partidas.csv`` de una corrida contra Stratego (agente = jugador 1) y
    escribe ``analisis_capturas.json`` en la misma carpeta.
    """
    with open(Path(carpeta) / "partidas.csv", encoding="utf-8") as archivo:
        filas = list(csv.DictReader(archivo))
    resumen = {}
    for fila in filas:
        r = resumen.setdefault(fila["variante"], {
            "partidas": 0,
            "derrotas": 0, "derrotas_con_captura_en_ultima_jugada": 0, "derrotas_causadas_por_captura": 0,
            "victorias": 0, "victorias_con_captura_en_ultima_jugada": 0, "victorias_causadas_por_captura": 0,
            "capturas_agente": 0, "capturas_stratego": 0,
        })
        jugadas = [int(c) for c in fila["secuencia"].split()]
        capturas = capturas_por_jugada(jugadas)
        con_captura = capturas[-1][1] > 0
        causada = con_captura and ganador_sin_capturas_en_la_ultima_jugada(jugadas) != int(fila["ganador"])
        r["partidas"] += 1
        r["capturas_agente"] += sum(n for j, n in capturas if j == 1)
        r["capturas_stratego"] += sum(n for j, n in capturas if j == 2)
        for desenlace, clave in (("derrota", "derrotas"), ("victoria", "victorias")):
            if fila["desenlace"] == desenlace:
                r[clave] += 1
                r[f"{clave}_con_captura_en_ultima_jugada"] += con_captura
                r[f"{clave}_causadas_por_captura"] += causada
    for r in resumen.values():
        r["capturas_agente_por_partida"] = round(r.pop("capturas_agente") / r["partidas"], 3)
        r["capturas_stratego_por_partida"] = round(r.pop("capturas_stratego") / r["partidas"], 3)
    (Path(carpeta) / "analisis_capturas.json").write_text(
        json.dumps(resumen, indent=2, ensure_ascii=False), encoding="utf-8")
    return resumen


def huella_aperturas(aperturas):
    """SHA-256 del conjunto de aperturas (sin importar el orden ni las repeticiones)."""
    return hashlib.sha256("\n".join(sorted(set(aperturas))).encode("utf-8")).hexdigest()


def clasificar_aperturas(carpeta, profundidad=8, reutilizar=True):
    """Separa las aperturas con derrota forzada detectada y las derrotas evitables contra Stratego.

    Desde la posición posterior a cada apertura se calcula con Alpha-Beta (W4,
    ``preferir_rapidez``) el valor para el jugador 1 a ``profundidad`` jugadas.
    Un valor ``<= -UTILIDAD_VICTORIA`` significa que **un rival perfecto** puede
    forzar la victoria dentro de ese horizonte. Stratego no es perfecto: una
    apertura así puede ganarse igual, y entonces perderla también es un error
    evitable contra este rival. Por eso se informa aparte, para cada variante,
    cuántas derrotas ocurrieron en aperturas que **otra variante ganó**.

    Si ``analisis_aperturas.json`` ya existe, ``reutilizar`` es verdadero y
    coinciden la profundidad y la huella del **conjunto** de aperturas de la
    corrida, se reutiliza la clasificación (la búsqueda a profundidad 8 tarda
    unos minutos). Un archivo sin huella (formato anterior) se recalcula.
    Escribe el mismo archivo.
    """
    carpeta = Path(carpeta)
    with open(carpeta / "partidas.csv", encoding="utf-8") as archivo:
        filas = list(csv.DictReader(archivo))
    aperturas_corrida = list(dict.fromkeys(f["apertura"] for f in filas))
    previo = carpeta / "analisis_aperturas.json"
    huella = huella_aperturas(aperturas_corrida)
    anterior = json.loads(previo.read_text(encoding="utf-8")) if reutilizar and previo.exists() else {}
    if anterior.get("profundidad") == profundidad and anterior.get("huella_aperturas") == huella:
        lista = set(anterior["aperturas_con_derrota_forzada_detectada"])
        forzadas = {a: a in lista for a in aperturas_corrida}
    else:
        evaluacion = FuncionEvaluacion(VARIANTES_ITERACION_4["W4_l3_5_cap5"], nombre="W4")
        forzadas = {}
        for apertura in aperturas_corrida:
            tablero, jugador = Board(6, 7), 1
            for columna in map(int, apertura.split()):
                tablero.add_tile(columna, jugador)
                jugador = 2 if jugador == 1 else 1
            buscador = Buscador(evaluacion, 1, ORDENES["centro"], preferir_rapidez=True)
            forzadas[apertura] = buscador.alfabeta(tablero, profundidad, jugador) <= -UTILIDAD_VICTORIA

    ganadas_por_alguna = {f["apertura"] for f in filas if f["desenlace"] == "victoria"}
    resumen = {
        "profundidad": profundidad,
        "aperturas": len(forzadas),
        "huella_aperturas": huella,
        "criterio": ("derrota forzada detectada: un rival perfecto gana dentro de "
                     f"{profundidad} jugadas desde la posición posterior a la apertura"),
        "aperturas_con_derrota_forzada_detectada": sorted(a for a, f in forzadas.items() if f),
        "variantes": {},
    }
    for variante in dict.fromkeys(f["variante"] for f in filas):
        grupo = [f for f in filas if f["variante"] == variante]
        sin_forzada = [f for f in grupo if not forzadas[f["apertura"]]]
        con_forzada = [f for f in grupo if forzadas[f["apertura"]]]
        resumen["variantes"][variante] = {
            "derrotas": sum(f["desenlace"] == "derrota" for f in grupo),
            "partidas_con_derrota_forzada_detectada": len(con_forzada),
            "victorias_con_derrota_forzada_detectada": sum(f["desenlace"] == "victoria" for f in con_forzada),
            "derrotas_con_derrota_forzada_detectada": sum(f["desenlace"] == "derrota" for f in con_forzada),
            "partidas_sin_derrota_forzada_detectada": len(sin_forzada),
            "victorias_sin_derrota_forzada_detectada": sum(f["desenlace"] == "victoria" for f in sin_forzada),
            "derrotas_sin_derrota_forzada_detectada": [
                f["apertura"] for f in sin_forzada if f["desenlace"] == "derrota"],
            "derrotas_en_aperturas_que_otra_variante_gano": [
                f["apertura"] for f in grupo
                if f["desenlace"] == "derrota" and f["apertura"] in ganadas_por_alguna],
        }
    previo.write_text(json.dumps(resumen, indent=2, ensure_ascii=False), encoding="utf-8")
    return resumen


def lista_de_enteros(texto):
    return [int(x) for x in texto.split(",")]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("experimento", choices=["CNT-004", *EXPERIMENTOS_TORNEO])
    parser.add_argument("--posiciones", type=int, default=60, help="CNT-004")
    parser.add_argument("--profundidades-minimax", type=lista_de_enteros, default=[1, 2, 3, 4, 5],
                        help="CNT-004")
    parser.add_argument("--profundidades-alfabeta", type=lista_de_enteros,
                        default=[1, 2, 3, 4, 5, 6, 7], help="CNT-004")
    parser.add_argument("--largo-apertura", type=int, default=2,
                        help="partidas contra Stratego: jugadas forzadas al inicio")
    parser.add_argument("--id", dest="id_salida",
                        help="carpeta de salida (por defecto, el ID del experimento)")
    parser.add_argument("--carpeta-base", type=Path, default=CARPETA_EXPERIMENTOS)
    if len(sys.argv) > 2 and sys.argv[1] == "aperturas":
        resumen = clasificar_aperturas(CARPETA_EXPERIMENTOS / sys.argv[2])
        print(json.dumps(resumen, indent=1, ensure_ascii=False))
        return
    if len(sys.argv) > 2 and sys.argv[1] == "capturas":
        for id_corrida in sys.argv[2:]:
            for variante, r in analizar_capturas(CARPETA_EXPERIMENTOS / id_corrida).items():
                print(f"{id_corrida} {variante:26} {r}")
        return
    args = parser.parse_args()
    if args.posiciones < 1:
        parser.error("--posiciones debe ser al menos 1.")
    if not 0 <= args.largo_apertura <= 4:
        parser.error("--largo-apertura debe estar entre 0 y 4.")

    id_salida = args.id_salida or args.experimento
    try:
        reservada = reservar_carpeta(id_salida, args.carpeta_base)
    except FileExistsError:
        parser.error(f"Ya existe {args.carpeta_base / id_salida}; elegí otro --id.")

    with borrar_si_falla(reservada):
        inicio = time.perf_counter()
        if args.experimento == "CNT-004":
            configuracion, filas, resumen = cnt_004(
                args.posiciones, args.profundidades_minimax, args.profundidades_alfabeta)
        else:
            configuracion, filas, resumen = EXPERIMENTOS_TORNEO[args.experimento](args.largo_apertura)
        resumen["duracion_total_s"] = round(time.perf_counter() - inicio, 1)
        carpeta = guardar_corrida(id_salida, configuracion, filas, resumen, carpeta_base=args.carpeta_base)

    print(f"{id_salida}: {len(filas)} filas en {resumen['duracion_total_s']} s -> {carpeta}")
    for g in resumen.get("grupos", []):
        print(f"  {g['evaluacion']:15} {g['orden']:7} {g['algoritmo']:8} d={g['profundidad']}  "
              f"nodos={g['nodos_media']:>10}  b*={g['factor_ramificacion_efectivo']:<6} "
              f"t={g['segundos_media']:<8} frac={g['fraccion_nodos_vs_minimax_media']}  "
              f"coinciden={g['coincide_accion']}/{g['comparadas_con_minimax']}")
    for variante, d in resumen.get("variantes", {}).items():
        print(f"  {variante:24} V/E/D={d['victorias']}/{d['empates']}/{d['derrotas']}  "
              f"tasa={d['tasa_victoria']} IC={d['ic95_tasa_victoria']}  jugadas={d['jugadas_promedio']}  "
              f"t={d['tiempo_medio_por_jugada_s']}s  nodos={d['nodos_por_decision_media']}  "
              f"perdidas={d['aperturas_perdidas']}")


if __name__ == "__main__":
    main()
