"""Pruebas de MiniMax, Alpha-Beta y ExpectiMax (C04–C07).

Ejecutar desde ``ConnectFour/``: ``poetry run python -m unittest test_busqueda``.
"""
import random
import unittest

from agentes_base import AgenteAleatorio
from arena import jugar_contra_stratego, jugar_partida
from board import Board
from busqueda import (
    ALGORITMOS, ORDEN_CENTRO, ORDEN_NATURAL, AgenteBusqueda, Buscador, jugador_en_turno, sucesor,
)
from heuristicas import UTILIDAD_VICTORIA, FuncionEvaluacion

EVAL = FuncionEvaluacion({"lineas_posibles": 1, "lineas_de_3": 5, "centro": 2})


def tablero_con(jugadas):
    """Aplica ``(columna, jugador)`` en orden, sin alternar turnos automáticamente."""
    tablero = Board(6, 7)
    for columna, jugador in jugadas:
        tablero.add_tile(columna, jugador)
    return tablero


def tablero_alternado(columnas):
    tablero, jugador = Board(6, 7), 1
    for columna in columnas:
        tablero.add_tile(columna, jugador)
        jugador = 2 if jugador == 1 else 1
    return tablero


def posiciones_aleatorias(cantidad, semilla=0):
    """Estados no finales alcanzados con jugadas aleatorias, de largo variado."""
    rng, posiciones = random.Random(semilla), []
    while len(posiciones) < cantidad:
        tablero, jugador = Board(6, 7), 1
        for _ in range(rng.randint(0, 20)):
            tablero.add_tile(rng.choice(tablero.get_posible_actions()), jugador)
            jugador = 2 if jugador == 1 else 1
            if tablero.is_final():
                break
        if not tablero.is_final():
            posiciones.append(tablero)
    return posiciones


class Turno(unittest.TestCase):
    def test_paridad_de_celdas_ocupadas(self):
        self.assertEqual(jugador_en_turno(Board(6, 7)), 1)
        self.assertEqual(jugador_en_turno(tablero_alternado([3])), 2)
        self.assertEqual(jugador_en_turno(tablero_alternado([3, 3])), 1)

    def test_las_capturas_no_alteran_el_turno(self):
        tablero = tablero_alternado([0, 1, 2])  # el jugador 1 captura la ficha de la columna 1
        self.assertEqual(tablero[5][1], 1)
        self.assertEqual(jugador_en_turno(tablero), 2)

    def test_sucesor_no_modifica_el_original(self):
        tablero = tablero_alternado([3, 2])
        copia = tablero.clone()
        sucesor(tablero, 4, 1)
        self.assertEqual(tablero, copia)


class Decisiones(unittest.TestCase):
    """Tableros conocidos que todos los algoritmos deben resolver."""

    def decisiones(self, tablero, profundidades=(1, 2, 3)):
        jugador = jugador_en_turno(tablero)
        for algoritmo in ALGORITMOS:
            for d in profundidades:
                for orden in (ORDEN_NATURAL, ORDEN_CENTRO):
                    accion, valor, _ = Buscador(EVAL, jugador, orden).decidir(tablero, d, algoritmo)
                    yield (algoritmo, d, orden), accion, valor

    def test_gana_de_inmediato(self):
        # Jugador 1 con tres fichas en la fila inferior (columnas 0-2); juega 1.
        tablero = tablero_con([(0, 1), (4, 2), (1, 1), (4, 2), (2, 1), (5, 2)])
        for caso, accion, valor in self.decisiones(tablero):
            with self.subTest(caso=caso):
                self.assertEqual(accion, 3)
                self.assertEqual(valor, UTILIDAD_VICTORIA)

    def test_gana_mediante_una_captura(self):
        # Regla del simulador: jugar en 3 encierra la ficha rival de la columna 2
        # y forma cinco en línea. Hay 4 celdas ocupadas: le toca al jugador 1.
        tablero = tablero_con([(0, 1), (1, 1), (2, 2), (4, 1)])
        self.assertEqual(jugador_en_turno(tablero), 1)
        for caso, accion, valor in self.decisiones(tablero, profundidades=(1, 2)):
            with self.subTest(caso=caso):
                self.assertEqual(accion, 3)
                self.assertEqual(valor, UTILIDAD_VICTORIA)

    def test_bloquea_la_amenaza_del_oponente(self):
        # El jugador 2 tiene tres en la fila inferior (columnas 4-6) y le toca al 1.
        tablero = tablero_con([(0, 1), (4, 2), (0, 1), (5, 2), (2, 1), (6, 2)])
        self.assertEqual(jugador_en_turno(tablero), 1)
        for caso, accion, _ in self.decisiones(tablero, profundidades=(2, 3)):
            with self.subTest(caso=caso):
                self.assertEqual(accion, 3)

    def test_nunca_elige_una_columna_llena(self):
        tablero = tablero_alternado([3, 3, 3, 3, 3, 3])
        self.assertNotIn(3, tablero.get_posible_actions())
        for caso, accion, _ in self.decisiones(tablero):
            with self.subTest(caso=caso):
                self.assertIn(accion, tablero.get_posible_actions())

    def test_ultima_jugada_disponible(self):
        # Tablero lleno sin cuatro en línea (filas alternadas A/B), con la celda
        # superior de la columna 6 vacía. Hay 41 celdas ocupadas: le toca al 2.
        a, b = [1, 1, 2, 2, 1, 1, 2], [2, 2, 1, 1, 2, 2, 1]
        tablero = Board(6, 7)
        tablero._grid[:] = [a, b, a, b, a, b]
        tablero._grid[0][6] = 0
        tablero._empty_spaces = 1
        self.assertFalse(tablero.is_final())
        self.assertEqual(tablero.get_posible_actions(), [6])
        for caso, accion, _ in self.decisiones(tablero):
            with self.subTest(caso=caso):
                self.assertEqual(accion, 6)

    def test_rechaza_tablero_final_y_profundidad_invalida(self):
        tablero = tablero_con([(0, 1), (4, 2), (1, 1), (4, 2), (2, 1), (5, 2), (3, 1)])
        self.assertTrue(tablero.is_final())
        with self.assertRaises(ValueError):
            Buscador(EVAL, 2).decidir(tablero, 2, "minimax")
        with self.assertRaises(ValueError):
            Buscador(EVAL, 1).decidir(Board(6, 7), 0, "minimax")
        with self.assertRaises(ValueError):
            Buscador(EVAL, 1).decidir(Board(6, 7), 2, "otro")
        for d in (0, -1, 1.5, True):
            with self.subTest(d=d), self.assertRaises(ValueError):
                AgenteBusqueda(EVAL, d)


class LimiteDeProfundidad(unittest.TestCase):
    def test_cantidad_de_nodos_y_hojas_de_minimax_en_tablero_vacio(self):
        for d, nodos in ((1, 1 + 7), (2, 1 + 7 + 49), (3, 1 + 7 + 49 + 343)):
            with self.subTest(d=d):
                buscador = Buscador(EVAL, 1)
                buscador.decidir(Board(6, 7), d, "minimax")
                self.assertEqual(buscador.estadisticas.nodos, nodos)
                self.assertEqual(buscador.estadisticas.hojas, 7 ** d)

    def test_profundidad_1_evalua_cada_sucesor(self):
        tablero = tablero_alternado([3, 2, 3])
        _, _, valores = Buscador(EVAL, 2).decidir(tablero, 1, "minimax")
        for a, v in valores.items():
            self.assertEqual(v, EVAL(sucesor(tablero, a, 2), 2))


class AlphaBeta(unittest.TestCase):
    def test_conserva_valor_y_decision_de_minimax(self):
        for indice, tablero in enumerate(posiciones_aleatorias(25)):
            jugador = jugador_en_turno(tablero)
            for d in (1, 2, 3, 4):
                for orden in (ORDEN_NATURAL, ORDEN_CENTRO):
                    mm, ab = Buscador(EVAL, jugador, orden), Buscador(EVAL, jugador, orden)
                    a_mm, v_mm, _ = mm.decidir(tablero, d, "minimax")
                    a_ab, v_ab, _ = ab.decidir(tablero, d, "alfabeta")
                    with self.subTest(posicion=indice, d=d, orden=orden[0]):
                        self.assertEqual((a_ab, v_ab), (a_mm, v_mm))
                        self.assertLessEqual(ab.estadisticas.nodos, mm.estadisticas.nodos)


class PreferirRapidez(unittest.TestCase):
    """Utilidad ajustada por la distancia a la que se gana o se pierde (CNT-006)."""

    def test_demora_una_derrota_inevitable_en_lugar_de_rendirse(self):
        # Posición de CNT-005 (apertura "1 3"): a profundidad 4 todas las jugadas
        # pierden contra un rival perfecto. Sin ajuste se elige la primera del orden
        # (3) y se pierde enseguida por captura; con ajuste se bloquea en 0.
        tablero = tablero_alternado([1, 3, 3, 2])
        evaluacion = FuncionEvaluacion({"centro": 1})
        sin = Buscador(evaluacion, 1, ORDEN_CENTRO).decidir(tablero, 4, "alfabeta")
        con = Buscador(evaluacion, 1, ORDEN_CENTRO, preferir_rapidez=True).decidir(tablero, 4, "alfabeta")
        self.assertEqual(sin[:2], (3, -UTILIDAD_VICTORIA))
        self.assertEqual(con[0], 0)
        self.assertLess(con[1], -UTILIDAD_VICTORIA)

    def test_prefiere_la_victoria_inmediata(self):
        tablero = tablero_con([(0, 1), (4, 2), (1, 1), (4, 2), (2, 1), (5, 2)])
        for algoritmo in ALGORITMOS:
            with self.subTest(algoritmo=algoritmo):
                accion, valor, _ = Buscador(EVAL, 1, preferir_rapidez=True).decidir(tablero, 3, algoritmo)
                self.assertEqual(accion, 3)
                self.assertEqual(valor, UTILIDAD_VICTORIA + 42)

    def test_valores_ajustados_quedan_fuera_del_rango_de_eval(self):
        self.assertGreater(Buscador._ajustar_por_distancia(UTILIDAD_VICTORIA, 42), UTILIDAD_VICTORIA)
        self.assertLess(Buscador._ajustar_por_distancia(-UTILIDAD_VICTORIA, 42), -UTILIDAD_VICTORIA)
        self.assertGreater(Buscador._ajustar_por_distancia(UTILIDAD_VICTORIA, 1),
                           Buscador._ajustar_por_distancia(UTILIDAD_VICTORIA, 3))
        self.assertLess(Buscador._ajustar_por_distancia(-UTILIDAD_VICTORIA, 1),
                        Buscador._ajustar_por_distancia(-UTILIDAD_VICTORIA, 3))

    def test_alfabeta_conserva_valor_y_decision_con_el_ajuste(self):
        for indice, tablero in enumerate(posiciones_aleatorias(15, semilla=5)):
            jugador = jugador_en_turno(tablero)
            for d in (2, 3, 4):
                mm = Buscador(EVAL, jugador, ORDEN_CENTRO, preferir_rapidez=True).decidir(tablero, d, "minimax")
                ab = Buscador(EVAL, jugador, ORDEN_CENTRO, preferir_rapidez=True).decidir(tablero, d, "alfabeta")
                with self.subTest(posicion=indice, d=d):
                    self.assertEqual(ab[:2], mm[:2])


class ExpectiMax(unittest.TestCase):
    def test_modelo_epsilon_greedy(self):
        from busqueda import modelo_epsilon_greedy, modelo_uniforme
        # El jugador 2 (oponente) puede ganar en la columna 3: el modelo greedy la elige.
        tablero = tablero_con([(4, 2), (0, 1), (5, 2), (0, 1), (6, 2), (1, 1)])
        acciones = tablero.get_posible_actions()
        greedy = modelo_epsilon_greedy(EVAL, 0)(tablero, acciones, 2)
        self.assertEqual(greedy[acciones.index(3)], 1.0)
        mitad = modelo_epsilon_greedy(EVAL, 0.5)(tablero, acciones, 2)
        self.assertAlmostEqual(sum(mitad), 1.0)
        self.assertAlmostEqual(mitad[acciones.index(3)], 0.5 + 0.5 / 7)
        self.assertEqual(modelo_epsilon_greedy(EVAL, 1)(tablero, acciones, 2),
                         modelo_uniforme(tablero, acciones, 2))
        with self.assertRaises(ValueError):
            modelo_epsilon_greedy(EVAL, 1.5)

    def test_profundidad_2_promedia_las_respuestas_del_oponente(self):
        tablero = tablero_alternado([3, 2, 4])
        jugador = jugador_en_turno(tablero)
        _, _, valores = Buscador(EVAL, jugador).decidir(tablero, 2, "expectimax")
        for a, v in valores.items():
            hijo = sucesor(tablero, a, jugador)
            if hijo.is_final():
                esperado = EVAL(hijo, jugador)
            else:
                respuestas = [EVAL(sucesor(hijo, b, 3 - jugador), jugador)
                              for b in hijo.get_posible_actions()]
                esperado = sum(respuestas) / len(respuestas)
            self.assertAlmostEqual(v, esperado)

    def test_modelo_que_concentra_la_probabilidad_en_la_mejor_respuesta_equivale_a_minimax(self):
        """Si π_oponente pone probabilidad 1 en la respuesta que minimiza, ExpectiMax = MiniMax."""
        def modelo_minimizador(board, acciones, jugador_oponente):
            yo = 3 - jugador_oponente
            valores = [Buscador(EVAL, yo).minimax(sucesor(board, a, jugador_oponente), 0, yo)
                       for a in acciones]
            mejor = valores.index(min(valores))
            return [1.0 if i == mejor else 0.0 for i in range(len(acciones))]

        for tablero in posiciones_aleatorias(10, semilla=3):
            jugador = jugador_en_turno(tablero)
            em = Buscador(EVAL, jugador, modelo_oponente=modelo_minimizador)
            self.assertEqual(em.decidir(tablero, 2, "expectimax")[:2],
                             Buscador(EVAL, jugador).decidir(tablero, 2, "minimax")[:2])


class Partidas(unittest.TestCase):
    def test_juega_partidas_legales_como_jugador_1_y_2(self):
        for algoritmo in ALGORITMOS:
            with self.subTest(algoritmo=algoritmo):
                agente = AgenteBusqueda(EVAL, 2, algoritmo)
                resultado = jugar_partida(agente, AgenteAleatorio(0))
                self.assertIn(resultado.ganador, (0, 1, 2))
                self.assertEqual(agente.jugador, 1)
                agente = AgenteBusqueda(EVAL, 2, algoritmo)
                jugar_partida(AgenteAleatorio(1), agente)
                self.assertEqual(agente.jugador, 2)
                self.assertGreater(agente.acumuladas.nodos, 0)

    def test_partida_completa_contra_stratego(self):
        resultado = jugar_contra_stratego(AgenteBusqueda(EVAL, 3, "alfabeta"))
        self.assertIn(resultado.ganador, (0, 1, 2))


class AnalisisDeCapturas(unittest.TestCase):
    def test_cuenta_las_fichas_convertidas_en_cada_jugada(self):
        from experimentos_busqueda import capturas_por_jugada
        # 0 1 2: el jugador 1 encierra la ficha de la columna 1 en la tercera jugada.
        self.assertEqual(capturas_por_jugada([0, 1, 2]), [(1, 0), (2, 0), (1, 1)])
        # Sin capturas verticales.
        self.assertEqual(capturas_por_jugada([0, 0, 0]), [(1, 0), (2, 0), (1, 0)])

    def test_distingue_victoria_causada_por_captura_de_captura_accesoria(self):
        from experimentos_busqueda import capturas_por_jugada, ganador_sin_capturas_en_la_ultima_jugada
        # Causada: jugar 3 encierra la ficha rival de la columna 2 y recién así hay cinco en línea.
        causada = [0, 2, 1, 6, 4, 6, 3]
        self.assertEqual(capturas_por_jugada(causada)[-1], (1, 1))
        self.assertEqual(tablero_alternado(causada).winner, 1)
        self.assertEqual(ganador_sin_capturas_en_la_ultima_jugada(causada), 0)
        # Accesoria: jugar 3 ya completa 0-1-2-3 al colocar la ficha y además captura la columna 4.
        accesoria = [0, 4, 1, 6, 2, 6, 5, 6, 3]
        self.assertEqual(capturas_por_jugada(accesoria)[-1], (1, 1))
        self.assertEqual(tablero_alternado(accesoria).winner, 1)
        self.assertEqual(ganador_sin_capturas_en_la_ultima_jugada(accesoria), 1)


class ClasificacionDeAperturas(unittest.TestCase):
    """La caché de ``clasificar_aperturas`` se invalida si cambia el conjunto de aperturas."""

    @staticmethod
    def escribir_csv(carpeta, aperturas):
        import csv
        with open(carpeta / "partidas.csv", "w", newline="", encoding="utf-8") as archivo:
            escritor = csv.DictWriter(archivo, fieldnames=["variante", "apertura", "desenlace"])
            escritor.writeheader()
            for a in aperturas:
                escritor.writerow({"variante": "v", "apertura": a, "desenlace": "victoria"})

    def clasificar_contando(self, carpeta, **kwargs):
        from unittest import mock
        import experimentos_busqueda
        original = Buscador.alfabeta
        with mock.patch.object(Buscador, "alfabeta", autospec=True, side_effect=original) as alfabeta:
            resumen = experimentos_busqueda.clasificar_aperturas(carpeta, profundidad=2, **kwargs)
        return resumen, alfabeta.call_count

    def test_reutiliza_solo_con_el_mismo_conjunto_y_recalcula_formato_anterior(self):
        import json
        from pathlib import Path
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as base:
            carpeta = Path(base)
            self.escribir_csv(carpeta, ["0 3 0", "3 3 3"])
            _, llamadas = self.clasificar_contando(carpeta)
            self.assertGreater(llamadas, 0)  # buscó (las llamadas incluyen la recursión)
            # Mismo conjunto, otro orden: se reutiliza sin buscar.
            self.escribir_csv(carpeta, ["3 3 3", "0 3 0"])
            _, llamadas = self.clasificar_contando(carpeta)
            self.assertEqual(llamadas, 0)
            # Misma cantidad pero otra apertura (el espejo de la revisión): se recalcula.
            self.escribir_csv(carpeta, ["6 3 6", "3 3 3"])
            con_cache, llamadas = self.clasificar_contando(carpeta)
            self.assertGreater(llamadas, 0)  # buscó (las llamadas incluyen la recursión)
            sin_cache, _ = self.clasificar_contando(carpeta, reutilizar=False)
            self.assertEqual(con_cache, sin_cache)
            # Archivo del formato anterior (sin huella): se recalcula.
            previo = carpeta / "analisis_aperturas.json"
            datos = json.loads(previo.read_text(encoding="utf-8"))
            del datos["huella_aperturas"]
            previo.write_text(json.dumps(datos), encoding="utf-8")
            _, llamadas = self.clasificar_contando(carpeta)
            self.assertGreater(llamadas, 0)  # buscó (las llamadas incluyen la recursión)


if __name__ == "__main__":
    unittest.main()


class CombinacionesDeTerminos(unittest.TestCase):
    """Diseño factorial de CNT-012."""

    def test_son_los_31_subconjuntos_no_vacios_sin_repetir(self):
        from experimentos_busqueda import combinaciones_de_terminos
        from heuristicas import TERMINOS
        combinaciones = combinaciones_de_terminos()
        self.assertEqual(len(combinaciones), 31)
        self.assertEqual(len({frozenset(c) for c in combinaciones}), 31)
        self.assertTrue(all(set(c) <= set(TERMINOS) for c in combinaciones))

    def test_pesos_normalizados_igualan_el_alcance_y_respetan_la_utilidad(self):
        from experimentos_busqueda import ESCALA_CNT_012, pesos_normalizados
        from heuristicas import COTAS, TERMINOS
        pesos = pesos_normalizados(tuple(TERMINOS))
        for t, w in pesos.items():
            self.assertAlmostEqual(w * COTAS[t], ESCALA_CNT_012)
        FuncionEvaluacion(pesos)  # no lanza: la cota total queda bajo la utilidad

    def test_efectos_comparan_con_y_sin_cada_termino(self):
        from experimentos_busqueda import combinaciones_de_terminos, efectos_de_terminos, nombre_combinacion
        # Tasa 1 si la combinación incluye capturas y 0 si no: solo capturas tiene efecto.
        variantes = {f"d1_{nombre_combinacion(c)}": {"tasa_victoria": float("capturas" in c)}
                     for c in combinaciones_de_terminos()}
        efectos = efectos_de_terminos(variantes, (1,))["d1"]
        self.assertEqual(efectos["efecto_principal"]["capturas"]["diferencia"], 1.0)
        # Sin el conjunto vacío el diseño no está balanceado: en este ejemplo centro
        # no cambia ninguna tasa y aun así queda con 8/16 - 8/15 = -0.0333, no con 0.
        # El desplazamiento depende de las tasas; no es un margen fijo.
        self.assertEqual(efectos["efecto_principal"]["centro"]["diferencia"], round(8 / 16 - 8 / 15, 4))
        self.assertEqual(efectos["ranking"][0]["combinacion"], "cap")


class AgenteFinal(unittest.TestCase):
    """La configuración final elegida en C12."""

    def test_configuracion(self):
        from agente_final import crear_agente_final
        agente = crear_agente_final()
        self.assertEqual(agente.algoritmo, "alfabeta")
        self.assertEqual(agente.profundidad, 4)
        self.assertEqual(dict(agente.evaluacion.pesos), {"lineas_de_3": 5, "capturas": 5})
        self.assertTrue(agente.preferir_rapidez)

    def test_gana_a_stratego_sin_apertura(self):
        from agente_final import crear_agente_final
        resultado = jugar_contra_stratego(crear_agente_final())
        self.assertEqual(resultado.ganador, 1)

    def test_juega_legal_como_segundo_jugador(self):
        from agente_final import crear_agente_final
        resultado = jugar_partida(AgenteAleatorio(0), crear_agente_final())
        self.assertIn(resultado.ganador, (0, 1, 2))
